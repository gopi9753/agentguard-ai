"""Offline assembly tests with synthetic retrieval and authority snapshots."""

import unittest
from dataclasses import FrozenInstanceError, replace
from unittest.mock import Mock, patch
from uuid import UUID

from agentguard.domain.actions import (
    SUPPORT_WORKFLOW,
    ActionBinding,
    ApprovalBinding,
    CanonicalAction,
    SupportRequest,
    ToolKey,
    ToolVersion,
)
from agentguard.domain.errors import InvalidInput
from agentguard.domain.execution import OperationOutcome
from agentguard.domain.identity import (
    Actor,
    OperationKey,
    OperationRef,
    PrincipalKind,
    PrincipalRef,
    Role,
    RunRef,
    TenantRef,
)
from agentguard.domain.policy import (
    ActionPermissions,
    AuthoritySnapshot,
    DecisionOutcome,
    DecisionReason,
    Policy,
    PolicyRule,
    PolicyVersion,
)
from agentguard.domain.provider import (
    ActionProposal,
    CitedAnswer,
    EvidenceGap,
    ModelInput,
    ModelOutput,
    ProviderBudget,
    ProviderErrorCode,
    ProviderUsage,
    SourceReference,
    SourceUnit,
    UsageUnit,
)
from agentguard.providers.mock import DeterministicMockProvider
from agentguard.workflow import (
    ApprovalRequired,
    EligibleExecution,
    EvidenceBatch,
    EvidenceQuery,
    NoAction,
    OperationContext,
    PolicyContext,
    Rejected,
    ScopedSourceUnit,
    SupportWorkflow,
    WorkflowErrorCode,
    WorkflowFailure,
)

TENANT = TenantRef(UUID(int=1))
OTHER_TENANT = TenantRef(UUID(int=2))
TICKET = UUID(int=3)
ACK = ToolVersion(ToolKey.ACKNOWLEDGE, 1)
ACK_QUESTION = "Please acknowledge this synthetic ticket."
RETURN_QUESTION = "What is the synthetic return window?"
ACK_UNIT = SourceUnit(
    SourceReference(UUID(int=10), UUID(int=11), 1, 0),
    "Open synthetic tickets can be acknowledged once they are received.",
)
RETURN_UNIT = SourceUnit(
    SourceReference(UUID(int=10), UUID(int=12), 2, 3),
    "Synthetic returns are accepted within 14 days of delivery.",
)


class SupportWorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        requester = Actor(PrincipalRef(TENANT.tenant_id, UUID(int=4), PrincipalKind.HUMAN), Role.REQUESTER)
        executor = Actor(PrincipalRef(TENANT.tenant_id, UUID(int=5), PrincipalKind.EXECUTOR), Role.EXECUTOR)
        key = OperationKey.for_requester(requester, TICKET, UUID("01234567-89ab-7def-8000-0123456789ab"))
        self.operation = OperationRef(RunRef(TENANT.tenant_id, UUID(int=6)), UUID(int=7), key, executor)
        self.context = OperationContext(self.operation, requester)
        self.request = SupportRequest(SUPPORT_WORKFLOW, TICKET, ACK_QUESTION)
        self.budget = ProviderBudget(1, 8_000, 100)
        self.policy_version = PolicyVersion(TENANT, 4)
        self.authority_snapshot = AuthoritySnapshot(
            self.operation, requester, executor, ActionPermissions(True, True, True, frozenset({ACK})), True
        )
        self.units = (ScopedSourceUnit(TENANT, RETURN_UNIT), ScopedSourceUnit(TENANT, ACK_UNIT))
        self.ports = Mock(spec_set=["search", "generate", "resolve"])
        self.ports.search.side_effect = self.search
        self.ports.generate.side_effect = DeterministicMockProvider().generate
        self.ports.resolve.return_value = self.policy_context(DecisionOutcome.ALLOW)
        self.clock = Mock(return_value=0)
        self.workflow = SupportWorkflow(self.ports, self.ports, self.ports, self.clock)

    def search(self, query: EvidenceQuery) -> EvidenceBatch:
        return EvidenceBatch(query, self.units)

    def policy_context(self, outcome: DecisionOutcome) -> PolicyContext:
        policy = Policy(self.policy_version, frozenset({PolicyRule(ACK, outcome)}))
        return PolicyContext(policy, self.authority_snapshot)

    def candidate(self) -> ModelOutput:
        return DeterministicMockProvider().generate(ModelInput(self.request, (ACK_UNIT,), self.budget))

    def test_valid_v1_request_returns_cited_answer_with_full_dependencies(self) -> None:
        request = SupportRequest.from_fields({
            "workflow": SUPPORT_WORKFLOW, "ticket_id": str(TICKET), "question": f"  {RETURN_QUESTION}\n",
        })
        result = self.workflow.run(request, self.context, self.budget)
        self.assertIsInstance(result, NoAction)
        self.assertEqual(result.reason, "no_action_proposed")
        self.assertEqual(result.answer.answer_status, "cited")
        self.assertEqual(result.answer.answer, CitedAnswer(RETURN_UNIT.text, (RETURN_UNIT.reference,)))
        self.assertEqual(result.answer.dependencies, (RETURN_UNIT.reference, ACK_UNIT.reference))
        query = self.ports.search.call_args.args[0]
        self.assertEqual(query.request.canonical_values(), (SUPPORT_WORKFLOW, TICKET, f"  {RETURN_QUESTION}\n"))
        model_input = self.ports.generate.call_args.args[0]
        self.assertEqual(model_input.request, request)
        self.assertEqual(model_input.context, (RETURN_UNIT, ACK_UNIT))
        for name in ("tenant", "context_authority", "operation", "requester", "permissions", "policy"):
            self.assertFalse(hasattr(model_input, name))
        self.ports.resolve.assert_not_called()

    def test_empty_or_non_supporting_evidence_abstains_without_policy(self) -> None:
        for units in ((), (ScopedSourceUnit(TENANT, RETURN_UNIT),)):
            with self.subTest(units=len(units)):
                self.units = units
                result = self.workflow.run(self.request, self.context, self.budget)
                self.assertIsInstance(result, NoAction)
                self.assertIs(result.answer.answer, EvidenceGap.INSUFFICIENT_EVIDENCE)
                self.assertEqual(result.answer.answer_status, "insufficient_evidence")
                self.assertEqual(result.answer.dependencies, tuple(unit.unit.reference for unit in units))
        self.ports.resolve.assert_not_called()

    def test_invalid_request_or_wrong_ticket_context_stops_before_retrieval(self) -> None:
        result = self.workflow.run({"workflow": "support.ticket.v2"}, self.context, self.budget)
        self.assertEqual(result, WorkflowFailure(WorkflowErrorCode.INVALID_INPUT))
        result = self.workflow.run(replace(self.request, ticket_id=UUID(int=90)), self.context, self.budget)
        self.assertEqual(result, WorkflowFailure(WorkflowErrorCode.INVALID_CONTEXT))
        result = self.workflow.run(self.request, None, self.budget)
        self.assertEqual(result, WorkflowFailure(WorkflowErrorCode.INVALID_CONTEXT))
        self.assertEqual(self.ports.mock_calls, [])

    def test_cross_tenant_requester_and_wrong_requester_scope_cannot_enter_workflow(self) -> None:
        for fields in ({"tenant_id": OTHER_TENANT.tenant_id}, {"principal_id": UUID(int=70)}):
            with self.subTest(fields=fields), self.assertRaises(InvalidInput):
                actor = replace(self.context.requester, principal=replace(self.context.requester.principal, **fields))
                OperationContext(self.operation, actor)
        with self.assertRaises(InvalidInput):
            OperationContext(self.operation, replace(self.context.requester, role=Role.REVIEWER))
        self.assertEqual(self.ports.mock_calls, [])

    def test_retrieval_failure_omits_adapter_details(self) -> None:
        self.ports.search.side_effect = OSError("private fixture detail")
        result = self.workflow.run(self.request, self.context, self.budget)
        self.assertEqual(result, WorkflowFailure(WorkflowErrorCode.RETRIEVAL_UNAVAILABLE))
        self.assertNotIn("private fixture detail", repr(result))
        self.ports.generate.assert_not_called()
        self.ports.resolve.assert_not_called()

    def test_mixed_tenant_evidence_fails_before_provider(self) -> None:
        self.units += (ScopedSourceUnit(OTHER_TENANT, ACK_UNIT),)
        self.assertEqual(self.workflow.run(self.request, self.context, self.budget),
                         WorkflowFailure(WorkflowErrorCode.INVALID_EVIDENCE))
        self.ports.generate.assert_not_called()
        self.ports.resolve.assert_not_called()

    def test_wrong_question_or_operation_evidence_batch_is_rejected(self) -> None:
        wrong_operation = replace(self.operation, operation_id=UUID(int=88))
        for fields in (
            {"request": replace(self.request, question=RETURN_QUESTION)},
            {"context": OperationContext(wrong_operation, self.context.requester)},
        ):
            with self.subTest(fields=fields):
                self.ports.search.side_effect = lambda query: self.search(replace(query, **fields))
                self.assertEqual(self.workflow.run(self.request, self.context, self.budget),
                                 WorkflowFailure(WorkflowErrorCode.INVALID_EVIDENCE))
        self.ports.generate.assert_not_called()
        self.ports.resolve.assert_not_called()

    def test_untyped_duplicate_or_oversized_evidence_is_rejected(self) -> None:
        for units in ([self.units[0]], (self.units[0],) * 2, (self.units[0],) * 6, (ACK_UNIT,)):
            with self.subTest(units=len(units)):
                self.units = units
                self.assertEqual(self.workflow.run(self.request, self.context, self.budget),
                                 WorkflowFailure(WorkflowErrorCode.INVALID_EVIDENCE))
        self.ports.search.side_effect = None
        self.ports.search.return_value = {"units": ()}
        self.assertEqual(self.workflow.run(self.request, self.context, self.budget),
                         WorkflowFailure(WorkflowErrorCode.INVALID_EVIDENCE))
        self.ports.generate.assert_not_called()
        self.ports.resolve.assert_not_called()

    def test_provider_unavailable_and_timeout_codes_are_preserved(self) -> None:
        for code in (ProviderErrorCode.UNAVAILABLE, ProviderErrorCode.TIMEOUT):
            with self.subTest(code=code):
                self.ports.generate.side_effect = DeterministicMockProvider(failure=code).generate
                self.assertEqual(self.workflow.run(self.request, self.context, self.budget), WorkflowFailure(code))
        self.ports.generate.side_effect = TimeoutError("adapter detail")
        self.assertEqual(self.workflow.run(self.request, self.context, self.budget),
                         WorkflowFailure(ProviderErrorCode.TIMEOUT))
        self.ports.resolve.assert_not_called()

    def test_malformed_output_with_authorization_claims_never_reaches_policy(self) -> None:
        self.ports.generate.side_effect = None
        self.ports.generate.return_value = {"answer": ACK_UNIT.text, "permissions": {"allow": True}}
        self.assertEqual(self.workflow.run(self.request, self.context, self.budget),
                         WorkflowFailure(ProviderErrorCode.INVALID_OUTPUT))
        self.ports.resolve.assert_not_called()

    def test_invalid_reference_never_reaches_policy(self) -> None:
        reference = replace(ACK_UNIT.reference, version=2)
        self.ports.generate.side_effect = None
        self.ports.generate.return_value = replace(self.candidate(), answer=CitedAnswer(ACK_UNIT.text, (reference,)))
        self.assertEqual(self.workflow.run(self.request, self.context, self.budget),
                         WorkflowFailure(ProviderErrorCode.INVALID_OUTPUT))
        self.ports.resolve.assert_not_called()

    def test_wrong_ticket_proposal_never_reaches_policy(self) -> None:
        self.ports.generate.side_effect = None
        proposal = ActionProposal(CanonicalAction(ACK, UUID(int=90)))
        self.ports.generate.return_value = replace(self.candidate(), proposal=proposal)
        self.assertEqual(self.workflow.run(self.request, self.context, self.budget),
                         WorkflowFailure(ProviderErrorCode.INVALID_OUTPUT))
        self.ports.resolve.assert_not_called()

    def test_unknown_tool_escalation_and_unsupported_version_never_reach_policy(self) -> None:
        candidate = self.candidate()

        def propose(model_input: ModelInput) -> ModelOutput:
            action = CanonicalAction(ToolVersion(key, version), model_input.request.ticket_id)
            return replace(candidate, proposal=ActionProposal(action))

        self.ports.generate.side_effect = propose
        for key, version in (("ticket.unknown", 1), (ToolKey.ESCALATE, 1), (ToolKey.ACKNOWLEDGE, 2)):
            with self.subTest(key=key, version=version):
                self.assertEqual(self.workflow.run(self.request, self.context, self.budget),
                                 WorkflowFailure(ProviderErrorCode.INVALID_OUTPUT))
        self.ports.resolve.assert_not_called()

    def test_policy_denial_returns_rejected_before_execution(self) -> None:
        self.ports.resolve.return_value = self.policy_context(DecisionOutcome.DENY)
        result = self.workflow.run(self.request, self.context, self.budget)
        self.assertIsInstance(result, Rejected)
        self.assertIs(result.operation_outcome, OperationOutcome.REJECTED_BEFORE_EXECUTION)
        self.assertIs(result.decision.reason, DecisionReason.POLICY_DENIED)
        self.assertEqual(result.decision.action_binding, ActionBinding(self.operation, CanonicalAction(ACK, TICKET)))
        self.assertFalse(hasattr(result, "approval_binding"))
        self.assertFalse(hasattr(result, "action_binding"))

    def test_required_approval_preserves_exact_binding_without_handoff(self) -> None:
        self.ports.resolve.return_value = self.policy_context(DecisionOutcome.REQUIRE_APPROVAL)
        result = self.workflow.run(self.request, self.context, self.budget)
        self.assertIsInstance(result, ApprovalRequired)
        binding = ActionBinding(self.operation, CanonicalAction(ACK, TICKET))
        self.assertEqual(result.approval_binding, ApprovalBinding(binding, 4))
        self.assertEqual(result.approval_binding, result.decision.approval_binding)
        self.assertEqual(result.decision.policy_version, self.policy_version)
        self.ports.resolve.assert_called_once_with(binding)
        self.assertFalse(hasattr(result, "action_binding"))
        self.assertFalse(hasattr(result, "operation_outcome"))

    def test_allow_handoff_is_exact_and_deterministic_for_fixed_inputs(self) -> None:
        result = self.workflow.run(self.request, self.context, self.budget)
        self.assertIsInstance(result, EligibleExecution)
        self.assertEqual(result.action_binding, ActionBinding(self.operation, CanonicalAction(ACK, TICKET)))
        self.assertEqual(result.policy_version, self.policy_version)
        self.assertIs(result.decision.reason, DecisionReason.EXPLICIT_ALLOW)
        self.assertEqual(result, self.workflow.run(self.request, self.context, self.budget))
        self.assertFalse(hasattr(result, "operation_outcome"))
        self.assertFalse(hasattr(result, "attempt"))
        self.assertFalse(hasattr(result, "receipt"))
        with self.assertRaises(FrozenInstanceError):
            result.action_binding = None
        with self.assertRaises(InvalidInput):
            ApprovalRequired(result.answer, result.decision)

    def test_missing_malformed_or_unavailable_authority_denies(self) -> None:
        for policy_context in (None, {}, replace(self.policy_context(DecisionOutcome.ALLOW), authority=None)):
            with self.subTest(scope=policy_context):
                self.ports.resolve.return_value = policy_context
                result = self.workflow.run(self.request, self.context, self.budget)
                self.assertIsInstance(result, Rejected)
                self.assertIs(result.decision.reason, DecisionReason.AUTHORITY_UNAVAILABLE)
        self.ports.resolve.side_effect = OSError("private failure")
        result = self.workflow.run(self.request, self.context, self.budget)
        self.assertIsInstance(result, Rejected)
        self.assertIs(result.decision.reason, DecisionReason.AUTHORITY_UNAVAILABLE)

    def test_inconsistent_authority_denies_even_with_explicit_allow(self) -> None:
        policy_context = self.policy_context(DecisionOutcome.ALLOW)
        wrong_operation = replace(self.operation, operation_id=UUID(int=90))
        foreign_requester = replace(self.context.requester, principal=replace(
            self.context.requester.principal, tenant_id=OTHER_TENANT.tenant_id,
        ))
        for facts, reason in (
            (replace(self.authority_snapshot, operation=wrong_operation), DecisionReason.ACTION_BINDING_MISMATCH),
            (replace(self.authority_snapshot, requester=foreign_requester), DecisionReason.TENANT_MISMATCH),
            (replace(self.authority_snapshot, permissions=None), DecisionReason.PERMISSIONS_UNAVAILABLE),
        ):
            with self.subTest(reason=reason):
                self.ports.resolve.return_value = replace(policy_context, authority=facts)
                result = self.workflow.run(self.request, self.context, self.budget)
                self.assertIsInstance(result, Rejected)
                self.assertIs(result.decision.reason, reason)

    def test_empty_budget_stops_before_any_port_call(self) -> None:
        for field in ("remaining_steps", "remaining_usage", "remaining_time_ms"):
            with self.subTest(field=field):
                result = self.workflow.run(self.request, self.context, replace(self.budget, **{field: 0}))
                self.assertEqual(result, WorkflowFailure(ProviderErrorCode.BUDGET_EXHAUSTED))
        self.assertEqual(self.ports.mock_calls, [])

    def test_over_budget_provider_usage_never_reaches_policy(self) -> None:
        self.ports.generate.side_effect = None
        self.ports.generate.return_value = replace(self.candidate(), usage=ProviderUsage(UsageUnit.MOCK_UNITS, 3))
        result = self.workflow.run(self.request, self.context, replace(self.budget, remaining_usage=2))
        self.assertEqual(result, WorkflowFailure(ProviderErrorCode.BUDGET_EXHAUSTED))
        self.ports.resolve.assert_not_called()

    def test_retrieval_time_reduces_provider_budget_and_can_prevent_invocation(self) -> None:
        def retrieve(query: EvidenceQuery) -> EvidenceBatch:
            self.clock.return_value = 23_500_000
            return self.search(query)

        self.ports.search.side_effect = retrieve
        result = self.workflow.run(self.request, self.context, self.budget)
        self.assertIsInstance(result, EligibleExecution)
        self.assertEqual(self.ports.generate.call_args.args[0].budget.remaining_time_ms, 76)

        self.ports.generate.reset_mock()
        self.ports.resolve.reset_mock()
        self.clock.return_value = 0
        result = self.workflow.run(self.request, self.context, replace(self.budget, remaining_time_ms=23))
        self.assertEqual(result, WorkflowFailure(WorkflowErrorCode.DEADLINE_EXCEEDED))
        self.ports.generate.assert_not_called()
        self.ports.resolve.assert_not_called()

    def test_provider_result_returning_at_deadline_is_discarded(self) -> None:
        def finish_late(model_input: ModelInput) -> ModelOutput:
            self.clock.return_value = self.budget.remaining_time_ms * 1_000_000
            return DeterministicMockProvider().generate(model_input)

        self.ports.generate.side_effect = finish_late
        self.assertEqual(self.workflow.run(self.request, self.context, self.budget),
                         WorkflowFailure(WorkflowErrorCode.DEADLINE_EXCEEDED))
        self.ports.resolve.assert_not_called()

    def test_late_authority_cannot_produce_handoff(self) -> None:
        def resolve_late(binding: ActionBinding) -> PolicyContext:
            self.clock.return_value = self.budget.remaining_time_ms * 1_000_000
            return self.policy_context(DecisionOutcome.ALLOW)

        self.ports.resolve.side_effect = resolve_late
        self.assertEqual(self.workflow.run(self.request, self.context, self.budget),
                         WorkflowFailure(WorkflowErrorCode.DEADLINE_EXCEEDED))
        self.ports.resolve.assert_called_once_with(ActionBinding(self.operation, CanonicalAction(ACK, TICKET)))

    def test_decisions_call_only_read_ports_and_do_not_perform_side_effects(self) -> None:
        with (
            patch("builtins.open") as open_file,
            patch("io.open") as io_open,
            patch("socket.socket") as connect_network,
            patch("sqlite3.connect") as connect_db,
            patch("subprocess.Popen") as launch,
        ):
            for outcome, result_type in (
                (DecisionOutcome.DENY, Rejected),
                (DecisionOutcome.REQUIRE_APPROVAL, ApprovalRequired),
                (DecisionOutcome.ALLOW, EligibleExecution),
            ):
                self.ports.reset_mock()
                self.ports.resolve.return_value = self.policy_context(outcome)
                result = self.workflow.run(self.request, self.context, self.budget)
                self.assertIsInstance(result, result_type)
                self.assertEqual([call[0] for call in self.ports.mock_calls], ["search", "generate", "resolve"])
        for spy in (open_file, io_open, connect_network, connect_db, launch):
            spy.assert_not_called()
