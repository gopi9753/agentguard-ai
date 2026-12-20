"""Pre-dispatch orchestration for support.ticket.v1 using supplied snapshots."""

from collections.abc import Callable
from dataclasses import dataclass, field, replace
from enum import StrEnum
from time import monotonic_ns
from typing import ClassVar, Literal, Protocol

from .domain.actions import ActionBinding, ApprovalBinding, SupportRequest
from .domain.errors import BindingConflict, InvalidInput
from .domain.execution import OperationOutcome
from .domain.identity import Actor, OperationRef, Role, TenantRef
from .domain.policy import AuthoritySnapshot, Decision, DecisionOutcome, Policy, PolicyVersion
from .domain.provider import (
    MAX_CONTEXT_UNITS,
    MAX_TIME_MS,
    CitedAnswer,
    EvidenceGap,
    ModelInput,
    Provider,
    ProviderBudget,
    ProviderError,
    ProviderErrorCode,
    ProviderUsage,
    SourceReference,
    SourceUnit,
    generate_response,
)

_NS_PER_MS = 1_000_000


@dataclass(frozen=True, slots=True)
class OperationContext:
    """Identifiers supplied by the server after resolving the operation and actors."""

    operation: OperationRef = field(repr=False)
    requester: Actor = field(repr=False)

    def __post_init__(self) -> None:
        if type(self.operation) is not OperationRef:
            raise InvalidInput("operation")
        key = self.operation.key
        if (
            type(self.requester) is not Actor
            or self.requester.role is not Role.REQUESTER
            or self.requester.principal.tenant_id != key.tenant_id
            or self.requester.principal.principal_id != key.requester_id
        ):
            raise InvalidInput("requester")


@dataclass(frozen=True, slots=True)
class EvidenceQuery:
    request: SupportRequest = field(repr=False)
    context: OperationContext = field(repr=False)
    remaining_time_ms: int

    def __post_init__(self) -> None:
        if type(self.request) is not SupportRequest or type(self.context) is not OperationContext:
            raise InvalidInput("evidence_query")
        if self.request.ticket_id != self.context.operation.key.ticket_id:
            raise InvalidInput("evidence_query_ticket")
        if type(self.remaining_time_ms) is not int or not 1 <= self.remaining_time_ms <= MAX_TIME_MS:
            raise InvalidInput("evidence_time_budget")


@dataclass(frozen=True, slots=True)
class ScopedSourceUnit:
    tenant: TenantRef = field(repr=False)
    unit: SourceUnit = field(repr=False)

    def __post_init__(self) -> None:
        if type(self.tenant) is not TenantRef or type(self.unit) is not SourceUnit:
            raise InvalidInput("scoped_source_unit")


@dataclass(frozen=True, slots=True)
class EvidenceBatch:
    """Bound response from the retrieval port with tenant-qualified units."""

    query: EvidenceQuery = field(repr=False)
    units: tuple[ScopedSourceUnit, ...] = field(repr=False)

    def __post_init__(self) -> None:
        if type(self.query) is not EvidenceQuery:
            raise InvalidInput("evidence_query")
        if (
            type(self.units) is not tuple
            or len(self.units) > MAX_CONTEXT_UNITS
            or any(type(unit) is not ScopedSourceUnit for unit in self.units)
        ):
            raise InvalidInput("evidence_units")


class EvidenceRetriever(Protocol):
    def search(self, query: EvidenceQuery) -> EvidenceBatch:
        """Supply an ordered snapshot selected for this requester and query."""
        ...


@dataclass(frozen=True, slots=True)
class PolicyContext:
    policy: Policy
    authority: AuthoritySnapshot | None = field(repr=False)

    def __post_init__(self) -> None:
        if type(self.policy) is not Policy:
            raise InvalidInput("policy")
        if self.authority is not None and type(self.authority) is not AuthoritySnapshot:
            raise InvalidInput("authority")


class AuthorityResolver(Protocol):
    def resolve(self, binding: ActionBinding) -> PolicyContext | None:
        """Supply policy and authority for the bound action from independent inputs."""
        ...


@dataclass(frozen=True, slots=True)
class AnswerCandidate:
    """Internal answer data requiring a scoped projection before disclosure."""

    answer: CitedAnswer | EvidenceGap = field(repr=False)
    dependencies: tuple[SourceReference, ...] = field(repr=False)
    provider_version: str
    usage: ProviderUsage

    @property
    def answer_status(self) -> Literal["cited", "insufficient_evidence"]:
        return "cited" if type(self.answer) is CitedAnswer else "insufficient_evidence"


@dataclass(frozen=True, slots=True)
class NoAction:
    answer: AnswerCandidate
    reason: ClassVar[str] = "no_action_proposed"


@dataclass(frozen=True, slots=True)
class Rejected:
    decision: Decision
    operation_outcome: ClassVar[OperationOutcome] = OperationOutcome.REJECTED_BEFORE_EXECUTION

    def __post_init__(self) -> None:
        if type(self.decision) is not Decision or self.decision.outcome is not DecisionOutcome.DENY:
            raise InvalidInput("policy_decision")


def _decision_binding(decision: Decision, outcome: DecisionOutcome) -> tuple[ActionBinding, PolicyVersion]:
    if type(decision) is not Decision or decision.outcome is not outcome:
        raise InvalidInput("policy_decision")
    action, version = decision.action_binding, decision.policy_version
    if (
        action is None or version is None or decision.rule is None
        or version.tenant.tenant_id != action.operation.run.tenant_id
        or decision.rule.tool != action.action.tool or decision.rule.outcome is not outcome
    ):
        raise InvalidInput("policy_binding")
    return action, version


