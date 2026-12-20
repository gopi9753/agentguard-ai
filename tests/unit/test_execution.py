from dataclasses import FrozenInstanceError, replace
from unittest import TestCase

from agentguard.domain.errors import InvalidInput, InvalidTransition, StaleRunState
from agentguard.domain.execution import (
    AttemptState, LifecycleEvent, LifecycleState, OperationOutcome, OperationState, RunPhase,
)


def advance(state: LifecycleState, *events: LifecycleEvent) -> LifecycleState:
    for event in events:
        state = state.advance(event, expected_phase=state.phase, expected_revision=state.revision)
    return state


class LifecycleTests(TestCase):
    # FR-008 / AC-008 / T-008, NFR-004 to NFR-006 / AC-028 to AC-030.
    def setUp(self) -> None:
        self.queued = LifecycleState()
        self.processing = advance(self.queued, LifecycleEvent.PICK_UP)
        self.ready = advance(self.processing, LifecycleEvent.BIND_ACTION)
        self.executing = advance(self.ready, LifecycleEvent.DISPATCH)
        self.reconciling = advance(self.executing, LifecycleEvent.WAIT_UNCERTAIN)

    def test_admission_pickup_and_abstention_have_no_attempt(self) -> None:
        self.assertEqual((self.queued.phase, self.queued.operation), (RunPhase.QUEUED, OperationState.UNBOUND))
        self.assertEqual(self.processing.phase, RunPhase.PROCESSING)
        finished = advance(self.processing, LifecycleEvent.NO_ACTION)
        self.assertEqual((finished.phase, finished.operation), (RunPhase.FINISHED, OperationState.NO_ACTION))
        self.assertIsNone(finished.attempt)
        self.assertIsNone(finished.outcome)
        self.assertEqual(finished.attempt_count, 0)

    def test_approval_wait_and_replacement_require_resume_before_first_attempt(self) -> None:
        waiting = advance(self.ready, LifecycleEvent.REQUEST_APPROVAL)
        self.assertEqual((waiting.phase, waiting.operation), (RunPhase.AWAITING_APPROVAL, OperationState.READY))
        self.assertIsNone(waiting.outcome)
        self.assertEqual(waiting.attempt_count, 0)
        with self.assertRaises(InvalidTransition):
            advance(waiting, LifecycleEvent.DISPATCH)
        replaced = advance(waiting, LifecycleEvent.REQUEST_APPROVAL)
        self.assertEqual(replaced.revision, waiting.revision + 1)
        executing = advance(replaced, LifecycleEvent.RESUME_APPROVED, LifecycleEvent.DISPATCH)
        self.assertEqual((executing.phase, executing.operation), (RunPhase.EXECUTING, OperationState.ACTIVE))
        self.assertEqual(executing.attempt, AttemptState.ACTIVE)
        self.assertEqual(executing.attempt_count, 1)
        self.assertEqual(executing.outcome, OperationOutcome.EXECUTION_IN_PROGRESS)

    def test_pre_dispatch_closure_can_finish_queued_processing_or_waiting(self) -> None:
        waiting = advance(self.ready, LifecycleEvent.REQUEST_APPROVAL)
        for state in (self.queued, self.processing, self.ready, waiting):
            with self.subTest(phase=state.phase):
                finished = advance(state, LifecycleEvent.CLOSE_BEFORE_DISPATCH)
                self.assertEqual(finished.phase, RunPhase.FINISHED)
                self.assertEqual(finished.operation, OperationState.REJECTED)
                self.assertEqual(finished.outcome, OperationOutcome.REJECTED_BEFORE_EXECUTION)
                self.assertIsNone(finished.attempt)

    def test_timeout_preserves_uncertainty_until_proven_closure(self) -> None:
        self.assertEqual(self.reconciling.phase, RunPhase.RECONCILING)
        self.assertEqual(self.reconciling.operation, OperationState.UNRESOLVED)
        self.assertEqual(self.reconciling.attempt, AttemptState.UNRESOLVED)
        self.assertEqual(self.reconciling.outcome, OperationOutcome.OUTCOME_UNCERTAIN)
        with self.assertRaises(InvalidTransition):
            advance(self.reconciling, LifecycleEvent.DISPATCH)
        stopped = advance(self.reconciling, LifecycleEvent.CONFIRM_NO_EFFECT)
        failed = advance(self.reconciling, LifecycleEvent.FAIL_NO_EFFECT)
        self.assertEqual(stopped.attempt, AttemptState.FENCED)
        self.assertEqual(stopped.outcome, OperationOutcome.CONFIRMED_NO_EFFECT)
        self.assertEqual(failed.attempt, AttemptState.FAILED_NO_EFFECT)
        self.assertEqual(failed.outcome, OperationOutcome.FAILED_NO_EFFECT)
        for terminal in (stopped, failed):
            with self.subTest(outcome=terminal.outcome), self.assertRaises(InvalidTransition):
                advance(terminal, LifecycleEvent.RECORD_COMMITMENT)

    def test_retry_preserves_prior_failure_until_dispatch_and_caps_attempts(self) -> None:
        retryable = advance(self.reconciling, LifecycleEvent.RETRY_TRANSIENT_FAILURE)
        self.assertEqual((retryable.phase, retryable.operation), (RunPhase.QUEUED, OperationState.RETRYABLE))
        self.assertEqual(retryable.attempt_count, 1)
        self.assertEqual(retryable.attempt, AttemptState.FAILED_NO_EFFECT)
        stopped = advance(retryable, LifecycleEvent.CLOSE_BEFORE_DISPATCH)
        self.assertEqual(stopped.outcome, OperationOutcome.FAILED_NO_EFFECT)
        with self.assertRaises(InvalidTransition):
            advance(retryable, LifecycleEvent.DISPATCH)
        second = advance(retryable, LifecycleEvent.PICK_UP, LifecycleEvent.DISPATCH)
        self.assertEqual(second.attempt_count, 2)
        self.assertEqual(second.outcome, OperationOutcome.EXECUTION_IN_PROGRESS)
        with self.assertRaises(InvalidTransition):
            advance(second, LifecycleEvent.RETRY_TRANSIENT_FAILURE)
        self.assertEqual(advance(second, LifecycleEvent.FAIL_NO_EFFECT).phase, RunPhase.FINISHED)

    def test_retry_can_wait_for_fresh_approval_and_preserve_prior_failure(self) -> None:
        waiting = advance(self.executing, LifecycleEvent.RETRY_TRANSIENT_FAILURE,
                          LifecycleEvent.PICK_UP, LifecycleEvent.REQUEST_APPROVAL)
        self.assertEqual(waiting.operation, OperationState.READY)
        self.assertEqual(waiting.outcome, OperationOutcome.FAILED_NO_EFFECT)
        closed = advance(waiting, LifecycleEvent.CLOSE_BEFORE_DISPATCH)
        self.assertEqual(closed.outcome, OperationOutcome.FAILED_NO_EFFECT)
        resumed = advance(waiting, LifecycleEvent.RESUME_APPROVED, LifecycleEvent.DISPATCH)
        self.assertEqual(resumed.attempt_count, 2)

    def test_known_commitment_precedes_projection_and_repair_never_dispatches(self) -> None:
        for state in (self.executing, self.reconciling):
            with self.subTest(phase=state.phase):
                committed = advance(state, LifecycleEvent.RECORD_COMMITMENT)
                self.assertEqual(committed.phase, state.phase)
                self.assertEqual(committed.operation, OperationState.COMMITTED)
                self.assertEqual(committed.attempt, AttemptState.COMMITTED)
                self.assertEqual(committed.outcome, OperationOutcome.SUCCESSFULLY_COMMITTED)
                complete = advance(committed, LifecycleEvent.PROJECT_COMPLETE)
                self.assertEqual(complete.phase, RunPhase.FINISHED)
                quarantined = advance(committed, LifecycleEvent.PROJECT_AUDIT_INCOMPLETE)
                self.assertEqual(quarantined.phase, RunPhase.AUDIT_INCOMPLETE)
                repaired = advance(quarantined, LifecycleEvent.REPAIR_AUDIT)
                self.assertEqual(repaired.phase, RunPhase.FINISHED)
                for projected in (committed, complete, quarantined, repaired):
                    self.assertEqual(projected.outcome, OperationOutcome.SUCCESSFULLY_COMMITTED)
                    for event in (LifecycleEvent.DISPATCH, LifecycleEvent.RECORD_COMMITMENT,
                                  LifecycleEvent.CONFIRM_NO_EFFECT, LifecycleEvent.WAIT_UNCERTAIN):
                        with self.assertRaises(InvalidTransition):
                            advance(projected, event)

    def test_forbidden_events_and_stale_expectations_have_distinct_errors(self) -> None:
        for state, event in ((self.queued, LifecycleEvent.REQUEST_APPROVAL),
                             (self.processing, LifecycleEvent.DISPATCH),
                             (self.ready, LifecycleEvent.BIND_ACTION),
                             (self.executing, LifecycleEvent.NO_ACTION),
                             (self.executing, LifecycleEvent.CLOSE_BEFORE_DISPATCH),
                             (self.reconciling, LifecycleEvent.PROJECT_COMPLETE)):
            with self.subTest(phase=state.phase, event=event), self.assertRaises(InvalidTransition) as error:
                advance(state, event)
            self.assertEqual(error.exception.code, "invalid_transition")
        for phase, revision in ((RunPhase.PROCESSING, 1), (RunPhase.QUEUED, 2)):
            with self.subTest(phase=phase, revision=revision), self.assertRaises(StaleRunState) as error:
                self.queued.advance(LifecycleEvent.PICK_UP, expected_phase=phase, expected_revision=revision)
            self.assertEqual(error.exception.code, "stale_run_state")

    def test_snapshot_and_event_validation_are_strict_and_immutable(self) -> None:
        with self.assertRaises(FrozenInstanceError):
            self.ready.phase = RunPhase.EXECUTING
        for changes in ({"phase": "queued"}, {"operation": OperationState.ACTIVE},
                        {"attempt": AttemptState.FENCED}, {"attempt_count": 1}, {"revision": False}):
            with self.subTest(changes=changes), self.assertRaises(InvalidInput):
                replace(self.queued, **changes)
        with self.assertRaises(InvalidInput):
            self.queued.advance("pick_up", expected_phase=RunPhase.QUEUED, expected_revision=1)
        with self.assertRaises(InvalidInput):
            self.queued.advance(LifecycleEvent.PICK_UP, expected_phase=RunPhase.QUEUED, expected_revision=True)
