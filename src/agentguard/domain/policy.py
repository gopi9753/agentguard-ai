"""Pure evaluation of a bound support action against caller-supplied facts."""

from dataclasses import dataclass, field
from enum import StrEnum

from .actions import ActionBinding, ApprovalBinding, ToolKey, ToolVersion
from .errors import InvalidInput
from .identity import Actor, OperationRef, Role, TenantRef

_ACKNOWLEDGE_V1 = ToolVersion(ToolKey.ACKNOWLEDGE, 1)


class DecisionOutcome(StrEnum):
    ALLOW = "allow"
    DENY = "deny"
    REQUIRE_APPROVAL = "require_approval"


class DecisionReason(StrEnum):
    INVALID_BOUND_ACTION = "invalid_bound_action"
    UNSUPPORTED_TOOL = "unsupported_tool"
    AUTHORITY_UNAVAILABLE = "authority_unavailable"
    TENANT_MISMATCH = "tenant_mismatch"
    ACTION_BINDING_MISMATCH = "action_binding_mismatch"
    ACTOR_SCOPE_MISMATCH = "actor_scope_mismatch"
    POLICY_UNAVAILABLE = "policy_unavailable"
    PERMISSIONS_UNAVAILABLE = "permissions_unavailable"
    REQUESTER_PERMISSION_MISSING = "requester_permission_missing"
    EXECUTOR_PERMISSION_MISSING = "executor_permission_missing"
    TICKET_NOT_OPEN = "ticket_not_open"
    RULE_MISSING = "rule_missing"
    POLICY_DENIED = "policy_denied"
    APPROVAL_REQUIRED = "approval_required"
    EXPLICIT_ALLOW = "explicit_allow"


@dataclass(frozen=True, slots=True)
class PolicyVersion:
    """Tenant and version identify the single support policy family."""

    tenant: TenantRef
    version: int

    def __post_init__(self) -> None:
        if type(self.tenant) is not TenantRef:
            raise InvalidInput("policy_tenant")
        if type(self.version) is not int or self.version < 1:
            raise InvalidInput("policy_version")


@dataclass(frozen=True, slots=True)
class PolicyRule:
    """Within a policy version, the exact tool version and outcome identify a rule."""

    tool: ToolVersion
    outcome: DecisionOutcome

    def __post_init__(self) -> None:
        if type(self.tool) is not ToolVersion or self.tool != _ACKNOWLEDGE_V1:
            raise InvalidInput("policy_rule_tool")
        if type(self.outcome) is not DecisionOutcome:
            raise InvalidInput("policy_rule_outcome")


@dataclass(frozen=True, slots=True)
class ActionPermissions:
    """Supplied grants for the exact requester, ticket and assigned executor."""

    requester_can_submit_run: bool
    requester_can_read_ticket: bool
    requester_can_submit_ticket: bool
    executor_tools: frozenset[ToolVersion]

    def __post_init__(self) -> None:
        requester_grants = (
            self.requester_can_submit_run,
            self.requester_can_read_ticket,
            self.requester_can_submit_ticket,
        )
        if any(type(grant) is not bool for grant in requester_grants):
            raise InvalidInput("requester_permissions")
        if type(self.executor_tools) is not frozenset or any(
            type(tool) is not ToolVersion for tool in self.executor_tools
        ):
            raise InvalidInput("executor_tools")


@dataclass(frozen=True, slots=True)
class AuthoritySnapshot:
    """Evaluation input scoped to one operation and its independently resolved actors.

    A true ticket observation means the bound fixture ticket exists and is open.
    Supplied facts require a trusted caller. This value does not establish their
    authenticity, freshness or provenance.
    """

    operation: OperationRef = field(repr=False)
    requester: Actor = field(repr=False)
    executor: Actor = field(repr=False)
    permissions: ActionPermissions | None = field(repr=False)
    ticket_is_open: bool | None

    def __post_init__(self) -> None:
        if type(self.operation) is not OperationRef:
            raise InvalidInput("authority_operation")
        if type(self.requester) is not Actor or type(self.executor) is not Actor:
            raise InvalidInput("authority_actor")
        if self.permissions is not None and type(self.permissions) is not ActionPermissions:
            raise InvalidInput("authority_permissions")
        if self.ticket_is_open is not None and type(self.ticket_is_open) is not bool:
            raise InvalidInput("ticket_is_open")


