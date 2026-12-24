"""Typed provider boundary for the bounded synthetic support workflow."""

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Protocol
from uuid import UUID

from .actions import CanonicalAction, SupportRequest
from .errors import DomainError, InvalidInput
from .identity import require_uuid

MAX_CONTEXT_UNITS = 5
MAX_CHUNK_CHARS = 800
MAX_CONTEXT_CHARS = 4_000
MAX_ANSWER_CHARS = 4_000
MAX_STEPS = 10
MAX_MOCK_UNITS = 8_000
MAX_TIME_MS = 15 * 60 * 1_000


def _require_text(value: object, name: str, limit: int) -> None:
    if type(value) is not str or len(value) > limit or not value.strip():
        raise InvalidInput(name)
    if "\x00" in value or any("\ud800" <= char <= "\udfff" for char in value):
        raise InvalidInput(name)


class ResponseSchema(StrEnum):
    SUPPORT_V1 = "support.response.v1"


class UsageUnit(StrEnum):
    MOCK_UNITS = "mock_units"
    TOKENS = "tokens"


class ProviderErrorCode(StrEnum):
    UNAVAILABLE = "provider_unavailable"
    TIMEOUT = "provider_timeout"
    BUDGET_EXHAUSTED = "provider_budget_exhausted"
    UNSUPPORTED_INPUT = "unsupported_provider_input"
    INVALID_OUTPUT = "invalid_provider_output"


class ProviderError(DomainError):
    """Expected provider failure with a safe category and no submitted data."""

    def __init__(self, code: ProviderErrorCode) -> None:
        if type(code) is not ProviderErrorCode:
            raise InvalidInput("provider_error_code")
        self.code = code
        super().__init__(code.value)


@dataclass(frozen=True, slots=True)
class SourceReference:
    source_id: UUID
    document_id: UUID
    version: int
    chunk_ordinal: int

    def __post_init__(self) -> None:
        require_uuid(self.source_id, "source_id")
        require_uuid(self.document_id, "document_id")
        if type(self.version) is not int or self.version < 1:
            raise InvalidInput("document_version")
        if type(self.chunk_ordinal) is not int or self.chunk_ordinal < 0:
            raise InvalidInput("chunk_ordinal")

    @property
    def chunk_key(self) -> tuple[UUID, int, int]:
        """The chunk identity within a tenant, ordered by document, version and ordinal."""
        return self.document_id, self.version, self.chunk_ordinal


@dataclass(frozen=True, slots=True)
class SourceUnit:
    """Untrusted content selected by the caller from its authorized snapshot."""

    reference: SourceReference = field(repr=False)
    text: str = field(repr=False)

    def __post_init__(self) -> None:
        if type(self.reference) is not SourceReference:
            raise InvalidInput("source_reference")
        _require_text(self.text, "source_text", MAX_CHUNK_CHARS)


@dataclass(frozen=True, slots=True)
class ProviderBudget:
    remaining_steps: int
    remaining_usage: int
    remaining_time_ms: int
    usage_unit: UsageUnit = UsageUnit.MOCK_UNITS

    def __post_init__(self) -> None:
        if type(self.remaining_steps) is not int or not 0 <= self.remaining_steps <= MAX_STEPS:
            raise InvalidInput("remaining_steps")
        if type(self.remaining_usage) is not int or self.remaining_usage < 0:
            raise InvalidInput("remaining_usage")
        if type(self.remaining_time_ms) is not int or not 0 <= self.remaining_time_ms <= MAX_TIME_MS:
            raise InvalidInput("remaining_time_ms")
        if type(self.usage_unit) is not UsageUnit:
            raise InvalidInput("usage_unit")
        if self.usage_unit is UsageUnit.MOCK_UNITS and self.remaining_usage > MAX_MOCK_UNITS:
            raise InvalidInput("remaining_usage")


@dataclass(frozen=True, slots=True)
class ModelInput:
    request: SupportRequest = field(repr=False)
    context: tuple[SourceUnit, ...] = field(repr=False)
    budget: ProviderBudget
    response_schema: ResponseSchema = ResponseSchema.SUPPORT_V1

    def __post_init__(self) -> None:
        if type(self.request) is not SupportRequest:
            raise InvalidInput("support_request")
        if type(self.budget) is not ProviderBudget:
            raise InvalidInput("provider_budget")
        if type(self.response_schema) is not ResponseSchema:
            raise InvalidInput("response_schema")
        if type(self.context) is not tuple or len(self.context) > MAX_CONTEXT_UNITS:
            raise InvalidInput("context")
        if any(type(unit) is not SourceUnit for unit in self.context):
            raise InvalidInput("context")
        if sum(len(unit.text) for unit in self.context) > MAX_CONTEXT_CHARS:
            raise InvalidInput("context")
        chunk_keys = {unit.reference.chunk_key for unit in self.context}
        if len(chunk_keys) != len(self.context):
            raise InvalidInput("context")

    @property
    def dependencies(self) -> tuple[SourceReference, ...]:
        """All offered references in order, independently of generated citations."""
        return tuple(unit.reference for unit in self.context)


