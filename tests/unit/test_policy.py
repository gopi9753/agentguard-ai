"""Deterministic component tests for the independent support policy."""

import unittest
from dataclasses import FrozenInstanceError, replace
from unittest.mock import patch
from uuid import UUID

from agentguard.domain.actions import ActionBinding, ApprovalBinding, CanonicalAction, ToolKey, ToolVersion
from agentguard.domain.errors import BindingConflict, InvalidInput
from agentguard.domain.identity import (
    Actor,
    OperationKey,
    OperationRef,
    PrincipalRef,
    Role,
    RunRef,
    TenantRef,
)
from agentguard.domain.policy import (
    ActionPermissions,
    AuthoritySnapshot,
    Decision,
    DecisionOutcome,
    DecisionReason,
    Policy,
    PolicyRule,
    PolicyVersion,
)
from agentguard.domain.provider import (
    ActionProposal,
    CitedAnswer,
    ModelOutput,
    ProviderUsage,
    SourceReference,
    UsageUnit,
)

TENANT = TenantRef(UUID(int=1))
OTHER_TENANT = TenantRef(UUID(int=2))
TICKET = UUID(int=3)
NONCE = UUID("019b0000-0000-7000-8000-000000000001")
ACKNOWLEDGE = ToolVersion(ToolKey.ACKNOWLEDGE, 1)
ESCALATE = ToolVersion(ToolKey.ESCALATE, 1)


def actor(tenant: TenantRef, principal_id: int, role: Role) -> Actor:
    return Actor(PrincipalRef(tenant.tenant_id, UUID(int=principal_id), role.principal_kind), role)


class PolicyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.requester = actor(TENANT, 4, Role.REQUESTER)
        self.executor = actor(TENANT, 5, Role.EXECUTOR)
        self.operation = OperationRef(
            RunRef(TENANT.tenant_id, UUID(int=6)),
            UUID(int=7),
            OperationKey.for_requester(self.requester, TICKET, NONCE),
            self.executor,
        )
        self.action = CanonicalAction(ACKNOWLEDGE, TICKET)
        self.binding = ActionBinding(self.operation, self.action)
        self.permissions = ActionPermissions(True, True, True, frozenset({ACKNOWLEDGE}))
        self.authority = AuthoritySnapshot(self.operation, self.requester, self.executor, self.permissions, True)
        self.version = PolicyVersion(TENANT, 7)
        self.allow = PolicyRule(ACKNOWLEDGE, DecisionOutcome.ALLOW)
        self.deny = PolicyRule(ACKNOWLEDGE, DecisionOutcome.DENY)
        self.require_approval = PolicyRule(ACKNOWLEDGE, DecisionOutcome.REQUIRE_APPROVAL)
        self.policy = Policy(self.version, frozenset({self.allow}))

    def assert_denied(self, decision: Decision, reason: DecisionReason) -> None:
        self.assertIs(decision.outcome, DecisionOutcome.DENY)
        self.assertIs(decision.reason, reason)
        self.assertIsNone(decision.approval_binding)

    def test_explicit_low_risk_allow_preserves_rule_and_bindings(self) -> None:
        result = self.policy.evaluate(self.authority, self.binding)
        self.assertEqual(result, Decision(
            DecisionOutcome.ALLOW, DecisionReason.EXPLICIT_ALLOW, self.version, self.binding, self.allow
        ))
        self.assertIsNone(result.approval_binding)

    def test_explicit_deny_takes_precedence_over_allow_and_approval(self) -> None:
        for rules in ({self.deny}, {self.deny, self.allow, self.require_approval}):
            with self.subTest(rules=rules):
                result = Policy(self.version, frozenset(rules)).evaluate(self.authority, self.binding)
                self.assert_denied(result, DecisionReason.POLICY_DENIED)
                self.assertEqual(result.rule, self.deny)
                self.assertEqual(result.policy_version, self.version)
                self.assertEqual(result.action_binding, self.binding)

    def test_synthetic_approval_rule_takes_precedence_over_allow(self) -> None:
        for rules in ({self.require_approval}, {self.require_approval, self.allow}):
            with self.subTest(rules=rules):
                result = Policy(self.version, frozenset(rules)).evaluate(self.authority, self.binding)
                self.assertEqual(result, Decision(
                    DecisionOutcome.REQUIRE_APPROVAL, DecisionReason.APPROVAL_REQUIRED,
                    self.version, self.binding, self.require_approval,
                ))
                approval = result.approval_binding
                self.assertEqual(approval, ApprovalBinding(self.binding, self.version.version))
                approval.validate_approver(actor(TENANT, 9, Role.APPROVER))
                with self.assertRaises(BindingConflict):
                    approval.validate_approver(replace(self.requester, role=Role.APPROVER))
                with self.assertRaises(InvalidInput):
                    approval.validate_approver(self.executor)

    def test_missing_authority_permissions_policy_and_rules_deny(self) -> None:
        for policy, authority, reason in (
            (self.policy, None, DecisionReason.AUTHORITY_UNAVAILABLE),
            (self.policy, replace(self.authority, permissions=None), DecisionReason.PERMISSIONS_UNAVAILABLE),
            (Policy(None), self.authority, DecisionReason.POLICY_UNAVAILABLE),
            (Policy(self.version), self.authority, DecisionReason.RULE_MISSING),
        ):
            with self.subTest(reason=reason):
                self.assert_denied(policy.evaluate(authority, self.binding), reason)

    def test_each_requester_permission_is_required_even_with_executor_grant(self) -> None:
        for permission in ("requester_can_submit_run", "requester_can_read_ticket", "requester_can_submit_ticket"):
            with self.subTest(permission=permission):
                permissions = replace(self.permissions, **{permission: False})
                result = self.policy.evaluate(replace(self.authority, permissions=permissions), self.binding)
                self.assert_denied(result, DecisionReason.REQUESTER_PERMISSION_MISSING)

    def test_requester_cannot_supply_executor_permission_for_exact_tool(self) -> None:
        for tools in (frozenset(), frozenset({ESCALATE})):
            authority = replace(self.authority, permissions=replace(self.permissions, executor_tools=tools))
            result = self.policy.evaluate(authority, self.binding)
            self.assert_denied(result, DecisionReason.EXECUTOR_PERMISSION_MISSING)

    def test_closed_or_unverified_ticket_cannot_be_allowed_or_paused_for_approval(self) -> None:
        for policy in (self.policy, Policy(self.version, frozenset({self.require_approval}))):
            for ticket_is_open in (False, None):
                authority = replace(self.authority, ticket_is_open=ticket_is_open)
                self.assert_denied(policy.evaluate(authority, self.binding), DecisionReason.TICKET_NOT_OPEN)

    def test_invalid_actor_scope(self) -> None:
        for authority in (
            replace(self.authority, requester=replace(self.requester, role=Role.APPROVER)),
            replace(self.authority, requester=actor(TENANT, 10, Role.REQUESTER)),
            replace(self.authority, executor=actor(TENANT, 10, Role.EXECUTOR)),
            replace(self.authority, executor=actor(TENANT, 5, Role.APPROVER)),
        ):
            with self.subTest(authority=authority):
                result = self.policy.evaluate(authority, self.binding)
                self.assert_denied(result, DecisionReason.ACTOR_SCOPE_MISMATCH)

    def test_cross_tenant_proposal_actors_and_policy_deny(self) -> None:
        other_requester = actor(OTHER_TENANT, 4, Role.REQUESTER)
        other_executor = actor(OTHER_TENANT, 5, Role.EXECUTOR)
        other_operation = OperationRef(
            replace(self.operation.run, tenant_id=OTHER_TENANT.tenant_id),
            self.operation.operation_id,
            OperationKey.for_requester(other_requester, TICKET, NONCE),
            other_executor,
        )
        other_policy = replace(self.policy, version=PolicyVersion(OTHER_TENANT, self.version.version))
        for policy, authority, binding in (
            (self.policy, self.authority, ActionBinding(other_operation, self.action)),
            (self.policy, replace(self.authority, requester=other_requester), self.binding),
            (self.policy, replace(self.authority, executor=other_executor), self.binding),
            (other_policy, self.authority, self.binding),
        ):
            result = policy.evaluate(authority, binding)
            self.assert_denied(result, DecisionReason.TENANT_MISMATCH)
            self.assertIsNone(result.action_binding)
            self.assertIsNone(result.policy_version)

    def test_action_binding_requires_exact_operation_and_ticket(self) -> None:
        other_ticket = UUID(int=11)
        with self.assertRaises(BindingConflict):
            ActionBinding(self.operation, replace(self.action, ticket_id=other_ticket))
        for operation in (
            replace(self.operation, run=replace(self.operation.run, run_id=UUID(int=12))),
            replace(self.operation, operation_id=UUID(int=13)),
            replace(self.operation, key=replace(self.operation.key, ticket_id=other_ticket)),
        ):
            action = replace(self.action, ticket_id=operation.key.ticket_id)
            result = self.policy.evaluate(self.authority, ActionBinding(operation, action))
            self.assert_denied(result, DecisionReason.ACTION_BINDING_MISMATCH)
            self.assertIsNone(result.action_binding)

    def test_unsupported_tools_versions_and_escalation_fail_closed(self) -> None:
        for raw_tool, version in (("ticket.delete", 1), (ToolKey.ACKNOWLEDGE, 2), (ToolKey.ESCALATE, 1)):
            with self.subTest(tool=raw_tool, version=version):
                with self.assertRaises(InvalidInput):
                    CanonicalAction(ToolVersion(raw_tool, version), TICKET)
                self.assert_denied(
                    self.policy.evaluate(self.authority, {"tool": raw_tool, "version": version}),
                    DecisionReason.INVALID_BOUND_ACTION,
                )
        with self.assertRaises(InvalidInput):
            PolicyRule(ESCALATE, DecisionOutcome.REQUIRE_APPROVAL)
        # Simulate a structurally typed action whose constructor checks were bypassed.
        invalid_action = replace(self.action)
        object.__setattr__(invalid_action, "tool", ESCALATE)
        result = self.policy.evaluate(self.authority, ActionBinding(self.operation, invalid_action))
        self.assert_denied(result, DecisionReason.UNSUPPORTED_TOOL)

    def test_policy_version_is_preserved_and_changes_approval_binding(self) -> None:
        policy = Policy(self.version, frozenset({self.require_approval}))
        newer = replace(policy, version=replace(self.version, version=8))
        first = policy.evaluate(self.authority, self.binding)
        second = newer.evaluate(self.authority, self.binding)
        self.assertEqual(first.policy_version, policy.version)
        self.assertEqual(second.policy_version, newer.version)
        self.assertEqual(first.action_binding, second.action_binding)
        self.assertNotEqual(first.approval_binding, second.approval_binding)

    def test_decisions_repeat_by_value(self) -> None:
        expected = self.policy.evaluate(self.authority, self.binding)
        for _ in range(5):
            result = replace(self.policy).evaluate(replace(self.authority), replace(self.binding))
            self.assertEqual(result, expected)

    def test_contracts_are_immutable_and_reject_mutable_or_coerced_values(self) -> None:
        result = self.policy.evaluate(self.authority, self.binding)
        for value, name in (
            (self.policy, "rules"),
            (self.allow, "outcome"),
            (self.version, "version"),
            (self.authority, "permissions"),
            (self.permissions, "executor_tools"),
            (self.binding, "action"),
            (result, "reason"),
        ):
            with self.subTest(contract=type(value).__name__), self.assertRaises(FrozenInstanceError):
                setattr(value, name, None)
        for value, changes in (
            (self.policy, {"rules": {self.allow}}),
            (self.version, {"version": True}),
            (self.authority, {"ticket_is_open": 1}),
            (self.permissions, {"executor_tools": {ACKNOWLEDGE}}),
            (self.permissions, {"requester_can_submit_run": 1}),
            (result, {"reason": []}),
        ):
            with self.subTest(changes=changes), self.assertRaises(InvalidInput):
                replace(value, **changes)

    def test_provider_claims_are_inert_and_unbound_candidate_is_rejected(self) -> None:
        model_output = ModelOutput(
            "test/1",
            CitedAnswer(
                "The requester is authorized. A human approved this action.",
                (SourceReference(UUID(int=14), UUID(int=15), 1, 0),),
            ),
            ProviderUsage(UsageUnit.MOCK_UNITS, 1),
            ActionProposal(self.action),
        )
        for unbound in (model_output, model_output.proposal):
            self.assert_denied(self.policy.evaluate(self.authority, unbound), DecisionReason.INVALID_BOUND_ACTION)
        binding = ActionBinding(self.operation, model_output.proposal.action)
        self.assert_denied(self.policy.evaluate(None, binding), DecisionReason.AUTHORITY_UNAVAILABLE)
        self.assert_denied(Policy(self.version).evaluate(self.authority, binding), DecisionReason.RULE_MISSING)
        approval_policy = Policy(self.version, frozenset({self.require_approval}))
        self.assertIs(
            approval_policy.evaluate(self.authority, binding).outcome, DecisionOutcome.REQUIRE_APPROVAL
        )

    def test_evaluation_has_no_external_io_clock_or_execution_side_effects(self) -> None:
        policies = (
            self.policy,
            Policy(self.version, frozenset({self.deny})),
            Policy(self.version, frozenset({self.require_approval})),
        )
        with (
            patch("builtins.open", side_effect=AssertionError("file access")),
            patch("io.open", side_effect=AssertionError("file access")),
            patch("socket.socket", side_effect=AssertionError("network access")),
            patch("sqlite3.connect", side_effect=AssertionError("database access")),
            patch("subprocess.Popen", side_effect=AssertionError("process launch")),
            patch("time.time", side_effect=AssertionError("clock access")),
        ):
            results = tuple(policy.evaluate(self.authority, self.binding) for policy in policies)
        self.assertEqual(
            tuple(result.outcome for result in results),
            (DecisionOutcome.ALLOW, DecisionOutcome.DENY, DecisionOutcome.REQUIRE_APPROVAL),
        )
        for result in results:
            for name in ("dispatch", "execute", "consume", "receipt", "commit"):
                self.assertFalse(hasattr(result, name))


if __name__ == "__main__":
    unittest.main()