@dataclass(frozen=True, slots=True)
class Decision:
    """A policy classification with scoped bindings and a stable reason."""

    outcome: DecisionOutcome
    reason: DecisionReason
    policy_version: PolicyVersion | None = field(default=None, repr=False)
    action_binding: ActionBinding | None = field(default=None, repr=False)
    rule: PolicyRule | None = None

    def __post_init__(self) -> None:
        if type(self.outcome) is not DecisionOutcome or type(self.reason) is not DecisionReason:
            raise InvalidInput("policy_decision")
        if self.policy_version is not None and type(self.policy_version) is not PolicyVersion:
            raise InvalidInput("policy_version")
        if self.action_binding is not None and type(self.action_binding) is not ActionBinding:
            raise InvalidInput("action_binding")
        if self.rule is not None and type(self.rule) is not PolicyRule:
            raise InvalidInput("policy_rule")

    @property
    def approval_binding(self) -> ApprovalBinding | None:
        """The binding a separate approval service would use to request a decision."""
        if (
            self.outcome is DecisionOutcome.REQUIRE_APPROVAL
            and self.action_binding is not None
            and self.policy_version is not None
        ):
            return ApprovalBinding(self.action_binding, self.policy_version.version)
        return None


@dataclass(frozen=True, slots=True)
class Policy:
    """A supplied policy version and its explicit rules, with no default grant."""

    version: PolicyVersion | None
    rules: frozenset[PolicyRule] = frozenset()

    def __post_init__(self) -> None:
        if self.version is not None and type(self.version) is not PolicyVersion:
            raise InvalidInput("policy_version")
        if type(self.rules) is not frozenset or any(type(rule) is not PolicyRule for rule in self.rules):
            raise InvalidInput("policy_rules")
        if self.version is None and self.rules:
            raise InvalidInput("policy_rules")

    def evaluate(self, authority: AuthoritySnapshot | None, bound_action: ActionBinding) -> Decision:
        """Classify a server-bound candidate without executing or authorizing an effect."""
        if type(bound_action) is not ActionBinding:
            return Decision(DecisionOutcome.DENY, DecisionReason.INVALID_BOUND_ACTION)
        tool = bound_action.action.tool
        if tool != _ACKNOWLEDGE_V1:
            return Decision(DecisionOutcome.DENY, DecisionReason.UNSUPPORTED_TOOL)
        if type(authority) is not AuthoritySnapshot:
            return Decision(DecisionOutcome.DENY, DecisionReason.AUTHORITY_UNAVAILABLE)

        operation = authority.operation
        tenant_id = operation.run.tenant_id
        if (
            bound_action.operation.run.tenant_id != tenant_id
            or authority.requester.principal.tenant_id != tenant_id
            or authority.executor.principal.tenant_id != tenant_id
            or (self.version is not None and self.version.tenant.tenant_id != tenant_id)
        ):
            return Decision(DecisionOutcome.DENY, DecisionReason.TENANT_MISMATCH)
        if bound_action.operation != operation or bound_action.action.ticket_id != operation.key.ticket_id:
            return Decision(DecisionOutcome.DENY, DecisionReason.ACTION_BINDING_MISMATCH)

        reason = self._eligibility_denial(authority, tool)
        if reason is not None:
            return Decision(DecisionOutcome.DENY, reason, self.version, bound_action)

        # Explicit denial wins. A required human decision cannot be bypassed by an allow.
        for outcome, reason in (
            (DecisionOutcome.DENY, DecisionReason.POLICY_DENIED),
            (DecisionOutcome.REQUIRE_APPROVAL, DecisionReason.APPROVAL_REQUIRED),
            (DecisionOutcome.ALLOW, DecisionReason.EXPLICIT_ALLOW),
        ):
            rule = PolicyRule(tool, outcome)
            if rule in self.rules:
                return Decision(outcome, reason, self.version, bound_action, rule)
        return Decision(DecisionOutcome.DENY, DecisionReason.RULE_MISSING, self.version, bound_action)

    def _eligibility_denial(self, authority: AuthoritySnapshot, tool: ToolVersion) -> DecisionReason | None:
        operation = authority.operation
        if (
            authority.requester.role is not Role.REQUESTER
            or authority.requester.principal.principal_id != operation.key.requester_id
            or authority.executor != operation.executor
        ):
            return DecisionReason.ACTOR_SCOPE_MISMATCH
        if self.version is None:
            return DecisionReason.POLICY_UNAVAILABLE
        permissions = authority.permissions
        if permissions is None:
            return DecisionReason.PERMISSIONS_UNAVAILABLE
        if not (
            permissions.requester_can_submit_run
            and permissions.requester_can_read_ticket
            and permissions.requester_can_submit_ticket
        ):
            return DecisionReason.REQUESTER_PERMISSION_MISSING
        if tool not in permissions.executor_tools:
            return DecisionReason.EXECUTOR_PERMISSION_MISSING
        if authority.ticket_is_open is not True:
            return DecisionReason.TICKET_NOT_OPEN
        return None