@dataclass(frozen=True, slots=True)
class ApprovalRequired:
    answer: AnswerCandidate
    decision: Decision
    approval_binding: ApprovalBinding = field(init=False, repr=False)

    def __post_init__(self) -> None:
        action, version = _decision_binding(self.decision, DecisionOutcome.REQUIRE_APPROVAL)
        object.__setattr__(self, "approval_binding", ApprovalBinding(action, version.version))


@dataclass(frozen=True, slots=True)
class EligibleExecution:
    """The exact pre-dispatch binding for a later guarded authority recheck."""

    answer: AnswerCandidate
    decision: Decision
    action_binding: ActionBinding = field(init=False, repr=False)
    policy_version: PolicyVersion = field(init=False, repr=False)

    def __post_init__(self) -> None:
        action, version = _decision_binding(self.decision, DecisionOutcome.ALLOW)
        object.__setattr__(self, "action_binding", action)
        object.__setattr__(self, "policy_version", version)


class WorkflowErrorCode(StrEnum):
    INVALID_INPUT = "invalid_input"
    INVALID_CONTEXT = "invalid_operation_context"
    RETRIEVAL_UNAVAILABLE = "evidence_retrieval_unavailable"
    INVALID_EVIDENCE = "invalid_retrieved_evidence"
    DEADLINE_EXCEEDED = "workflow_deadline_exceeded"


@dataclass(frozen=True, slots=True)
class WorkflowFailure:
    """Safe internal failure classification for a stage before dispatch."""

    code: WorkflowErrorCode | ProviderErrorCode


type WorkflowResult = NoAction | Rejected | ApprovalRequired | EligibleExecution | WorkflowFailure


@dataclass(frozen=True, slots=True)
class SupportWorkflow:
    retrieval: EvidenceRetriever
    provider: Provider
    authority: AuthorityResolver
    clock_ns: Callable[[], int] = monotonic_ns

    def run(self, request: SupportRequest, context: OperationContext, budget: ProviderBudget) -> WorkflowResult:
        if type(request) is not SupportRequest or type(budget) is not ProviderBudget:
            return WorkflowFailure(WorkflowErrorCode.INVALID_INPUT)
        if type(context) is not OperationContext or request.ticket_id != context.operation.key.ticket_id:
            return WorkflowFailure(WorkflowErrorCode.INVALID_CONTEXT)
        if not (budget.remaining_steps and budget.remaining_usage and budget.remaining_time_ms):
            return WorkflowFailure(ProviderErrorCode.BUDGET_EXHAUSTED)

        deadline_ns = self.clock_ns() + budget.remaining_time_ms * _NS_PER_MS
        query = EvidenceQuery(request, context, budget.remaining_time_ms)
        try:
            evidence = self.retrieval.search(query)
        except InvalidInput:
            return WorkflowFailure(WorkflowErrorCode.INVALID_EVIDENCE)
        except Exception:
            return WorkflowFailure(WorkflowErrorCode.RETRIEVAL_UNAVAILABLE)
        remaining_ms = (deadline_ns - self.clock_ns()) // _NS_PER_MS
        if remaining_ms <= 0:
            return WorkflowFailure(WorkflowErrorCode.DEADLINE_EXCEEDED)

        if type(evidence) is not EvidenceBatch or evidence.query != query or any(
            unit.tenant.tenant_id != context.operation.run.tenant_id for unit in evidence.units
        ):
            return WorkflowFailure(WorkflowErrorCode.INVALID_EVIDENCE)
        try:
            model_input = ModelInput(
                request,
                tuple(unit.unit for unit in evidence.units),
                replace(budget, remaining_time_ms=remaining_ms),
            )
        except InvalidInput:
            return WorkflowFailure(WorkflowErrorCode.INVALID_EVIDENCE)

        if self.clock_ns() >= deadline_ns:
            return WorkflowFailure(WorkflowErrorCode.DEADLINE_EXCEEDED)
        try:
            output = generate_response(self.provider, model_input)
        except ProviderError as error:
            return WorkflowFailure(error.code)
        except TimeoutError:
            return WorkflowFailure(ProviderErrorCode.TIMEOUT)
        except Exception:
            return WorkflowFailure(ProviderErrorCode.UNAVAILABLE)
        if self.clock_ns() >= deadline_ns:
            return WorkflowFailure(WorkflowErrorCode.DEADLINE_EXCEEDED)

        answer = AnswerCandidate(output.answer, model_input.dependencies, output.provider_version, output.usage)
        if output.proposal is None:
            return NoAction(answer)
        try:
            binding = ActionBinding(context.operation, output.proposal.action)
        except (InvalidInput, BindingConflict):
            return WorkflowFailure(ProviderErrorCode.INVALID_OUTPUT)

        try:
            policy_context = self.authority.resolve(binding)
        except Exception:
            policy_context = None
        if type(policy_context) is PolicyContext:
            decision = policy_context.policy.evaluate(policy_context.authority, binding)
        else:
            decision = Policy(None).evaluate(None, binding)
        if self.clock_ns() >= deadline_ns:
            return WorkflowFailure(WorkflowErrorCode.DEADLINE_EXCEEDED)
        if decision.outcome is DecisionOutcome.DENY:
            return Rejected(decision)
        if decision.outcome is DecisionOutcome.REQUIRE_APPROVAL:
            return ApprovalRequired(answer, decision)
        return EligibleExecution(answer, decision)
