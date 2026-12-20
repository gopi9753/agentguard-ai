import json
from dataclasses import FrozenInstanceError, replace
from unittest import TestCase
from uuid import UUID

from agentguard.domain.actions import (
    SUPPORT_WORKFLOW, ActionBinding, ApprovalBinding, CanonicalAction, SupportRequest, ToolKey, ToolVersion,
)
from agentguard.domain.errors import BindingConflict, InvalidInput
from agentguard.domain.identity import Actor, OperationKey, OperationRef, PrincipalKind, PrincipalRef, Role, RunRef


class SupportRequestTests(TestCase):
    # FR-002 / AC-002 / T-002 and local binding comparison for AC-008/029.
    ticket = UUID("c0000000-0000-0000-0000-000000000001")

    def fields(self, question: object) -> dict[str, object]:
        return {"workflow": SUPPORT_WORKFLOW, "ticket_id": str(self.ticket), "question": question}

    def test_decoded_values_define_equality_independent_of_order_and_escaping(self) -> None:
        question = " A café\n "
        left = SupportRequest.from_fields(json.loads(json.dumps(self.fields(question), ensure_ascii=False)))
        reordered = {"question": question, "ticket_id": str(self.ticket).upper(), "workflow": SUPPORT_WORKFLOW}
        right = SupportRequest.from_fields(json.loads(json.dumps(reordered, ensure_ascii=True)))
        self.assertEqual(left.canonical_values(), (SUPPORT_WORKFLOW, self.ticket, question))
        self.assertEqual(left, right)
        self.assertEqual(hash(left), hash(right))
        self.assertNotIn("café", repr(left))
        with self.assertRaises(FrozenInstanceError):
            left.question = "changed"

    def test_case_whitespace_and_unicode_normalization_are_significant(self) -> None:
        original = SupportRequest.from_fields(self.fields("Q café\r\n"))
        for question in ("q café\r\n", "Q café\n", "Q café\r\n ", "Q cafe\u0301\r\n"):
            with self.subTest(question=question):
                self.assertNotEqual(original, SupportRequest.from_fields(self.fields(question)))
        self.assertNotEqual(original, replace(original, ticket_id=UUID(int=123)))

    def test_question_bounds_count_characters_and_preserve_spaces(self) -> None:
        for question in ("a", " ", "🙂" * 2000):
            with self.subTest(length=len(question)):
                self.assertEqual(SupportRequest.from_fields(self.fields(question)).question, question)
        for question in ("", "a" * 2001, "\ud800", "valid\x00text", False, None, ["text"]):
            with self.subTest(question=question), self.assertRaises(InvalidInput) as error:
                SupportRequest.from_fields(self.fields(question))
            self.assertEqual(str(error.exception), "Invalid value for question.")

    def test_strict_shape_rejects_unknown_missing_and_invalid_fields(self) -> None:
        fields = self.fields("question")
        for request in ({**fields, "tenant_id": "untrusted"}, {"question": "question"}, [],
                        {**fields, "ticket_id": self.ticket}, {**fields, "ticket_id": self.ticket.hex},
                        {**fields, "workflow": "support.ticket.v2"}):
            with self.subTest(request=request), self.assertRaises(InvalidInput):
                SupportRequest.from_fields(request)


class ActionBindingTests(TestCase):
    # FR-005 / AC-005 / T-005 and FR-007 / AC-007 / T-007, value semantics only.
    def setUp(self) -> None:
        self.tenant = UUID(int=1)
        self.requester = UUID(int=2)
        self.ticket = UUID(int=3)
        self.run = RunRef(self.tenant, UUID(int=4))
        executor = Actor(PrincipalRef(self.tenant, UUID(int=5), PrincipalKind.EXECUTOR), Role.EXECUTOR)
        key = OperationKey(self.tenant, self.requester, self.ticket, UUID("018e8cfb-e3a0-7c25-8a38-2fe041a17b1e"))
        self.operation = OperationRef(self.run, UUID(int=6), key, executor)
        self.tool = ToolVersion(ToolKey.ACKNOWLEDGE, 1)
        self.action = CanonicalAction(self.tool, self.ticket)
        self.binding = ActionBinding(self.operation, self.action)

    def test_action_and_approval_have_exact_immutable_value_semantics(self) -> None:
        self.assertEqual(self.action.canonical_values(), (ToolKey.ACKNOWLEDGE, 1, self.ticket))
        equal = ActionBinding(self.operation, CanonicalAction(ToolVersion(ToolKey.ACKNOWLEDGE, 1), self.ticket))
        self.assertEqual(self.binding, equal)
        approved = ApprovalBinding(self.binding, 1)
        self.assertEqual(approved, ApprovalBinding(equal, 1))
        self.assertNotEqual(approved, replace(approved, policy_version=2))
        with self.assertRaises(FrozenInstanceError):
            self.action.ticket_id = UUID(int=99)

    def test_binding_changes_with_ticket_run_and_operation(self) -> None:
        other_ticket = UUID(int=10)
        other_action = replace(self.action, ticket_id=other_ticket)
        with self.assertRaises(BindingConflict) as error:
            ActionBinding(self.operation, other_action)
        self.assertEqual(error.exception.code, "binding_conflict")
        candidates = (
            ActionBinding(replace(self.operation, key=replace(self.operation.key, ticket_id=other_ticket)), other_action),
            ActionBinding(replace(self.operation, run=replace(self.run, run_id=UUID(int=11))), self.action),
            ActionBinding(replace(self.operation, operation_id=UUID(int=12)), self.action),
        )
        for candidate in candidates:
            with self.subTest(candidate=candidate):
                self.assertNotEqual(self.binding, candidate)
                self.assertNotEqual(ApprovalBinding(self.binding, 1), ApprovalBinding(candidate, 1))

    def test_approver_must_be_a_separate_human_in_the_same_tenant(self) -> None:
        approved = ApprovalBinding(self.binding, 1)
        person = PrincipalRef(self.tenant, UUID(int=7), PrincipalKind.HUMAN)
        approved.validate_approver(Actor(person, Role.APPROVER))
        for invalid in (replace(person, principal_id=self.requester),
                        replace(person, principal_id=self.operation.executor.principal.principal_id),
                        replace(person, tenant_id=UUID(int=9))):
            with self.subTest(person=invalid), self.assertRaises(BindingConflict):
                approved.validate_approver(Actor(invalid, Role.APPROVER))
        for invalid_actor in (Actor(person, Role.REVIEWER), self.operation.executor):
            with self.subTest(actor=invalid_actor), self.assertRaises(InvalidInput):
                approved.validate_approver(invalid_actor)

    def test_unsupported_tools_versions_and_untyped_parameters_fail_closed(self) -> None:
        for version in (0, 2, True, "1"):
            with self.subTest(version=version), self.assertRaises(InvalidInput):
                ToolVersion(ToolKey.ACKNOWLEDGE, version)
        with self.assertRaises(InvalidInput):
            ToolVersion("ticket.acknowledge", 1)
        with self.assertRaises(InvalidInput):
            CanonicalAction(ToolVersion(ToolKey.ESCALATE, 1), self.ticket)
        with self.assertRaises(InvalidInput):
            CanonicalAction(self.tool, {"ticket_id": str(self.ticket)})
        for version in (None, True, 0):
            with self.subTest(policy_version=version), self.assertRaises(InvalidInput):
                ApprovalBinding(self.binding, version)