@dataclass(frozen=True, slots=True)
class CitedAnswer:
    text: str = field(repr=False)
    references: tuple[SourceReference, ...] = field(repr=False)

    def __post_init__(self) -> None:
        _require_text(self.text, "answer_text", MAX_ANSWER_CHARS)
        if type(self.references) is not tuple or not 1 <= len(self.references) <= MAX_CONTEXT_UNITS:
            raise InvalidInput("answer_references")
        if any(type(ref) is not SourceReference for ref in self.references):
            raise InvalidInput("answer_references")
        if len(set(self.references)) != len(self.references):
            raise InvalidInput("answer_references")


class EvidenceGap(StrEnum):
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


@dataclass(frozen=True, slots=True)
class ActionProposal:
    """An unbound candidate. The acknowledgment tool defines the fixed change."""

    action: CanonicalAction = field(repr=False)

    def __post_init__(self) -> None:
        if type(self.action) is not CanonicalAction:
            raise InvalidInput("action_proposal")


@dataclass(frozen=True, slots=True)
class ProviderUsage:
    unit: UsageUnit
    amount: int

    def __post_init__(self) -> None:
        if type(self.unit) is not UsageUnit:
            raise InvalidInput("usage_unit")
        if type(self.amount) is not int or self.amount < 1:
            raise InvalidInput("usage_amount")


@dataclass(frozen=True, slots=True)
class ModelOutput:
    provider_version: str
    answer: CitedAnswer | EvidenceGap = field(repr=False)
    usage: ProviderUsage
    proposal: ActionProposal | None = field(default=None, repr=False)

    def __post_init__(self) -> None:
        version = self.provider_version
        if (
            type(version) is not str or not 1 <= len(version) <= 64 or not version.isascii()
            or any(not (char.isalnum() or char in "._/-") for char in version)
        ):
            raise InvalidInput("provider_version")
        if type(self.answer) not in (CitedAnswer, EvidenceGap):
            raise InvalidInput("provider_answer")
        if type(self.usage) is not ProviderUsage:
            raise InvalidInput("provider_usage")
        if self.proposal is not None:
            if type(self.proposal) is not ActionProposal or type(self.answer) is EvidenceGap:
                raise InvalidInput("action_proposal")


class Provider(Protocol):
    def generate(self, model_input: ModelInput) -> ModelOutput:
        """Generate a v1 candidate or raise a typed ProviderError."""
        ...


def generate_response(provider: Provider, model_input: ModelInput) -> ModelOutput:
    """Call an injected adapter and validate its candidate before policy sees it.

    The caller owns elapsed time, aggregate budget accounting, semantic checks
    and authorization. Adapters decode raw payloads into the strict value types.
    """
    if type(model_input) is not ModelInput:
        raise InvalidInput("model_input")
    budget = model_input.budget
    if not (budget.remaining_steps and budget.remaining_usage and budget.remaining_time_ms):
        raise ProviderError(ProviderErrorCode.BUDGET_EXHAUSTED)

    try:
        output = provider.generate(model_input)
    except InvalidInput:
        # A typed constructor rejected data while the adapter was generating.
        raise ProviderError(ProviderErrorCode.INVALID_OUTPUT) from None
    if type(output) is not ModelOutput or output.usage.unit is not budget.usage_unit:
        raise ProviderError(ProviderErrorCode.INVALID_OUTPUT)
    if output.usage.amount > budget.remaining_usage:
        raise ProviderError(ProviderErrorCode.BUDGET_EXHAUSTED)
    if isinstance(output.answer, CitedAnswer):
        offered = set(model_input.dependencies)
        if any(ref not in offered for ref in output.answer.references):
            raise ProviderError(ProviderErrorCode.INVALID_OUTPUT)
    if output.proposal is not None and output.proposal.action.ticket_id != model_input.request.ticket_id:
        raise ProviderError(ProviderErrorCode.INVALID_OUTPUT)
    return output
