"""Pure selection and offline workflow checks with synthetic keyword matches."""

import unittest
from dataclasses import FrozenInstanceError, replace
from unittest.mock import Mock
from uuid import UUID

from agentguard.domain.actions import (
    SUPPORT_WORKFLOW, ActionBinding, CanonicalAction, SupportRequest, ToolKey, ToolVersion,
)
from agentguard.domain.errors import InvalidInput
from agentguard.domain.identity import (
    Actor, OperationKey, OperationRef, PrincipalKind, PrincipalRef, Role, RunRef, TenantRef,
)
from agentguard.domain.policy import DecisionReason
from agentguard.domain.provider import (
    MAX_CHUNK_CHARS,
    MAX_CONTEXT_CHARS,
    MAX_CONTEXT_UNITS,
    CitedAnswer,
    EvidenceGap,
    ProviderBudget,
    SourceReference,
    SourceUnit,
)
from agentguard.providers.mock import DeterministicMockProvider
from agentguard.retrieval import EligibleKeywordMatches, select_keyword_evidence
from agentguard.workflow import (
    EvidenceBatch,
    EvidenceQuery,
    NoAction,
    OperationContext,
    Rejected,
    ScopedSourceUnit,
    SupportWorkflow,
    WorkflowErrorCode,
    WorkflowFailure,
    WorkflowResult,
)

TENANT = TenantRef(UUID(int=1))
TICKET = UUID(int=2)
RETURN_QUESTION = "What is the synthetic return window?"
RETURN_RULE = "Synthetic returns are accepted within 14 days of delivery."
ACK_RULE = "Open synthetic tickets can be acknowledged once they are received."


def unit(document: int, text: str, *, version: int = 1, ordinal: int = 0) -> ScopedSourceUnit:
    reference = SourceReference(UUID(int=20), UUID(int=document), version, ordinal)
    return ScopedSourceUnit(TENANT, SourceUnit(reference, text))


