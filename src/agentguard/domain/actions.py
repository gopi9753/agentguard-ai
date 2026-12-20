"""Canonical submission, action and approval bindings for the support workflow."""

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Literal
from uuid import UUID

from .errors import BindingConflict, InvalidInput
from .identity import Actor, OperationRef, Role, parse_uuid, require_uuid

SUPPORT_WORKFLOW = "support.ticket.v1"


@dataclass(frozen=True, slots=True)
class SupportRequest:
    workflow: Literal["support.ticket.v1"]
    ticket_id: UUID
    question: str = field(repr=False)

    def __post_init__(self) -> None:
        if type(self.workflow) is not str or self.workflow != SUPPORT_WORKFLOW:
            raise InvalidInput("workflow")
        require_uuid(self.ticket_id, "ticket_id")
        if type(self.question) is not str or not 1 <= len(self.question) <= 2000:
            raise InvalidInput("question")
        if "\x00" in self.question or any("\ud800" <= char <= "\udfff" for char in self.question):
            raise InvalidInput("question")

    @classmethod
    def from_fields(cls, fields: object) -> "SupportRequest":
        expected = {"workflow", "ticket_id", "question"}
        if (
            type(fields) is not dict
            or len(fields) != len(expected)
            or any(type(key) is not str for key in fields)
            or fields.keys() != expected
        ):
            raise InvalidInput("support_request")
        workflow, question = fields["workflow"], fields["question"]
        if type(workflow) is not str or workflow != SUPPORT_WORKFLOW:
            raise InvalidInput("workflow")
        if type(question) is not str:
            raise InvalidInput("question")
        return cls(SUPPORT_WORKFLOW, parse_uuid(fields["ticket_id"], "ticket_id"), question)

    def canonical_values(self) -> tuple[str, UUID, str]:
        return self.workflow, self.ticket_id, self.question


class ToolKey(StrEnum):
    ACKNOWLEDGE = "ticket.acknowledge"
    ESCALATE = "ticket.escalate"


@dataclass(frozen=True, slots=True)
class ToolVersion:
    key: ToolKey
    schema_version: int

    def __post_init__(self) -> None:
        if type(self.key) is not ToolKey:
            raise InvalidInput("tool_key")
        if type(self.schema_version) is not int or self.schema_version != 1:
            raise InvalidInput("schema_version")


@dataclass(frozen=True, slots=True)
class CanonicalAction:
    """The exact tool version and target of the fixed acknowledgment mutation.

    Escalation needs a reviewed parameter schema and queue allowlist before
    it can be constructed as a canonical action.
    """

    tool: ToolVersion
    ticket_id: UUID

    def __post_init__(self) -> None:
        if type(self.tool) is not ToolVersion or self.tool.key is not ToolKey.ACKNOWLEDGE:
            raise InvalidInput("tool")
        require_uuid(self.ticket_id, "ticket_id")

    def canonical_values(self) -> tuple[ToolKey, int, UUID]:
        return self.tool.key, self.tool.schema_version, self.ticket_id


@dataclass(frozen=True, slots=True)
class ActionBinding:
    operation: OperationRef
    action: CanonicalAction

    def __post_init__(self) -> None:
        if type(self.operation) is not OperationRef:
            raise InvalidInput("operation")
        if type(self.action) is not CanonicalAction:
            raise InvalidInput("action")
        if self.action.ticket_id != self.operation.key.ticket_id:
            raise BindingConflict("Action ticket does not match the operation ticket.")


@dataclass(frozen=True, slots=True)
class ApprovalBinding:
    action: ActionBinding
    policy_version: int

    def __post_init__(self) -> None:
        if type(self.action) is not ActionBinding:
            raise InvalidInput("action_binding")
        if type(self.policy_version) is not int or self.policy_version < 1:
            raise InvalidInput("policy_version")

    def validate_approver(self, approver: Actor) -> None:
        """Check actor relationships. Callers still need current scoped grants."""
        if type(approver) is not Actor or approver.role is not Role.APPROVER:
            raise InvalidInput("approver")
        operation = self.action.operation
        if (
            approver.principal.tenant_id != operation.run.tenant_id
            or approver.principal.principal_id
            in (operation.key.requester_id, operation.executor.principal.principal_id)
        ):
            raise BindingConflict("Approval requires a separate human in the operation tenant.")
