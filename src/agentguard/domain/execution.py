"""Logical lifecycle rules for the single-action P0 workflow."""

from dataclasses import dataclass
from enum import StrEnum

from .errors import InvalidInput, InvalidTransition, StaleRunState
from .identity import OperationRef

MAX_ATTEMPTS = 2


@dataclass(frozen=True, slots=True)
class ExecutionRef:
    """Identity of a dispatched attempt, including its generation fence."""

    operation: OperationRef
    generation: int
    ordinal: int

    def __post_init__(self) -> None:
        if type(self.operation) is not OperationRef:
            raise InvalidInput("operation")
        if type(self.generation) is not int or self.generation < 1:
            raise InvalidInput("generation")
        if type(self.ordinal) is not int or not 1 <= self.ordinal <= MAX_ATTEMPTS:
            raise InvalidInput("ordinal")


class RunPhase(StrEnum):
    QUEUED = "queued"
    PROCESSING = "processing"
    AWAITING_APPROVAL = "awaiting_approval"
    EXECUTING = "executing"
    RECONCILING = "reconciling"
    FINISHED = "finished"
    AUDIT_INCOMPLETE = "audit_incomplete"


class OperationState(StrEnum):
    UNBOUND = "unbound"
    READY = "ready"
    ACTIVE = "active"
    UNRESOLVED = "unresolved"
    RETRYABLE = "retryable"
    NO_ACTION = "no_action"
    REJECTED = "rejected"
    NO_EFFECT = "no_effect"
    FAILED_NO_EFFECT = "failed_no_effect"
    COMMITTED = "committed"


class AttemptState(StrEnum):
    ACTIVE = "active"
    UNRESOLVED = "unresolved"
    FENCED = "fenced"
    FAILED_NO_EFFECT = "failed_no_effect"
    COMMITTED = "committed"


class OperationOutcome(StrEnum):
    REJECTED_BEFORE_EXECUTION = "rejected_before_execution"
    EXECUTION_IN_PROGRESS = "execution_in_progress"
    CONFIRMED_NO_EFFECT = "confirmed_no_effect"
    FAILED_NO_EFFECT = "failed_no_effect"
    SUCCESSFULLY_COMMITTED = "successfully_committed"
    OUTCOME_UNCERTAIN = "outcome_uncertain"


class LifecycleEvent(StrEnum):
    PICK_UP = "pick_up"
    BIND_ACTION = "bind_action"
    NO_ACTION = "no_action"
    REQUEST_APPROVAL = "request_approval"
    RESUME_APPROVED = "resume_approved"
    CLOSE_BEFORE_DISPATCH = "close_before_dispatch"
    DISPATCH = "dispatch"
    WAIT_UNCERTAIN = "wait_uncertain"
    CONFIRM_NO_EFFECT = "confirm_no_effect"
    FAIL_NO_EFFECT = "fail_no_effect"
    RETRY_TRANSIENT_FAILURE = "retry_transient_failure"
    RECORD_COMMITMENT = "record_commitment"
    PROJECT_COMPLETE = "project_complete"
    PROJECT_AUDIT_INCOMPLETE = "project_audit_incomplete"
    REPAIR_AUDIT = "repair_audit"


_OPERATIONS_BY_PHASE = {
    RunPhase.QUEUED: (OperationState.UNBOUND, OperationState.RETRYABLE),
    RunPhase.PROCESSING: (OperationState.UNBOUND, OperationState.READY, OperationState.RETRYABLE),
    RunPhase.AWAITING_APPROVAL: (OperationState.READY,),
    RunPhase.EXECUTING: (OperationState.ACTIVE, OperationState.COMMITTED),
    RunPhase.RECONCILING: (OperationState.UNRESOLVED, OperationState.COMMITTED),
    RunPhase.FINISHED: (
        OperationState.NO_ACTION, OperationState.REJECTED, OperationState.NO_EFFECT,
        OperationState.FAILED_NO_EFFECT, OperationState.COMMITTED,
    ),
    RunPhase.AUDIT_INCOMPLETE: (OperationState.COMMITTED,),
}