class RetrievalTests(unittest.TestCase):
    def setUp(self) -> None:
        requester = Actor(PrincipalRef(TENANT.tenant_id, UUID(int=3), PrincipalKind.HUMAN), Role.REQUESTER)
        executor = Actor(PrincipalRef(TENANT.tenant_id, UUID(int=4), PrincipalKind.EXECUTOR), Role.EXECUTOR)
        key = OperationKey.for_requester(requester, TICKET, UUID("01234567-89ab-7def-8000-0123456789ab"))
        operation = OperationRef(RunRef(TENANT.tenant_id, UUID(int=5)), UUID(int=6), key, executor)
        context = OperationContext(operation, requester)
        self.query = EvidenceQuery(SupportRequest(SUPPORT_WORKFLOW, TICKET, RETURN_QUESTION), context, 100)
        self.budget = ProviderBudget(1, 8000, self.query.remaining_time_ms)
        self.ports = Mock(spec_set=["search", "generate", "resolve"])
        self.ports.generate.side_effect = DeterministicMockProvider().generate
        self.ports.resolve.return_value = None
        self.workflow = SupportWorkflow(self.ports, self.ports, self.ports, clock_ns=lambda: 0)

    def select(self, *groups: tuple[ScopedSourceUnit, ...]) -> EvidenceBatch:
        return select_keyword_evidence(self.query, EligibleKeywordMatches(self.query, groups))

    def run_with(self, matches: EligibleKeywordMatches) -> WorkflowResult:
        self.ports.search.side_effect = lambda query: select_keyword_evidence(query, matches)
        return self.workflow.run(matches.query.request, matches.query.context, self.budget)

    def test_relevant_supplied_matches_follow_rank_before_id(self) -> None:
        primary = unit(40, RETURN_RULE)
        secondary = unit(30, "Use the synthetic return portal to request a return.")
        batch = self.select((primary,), (secondary,))
        self.assertEqual(batch.units, (primary, secondary))
        self.assertEqual(batch.query, self.query)

    def test_rank_ties_follow_chunk_id_and_ordinal(self) -> None:
        first = unit(30, "First.", version=1, ordinal=3)
        second = unit(30, "Second.", version=1, ordinal=10)
        third = unit(30, "Third.", version=2, ordinal=0)
        fourth = unit(40, "Fourth.", version=1, ordinal=0)
        batch = self.select((fourth, second, third, first))
        self.assertEqual(batch.units, (first, second, third, fourth))

    def test_cutoff_applies_to_ties_before_lower_rank(self) -> None:
        tied = tuple(unit(doc, "Return policy.") for doc in range(30, 37))
        batch = self.select(tuple(reversed(tied)), (unit(21, "More information."),))
        self.assertEqual(batch.units, tied[:MAX_CONTEXT_UNITS])

    def test_result_limit_counts_units_across_ranks(self) -> None:
        highest = unit(40, RETURN_RULE)
        tied = tuple(unit(doc, "Return policy.") for doc in range(30, 35))
        self.assertEqual(self.select((highest,), tied).units, (highest, *tied[:4]))

    def test_chunk_and_total_context_character_boundaries(self) -> None:
        units = tuple(unit(doc, "é" * MAX_CHUNK_CHARS) for doc in range(30, 35))
        batch = self.select(units)
        self.assertEqual(sum(len(match.unit.text) for match in batch.units), MAX_CONTEXT_CHARS)
        with self.assertRaisesRegex(InvalidInput, "source_text"):
            unit(35, "é" * (MAX_CHUNK_CHARS + 1))

    def test_immutable_matches_and_selection_preserve_reference_and_text(self) -> None:
        match = unit(31, RETURN_RULE, version=3, ordinal=2)
        matches = EligibleKeywordMatches(self.query, ((match,),))
        batch = select_keyword_evidence(self.query, matches)
        self.assertIs(batch.units[0].unit.reference, match.unit.reference)
        self.assertIs(batch.units[0], match)
        with self.assertRaises(FrozenInstanceError):
            matches.rank_groups = ()
        with self.assertRaises(FrozenInstanceError):
            batch.units = ()
        self.assertNotIn(RETURN_RULE, repr(matches))
        self.assertNotIn(RETURN_RULE, repr(batch))

    def test_reordering_ties_and_repeating_selection_is_deterministic(self) -> None:
        first = unit(31, RETURN_RULE)
        second = unit(32, "Returns portal.")
        expected = self.select((first, second))
        self.assertEqual(self.select((second, first)), expected)
        self.assertEqual(self.select((first, second)), expected)

    def test_rejects_malformed_inputs(self) -> None:
        match = unit(31, RETURN_RULE)
        for groups in (None, [], ([match],), ((),), ((match.unit,),)):
            with self.subTest(groups_type=type(groups)), self.assertRaises(InvalidInput):
                EligibleKeywordMatches(self.query, groups)
        with self.assertRaises(InvalidInput):
            EligibleKeywordMatches(self.query.request, ((match,),))
        with self.assertRaises(InvalidInput):
            select_keyword_evidence(self.query, ((match,),))
        with self.assertRaises(InvalidInput):
            select_keyword_evidence(self.query.request, EligibleKeywordMatches(self.query, ()))

    def test_rejects_duplicate_chunk_identity_across_ranks(self) -> None:
        first = unit(31, RETURN_RULE)
        other_source = replace(first.unit.reference, source_id=UUID(int=21))
        duplicate = replace(first, unit=replace(first.unit, reference=other_source))
        with self.assertRaisesRegex(InvalidInput, "duplicate_keyword_match"):
            self.select((first,), (duplicate,))

    def test_rejects_foreign_tenant_even_past_cutoff(self) -> None:
        valid = tuple(unit(doc, RETURN_RULE) for doc in range(30, 35))
        foreign = replace(unit(35, RETURN_RULE), tenant=TenantRef(UUID(int=9)))
        with self.assertRaisesRegex(InvalidInput, "keyword_match_scope"):
            self.select(valid, (foreign,))

    def test_rejects_mismatched_query_or_requester_scope(self) -> None:
        matches = EligibleKeywordMatches(self.query, ((unit(31, RETURN_RULE),),))
        context = self.query.context
        requester = replace(context.requester, principal=replace(context.requester.principal, principal_id=UUID(int=9)))
        operation = replace(context.operation, key=replace(context.operation.key, requester_id=UUID(int=9)))
        for query in (
            replace(self.query, request=replace(self.query.request, question="What is the directory?")),
            replace(self.query, context=OperationContext(operation, requester)),
        ):
            with self.subTest(query=query), self.assertRaisesRegex(InvalidInput, "keyword_match_query"):
                select_keyword_evidence(query, matches)

    def test_empty_evidence_reaches_existing_insufficient_evidence_result(self) -> None:
        self.assertEqual(self.select().units, ())
        result = self.run_with(EligibleKeywordMatches(self.query, ()))
        self.assertIsInstance(result, NoAction)
        self.assertIs(result.answer.answer, EvidenceGap.INSUFFICIENT_EVIDENCE)
        self.assertEqual(result.answer.dependencies, ())
        self.ports.resolve.assert_not_called()

    def test_irrelevant_query_with_no_supplied_matches_abstains(self) -> None:
        query = replace(self.query, request=replace(self.query.request, question="How do I calibrate a telescope?"))
        result = self.run_with(EligibleKeywordMatches(query, ()))
        self.assertIsInstance(result, NoAction)
        self.assertEqual(result.answer.answer_status, "insufficient_evidence")
        self.assertEqual(self.ports.generate.call_args.args[0].context, ())
        self.ports.resolve.assert_not_called()

    def test_workflow_cites_supplied_match_and_preserves_all_dependencies(self) -> None:
        primary = unit(40, RETURN_RULE, version=2, ordinal=3)
        secondary = unit(31, "Returns portal.")
        matches = EligibleKeywordMatches(self.query, ((primary,), (secondary,)))
        result = self.run_with(matches)
        self.assertIsInstance(result, NoAction)
        self.assertEqual(result.answer.answer, CitedAnswer(RETURN_RULE, (primary.unit.reference,)))
        self.assertEqual(result.answer.dependencies, (primary.unit.reference, secondary.unit.reference))
        self.assertEqual(self.ports.generate.call_args.args[0].context, (primary.unit, secondary.unit))
        self.ports.resolve.assert_not_called()

    def test_keyword_match_without_supporting_text_still_abstains(self) -> None:
        match = unit(31, "A return request can be submitted through the portal.")
        result = self.run_with(EligibleKeywordMatches(self.query, ((match,),)))
        self.assertIsInstance(result, NoAction)
        self.assertIs(result.answer.answer, EvidenceGap.INSUFFICIENT_EVIDENCE)
        self.assertEqual(result.answer.dependencies, (match.unit.reference,))
        self.ports.resolve.assert_not_called()

    def test_workflow_stops_scope_mismatch_before_provider(self) -> None:
        match = unit(31, RETURN_RULE)
        stale_query = replace(self.query, remaining_time_ms=90)
        matches = EligibleKeywordMatches(stale_query, ((match,),))
        result = self.run_with(matches)
        self.assertEqual(result, WorkflowFailure(WorkflowErrorCode.INVALID_EVIDENCE))
        self.ports.generate.assert_not_called()
        self.ports.resolve.assert_not_called()

    def test_keyword_evidence_does_not_grant_action_authority(self) -> None:
        request = replace(self.query.request, question="Please acknowledge this synthetic ticket.")
        query = replace(self.query, request=request)
        result = self.run_with(EligibleKeywordMatches(query, ((unit(31, ACK_RULE),),)))
        self.assertIsInstance(result, Rejected)
        self.assertIs(result.decision.reason, DecisionReason.AUTHORITY_UNAVAILABLE)
        action = CanonicalAction(ToolVersion(ToolKey.ACKNOWLEDGE, 1), TICKET)
        self.ports.resolve.assert_called_once_with(ActionBinding(query.context.operation, action))
