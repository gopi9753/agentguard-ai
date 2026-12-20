"""Tenant-qualified identifiers and structural actor-role constraints."""

from dataclasses import dataclass, field
from enum import StrEnum
from uuid import RFC_4122, UUID

from .errors import InvalidInput


def require_uuid(value: object, name: str) -> None:
    if type(value) is not UUID:
        raise InvalidInput(name)


def parse_uuid(value: object, name: str) -> UUID:
    """Parse the hyphenated UUID form used by the v1 request contract."""
    if type(value) is not str or len(value) != 36:
        raise InvalidInput(name)
    try:
        parsed = UUID(value)
    except ValueError:
        raise InvalidInput(name) from None
    if value.lower() != str(parsed):
        raise InvalidInput(name)
    return parsed


class PrincipalKind(StrEnum):
    HUMAN = "human"
    EXECUTOR = "executor"


class Role(StrEnum):
    """Identify the actor's function for a domain operation.

    Requesters submit their work, approvers decide for another human,
    reviewers read scoped evidence, and executors handle internal dispatch.
    Human roles may overlap. Actual permissions come from authority records.
    """

    REQUESTER = "requester"
    APPROVER = "approver"
    REVIEWER = "reviewer"
    EXECUTOR = "executor"

    @property
    def principal_kind(self) -> PrincipalKind:
        if self is Role.EXECUTOR:
            return PrincipalKind.EXECUTOR
        return PrincipalKind.HUMAN


@dataclass(frozen=True, slots=True)
class TenantRef:
    tenant_id: UUID

    def __post_init__(self) -> None:
        require_uuid(self.tenant_id, "tenant_id")


@dataclass(frozen=True, slots=True)
class PrincipalRef:
    tenant_id: UUID
    principal_id: UUID
    kind: PrincipalKind

    def __post_init__(self) -> None:
        require_uuid(self.tenant_id, "tenant_id")
        require_uuid(self.principal_id, "principal_id")
        if type(self.kind) is not PrincipalKind:
            raise InvalidInput("principal_kind")


@dataclass(frozen=True, slots=True)
class Actor:
    """A principal identified in a particular role for a proposed operation."""

    principal: PrincipalRef
    role: Role

    def __post_init__(self) -> None:
        if type(self.principal) is not PrincipalRef:
            raise InvalidInput("principal")
        if type(self.role) is not Role or self.principal.kind is not self.role.principal_kind:
            raise InvalidInput("role")


@dataclass(frozen=True, slots=True)
class RunRef:
    tenant_id: UUID
    run_id: UUID

    def __post_init__(self) -> None:
        require_uuid(self.tenant_id, "tenant_id")
        require_uuid(self.run_id, "run_id")


def parse_operation_nonce(value: object) -> UUID:
    nonce = parse_uuid(value, "key_nonce")
    if value != str(nonce) or nonce.variant != RFC_4122 or nonce.version != 7:
        raise InvalidInput("key_nonce")
    return nonce


@dataclass(frozen=True, slots=True)
class OperationKey:
    """The full namespace and nonce used for local value comparison."""

    tenant_id: UUID
    requester_id: UUID
    ticket_id: UUID
    key_nonce: UUID = field(repr=False)

    def __post_init__(self) -> None:
        require_uuid(self.tenant_id, "tenant_id")
        require_uuid(self.requester_id, "requester_id")
        require_uuid(self.ticket_id, "ticket_id")
        require_uuid(self.key_nonce, "key_nonce")
        if self.key_nonce.variant != RFC_4122 or self.key_nonce.version != 7:
            raise InvalidInput("key_nonce")

    @classmethod
    def for_requester(cls, requester: Actor, ticket_id: UUID, key_nonce: UUID) -> "OperationKey":
        if type(requester) is not Actor or requester.role is not Role.REQUESTER:
            raise InvalidInput("requester")
        return cls(requester.principal.tenant_id, requester.principal.principal_id, ticket_id, key_nonce)


@dataclass(frozen=True, slots=True)
class OperationRef:
    run: RunRef
    operation_id: UUID
    key: OperationKey
    executor: Actor

    def __post_init__(self) -> None:
        if type(self.run) is not RunRef:
            raise InvalidInput("run")
        require_uuid(self.operation_id, "operation_id")
        if type(self.key) is not OperationKey or self.key.tenant_id != self.run.tenant_id:
            raise InvalidInput("operation_key")
        if type(self.executor) is not Actor or self.executor.role is not Role.EXECUTOR:
            raise InvalidInput("executor")
        if (
            self.executor.principal.tenant_id != self.run.tenant_id
            or self.executor.principal.principal_id == self.key.requester_id
        ):
            raise InvalidInput("executor")