_ATTEMPTS_BY_OPERATION = {
    OperationState.UNBOUND: (None,),
    OperationState.READY: (None, AttemptState.FAILED_NO_EFFECT),
    OperationState.ACTIVE: (AttemptState.ACTIVE,),
    OperationState.UNRESOLVED: (AttemptState.UNRESOLVED,),
    OperationState.RETRYABLE: (AttemptState.FAILED_NO_EFFECT,),
    OperationState.NO_ACTION: (None,),
    OperationState.REJECTED: (None,),
    OperationState.NO_EFFECT: (AttemptState.FENCED,),
    OperationState.FAILED_NO_EFFECT: (AttemptState.FAILED_NO_EFFECT,),
    OperationState.COMMITTED: (AttemptState.COMMITTED,),
}

_OUTCOMES = {
    OperationState.REJECTED: OperationOutcome.REJECTED_BEFORE_EXECUTION,
    OperationState.ACTIVE: OperationOutcome.EXECUTION_IN_PROGRESS,
    OperationState.UNRESOLVED: OperationOutcome.OUTCOME_UNCERTAIN,
    OperationState.NO_EFFECT: OperationOutcome.CONFIRMED_NO_EFFECT,
    OperationState.COMMITTED: OperationOutcome.SUCCESSFULLY_COMMITTED,
}


