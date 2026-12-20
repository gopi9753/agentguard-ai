from dataclasses import FrozenInstanceError, replace
from unittest import TestCase
from uuid import UUID

from agentguard.domain.errors import InvalidInput
from agentguard.domain.execution import ExecutionRef
from agentguard.domain.identity import (
    Actor, OperationKey, OperationRef, PrincipalKind, PrincipalRef, Role, RunRef, TenantRef,
    parse_operation_nonce,
)

TENANT, REQUESTER, APPROVER, EXECUTOR, TICKET, RUN, OPERATION = (
    UUID(int=value) for value in range(1, 8)
)
NONCE = UUID("018e8cfb-e3a0-7c25-8a38-2fe041a17b1e")


class IdentityTests(TestCase):
    # FR-001 / AC-001 / T-001. Identity and role shape only.
    def test_tenant_qualifies_principal_and_run_identities(self) -> None:
        human = PrincipalRef(TENANT, REQUESTER, PrincipalKind.HUMAN)
        self.assertEqual(TenantRef(TENANT).tenant_id, human.tenant_id)
        other_tenant = UUID(int=100)
        self.assertNotEqual(human, replace(human, tenant_id=other_tenant))
        self.assertNotEqual(RunRef(TENANT, RUN), RunRef(other_tenant, RUN))

    def test_human_roles_can_overlap_while_executor_role_is_separate(self) -> None:
        human = PrincipalRef(TENANT, REQUESTER, PrincipalKind.HUMAN)
        for role in (Role.REQUESTER, Role.APPROVER, Role.REVIEWER):
            with self.subTest(role=role):
                self.assertEqual(Actor(human, role).principal, human)
        service = PrincipalRef(TENANT, EXECUTOR, PrincipalKind.EXECUTOR)
        self.assertEqual(Actor(service, Role.EXECUTOR).principal, service)
        for principal, role in ((human, Role.EXECUTOR), (service, Role.REQUESTER),
                                (service, Role.APPROVER), (service, Role.REVIEWER),
                                (human, "requester")):
            with self.subTest(role=role), self.assertRaises(InvalidInput) as error:
                Actor(principal, role)
            self.assertEqual((error.exception.code, error.exception.field), ("invalid_input", "role"))

    def test_identity_validation_rejects_coercion(self) -> None:
        for constructor, values, field in (
            (TenantRef, (str(TENANT),), "tenant_id"),
            (PrincipalRef, (TENANT, None, PrincipalKind.HUMAN), "principal_id"),
            (PrincipalRef, (TENANT, REQUESTER, "human"), "principal_kind"),
            (RunRef, (TENANT, True), "run_id"),
        ):
            with self.subTest(field=field), self.assertRaises(InvalidInput) as error:
                constructor(*values)
            self.assertEqual(error.exception.field, field)

    # FR-008 / AC-008 / T-008 and NFR-005 / AC-029 / T-029.
    def test_full_namespace_and_all_nonce_bits_participate_in_equality(self) -> None:
        requester = Actor(PrincipalRef(TENANT, REQUESTER, PrincipalKind.HUMAN), Role.REQUESTER)
        key = OperationKey.for_requester(requester, TICKET, NONCE)
        equal_key = OperationKey(TENANT, REQUESTER, TICKET, parse_operation_nonce(str(NONCE)))
        self.assertEqual(key, equal_key)
        self.assertEqual(hash(key), hash(equal_key))
        self.assertEqual(len({key, equal_key}), 1)
        for changes in ({"tenant_id": UUID(int=101)}, {"requester_id": APPROVER},
                        {"ticket_id": UUID(int=102)}, {"key_nonce": UUID(int=NONCE.int ^ 1)}):
            with self.subTest(changes=changes):
                self.assertNotEqual(key, replace(key, **changes))
        self.assertNotIn(str(NONCE), repr(key))

    def test_nonce_requires_exact_lowercase_uuid7_with_rfc_variant(self) -> None:
        self.assertEqual(parse_operation_nonce(str(NONCE)), NONCE)
        for value in (str(NONCE).upper(), NONCE.hex, "{" + str(NONCE) + "}",
                      str(NONCE).replace("-7c25", "-4c25"), str(NONCE).replace("-8a38", "-ca38"),
                      " " + str(NONCE), NONCE, 17, None):
            with self.subTest(value=value), self.assertRaises(InvalidInput) as error:
                parse_operation_nonce(value)
            self.assertEqual(str(error.exception), "Invalid value for key_nonce.")
        with self.assertRaises(InvalidInput):
            OperationKey(TENANT, REQUESTER, TICKET, UUID(int=0))

    def test_operation_and_attempt_references_enforce_scope_and_identity(self) -> None:
        key = OperationKey(TENANT, REQUESTER, TICKET, NONCE)
        executor = Actor(PrincipalRef(TENANT, EXECUTOR, PrincipalKind.EXECUTOR), Role.EXECUTOR)
        operation = OperationRef(RunRef(TENANT, RUN), OPERATION, key, executor)
        first = ExecutionRef(operation, generation=1, ordinal=1)
        second = ExecutionRef(operation, generation=3, ordinal=2)
        self.assertNotEqual(first, second)
        self.assertNotEqual(first, replace(first, generation=2))
        self.assertEqual(first.operation.key, second.operation.key)
        with self.assertRaises(FrozenInstanceError):
            first.generation = 2
        with self.assertRaises(FrozenInstanceError):
            key.ticket_id = UUID(int=100)
        with self.assertRaises(InvalidInput):
            OperationKey.for_requester(executor, TICKET, NONCE)
        for invalid_executor in (replace(executor, principal=replace(executor.principal, tenant_id=UUID(int=100))),
                                 replace(executor, principal=replace(executor.principal, principal_id=REQUESTER))):
            with self.subTest(executor=invalid_executor), self.assertRaises(InvalidInput):
                replace(operation, executor=invalid_executor)
        with self.assertRaises(InvalidInput):
            replace(operation, run=RunRef(UUID(int=100), RUN))
        for changes in ({"generation": 0}, {"generation": True}, {"ordinal": -1}, {"ordinal": 3}):
            with self.subTest(changes=changes), self.assertRaises(InvalidInput):
                replace(first, **changes)