@dataclass(frozen=True, slots=True)
class LifecycleState:
    """An immutable run snapshot with the state of its latest attempt.

    Events describe facts established by the caller. For example,
    RECORD_COMMITMENT requires a verified receipt, and retry requires proof
    of absence, a closed generation, and a documented transient failure.
    The transition rules check logical ordering only.
    """

    phase: RunPhase = RunPhase.QUEUED
    operation: OperationState = OperationState.UNBOUND
    attempt: AttemptState | None = None
    attempt_count: int = 0
    revision: int = 1

    def __post_init__(self) -> None:
        if type(self.phase) is not RunPhase:
            raise InvalidInput("phase")
        if type(self.operation) is not OperationState:
            raise InvalidInput("operation_state")
        if self.attempt is not None and type(self.attempt) is not AttemptState:
            raise InvalidInput("attempt_state")
        if type(self.revision) is not int or self.revision < 1:
            raise InvalidInput("revision")
        if type(self.attempt_count) is not int or not 0 <= self.attempt_count <= MAX_ATTEMPTS:
            raise InvalidInput("attempt_count")
        if self.operation not in _OPERATIONS_BY_PHASE[self.phase]:
            raise InvalidInput("operation_state")
        if self.attempt not in _ATTEMPTS_BY_OPERATION[self.operation]:
            raise InvalidInput("attempt_state")
        if (self.attempt is None) != (self.attempt_count == 0):
            raise InvalidInput("attempt_count")
        if (
            self.operation in (OperationState.READY, OperationState.RETRYABLE)
            and self.attempt_count >= MAX_ATTEMPTS
        ):
            raise InvalidInput("attempt_count")

    @property
    def outcome(self) -> OperationOutcome | None:
        if self.attempt is AttemptState.FAILED_NO_EFFECT:
            return OperationOutcome.FAILED_NO_EFFECT
        return _OUTCOMES.get(self.operation)

    def advance(
        self, event: LifecycleEvent, *, expected_phase: RunPhase, expected_revision: int
    ) -> "LifecycleState":
        if type(event) is not LifecycleEvent:
            raise InvalidInput("event")
        if type(expected_phase) is not RunPhase:
            raise InvalidInput("expected_phase")
        if type(expected_revision) is not int or expected_revision < 1:
            raise InvalidInput("expected_revision")
        if (expected_phase, expected_revision) != (self.phase, self.revision):
            raise StaleRunState("The expected run phase or revision is stale.")

        phase, operation, attempt = self._next_state(event)
        attempt_count = self.attempt_count + (event is LifecycleEvent.DISPATCH)
        return LifecycleState(phase, operation, attempt, attempt_count, self.revision + 1)

    def _next_state(self, event: LifecycleEvent) -> tuple[RunPhase, OperationState, AttemptState | None]:
        match self.phase, self.operation, event:
            case RunPhase.QUEUED, _, LifecycleEvent.PICK_UP:
                return RunPhase.PROCESSING, self.operation, self.attempt
            case RunPhase.PROCESSING, OperationState.UNBOUND, LifecycleEvent.BIND_ACTION:
                return RunPhase.PROCESSING, OperationState.READY, None
            case RunPhase.PROCESSING, OperationState.UNBOUND, LifecycleEvent.NO_ACTION:
                return RunPhase.FINISHED, OperationState.NO_ACTION, None
            case (RunPhase.PROCESSING | RunPhase.AWAITING_APPROVAL,
                  OperationState.READY | OperationState.RETRYABLE, LifecycleEvent.REQUEST_APPROVAL):
                return RunPhase.AWAITING_APPROVAL, OperationState.READY, self.attempt
            case RunPhase.AWAITING_APPROVAL, OperationState.READY, LifecycleEvent.RESUME_APPROVED:
                return RunPhase.PROCESSING, OperationState.READY, self.attempt
            case (RunPhase.QUEUED | RunPhase.PROCESSING | RunPhase.AWAITING_APPROVAL,
                  _, LifecycleEvent.CLOSE_BEFORE_DISPATCH):
                if self.attempt is AttemptState.FAILED_NO_EFFECT:
                    return RunPhase.FINISHED, OperationState.FAILED_NO_EFFECT, self.attempt
                return RunPhase.FINISHED, OperationState.REJECTED, None
            case (RunPhase.PROCESSING, OperationState.READY | OperationState.RETRYABLE,
                  LifecycleEvent.DISPATCH):
                return RunPhase.EXECUTING, OperationState.ACTIVE, AttemptState.ACTIVE
            case RunPhase.EXECUTING, OperationState.ACTIVE, LifecycleEvent.WAIT_UNCERTAIN:
                return RunPhase.RECONCILING, OperationState.UNRESOLVED, AttemptState.UNRESOLVED
            case (_, OperationState.ACTIVE | OperationState.UNRESOLVED, LifecycleEvent.CONFIRM_NO_EFFECT):
                return RunPhase.FINISHED, OperationState.NO_EFFECT, AttemptState.FENCED
            case (_, OperationState.ACTIVE | OperationState.UNRESOLVED, LifecycleEvent.FAIL_NO_EFFECT):
                return RunPhase.FINISHED, OperationState.FAILED_NO_EFFECT, AttemptState.FAILED_NO_EFFECT
            case (_, OperationState.ACTIVE | OperationState.UNRESOLVED, LifecycleEvent.RETRY_TRANSIENT_FAILURE):
                if self.attempt_count < MAX_ATTEMPTS:
                    return RunPhase.QUEUED, OperationState.RETRYABLE, AttemptState.FAILED_NO_EFFECT
            case (_, OperationState.ACTIVE | OperationState.UNRESOLVED, LifecycleEvent.RECORD_COMMITMENT):
                return self.phase, OperationState.COMMITTED, AttemptState.COMMITTED
            case (RunPhase.EXECUTING | RunPhase.RECONCILING,
                  OperationState.COMMITTED, LifecycleEvent.PROJECT_COMPLETE):
                return RunPhase.FINISHED, self.operation, self.attempt
            case (RunPhase.EXECUTING | RunPhase.RECONCILING,
                  OperationState.COMMITTED, LifecycleEvent.PROJECT_AUDIT_INCOMPLETE):
                return RunPhase.AUDIT_INCOMPLETE, self.operation, self.attempt
            case RunPhase.AUDIT_INCOMPLETE, OperationState.COMMITTED, LifecycleEvent.REPAIR_AUDIT:
                return RunPhase.FINISHED, self.operation, self.attempt
        raise InvalidTransition("The event is not allowed in the current lifecycle state.")
