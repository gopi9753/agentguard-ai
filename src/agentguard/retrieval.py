"""Pure evidence selection after keyword matching on a caller-scoped relation."""

from dataclasses import dataclass, field
from heapq import nsmallest
from uuid import UUID

from .domain.errors import InvalidInput
from .domain.provider import MAX_CONTEXT_UNITS
from .workflow import EvidenceBatch, EvidenceQuery, ScopedSourceUnit


@dataclass(frozen=True, slots=True)
class EligibleKeywordMatches:
    """Query-bound matches supplied by the caller in descending rank groups.

    Group order represents the upstream search rank. Each nonempty group
    contains matches of equal rank in any order. An empty outer tuple means
    no matches. The caller is responsible for query semantics and eligibility.
    """

    query: EvidenceQuery = field(repr=False)
    rank_groups: tuple[tuple[ScopedSourceUnit, ...], ...] = field(repr=False)

    def __post_init__(self) -> None:
        if type(self.query) is not EvidenceQuery:
            raise InvalidInput("evidence_query")
        if type(self.rank_groups) is not tuple:
            raise InvalidInput("keyword_rank_groups")

        tenant_id = self.query.context.operation.run.tenant_id
        seen: set[tuple[UUID, int, int]] = set()
        for group in self.rank_groups:
            if type(group) is not tuple or not group:
                raise InvalidInput("keyword_rank_group")
            for match in group:
                if type(match) is not ScopedSourceUnit:
                    raise InvalidInput("keyword_match")
                if match.tenant.tenant_id != tenant_id:
                    raise InvalidInput("keyword_match_scope")
                chunk_key = match.unit.reference.chunk_key
                if chunk_key in seen:
                    raise InvalidInput("duplicate_keyword_match")
                seen.add(chunk_key)


def select_keyword_evidence(query: EvidenceQuery, matches: EligibleKeywordMatches) -> EvidenceBatch:
    """Apply stable ties and the context cutoff to matches for the exact query.

    The existing SourceUnit cap of 800 characters and the five-unit cutoff
    keep the result within the 4,000-character P0 context budget.
    """
    if type(query) is not EvidenceQuery or type(matches) is not EligibleKeywordMatches:
        raise InvalidInput("keyword_evidence")
    if matches.query != query:
        raise InvalidInput("keyword_match_query")

    selected: list[ScopedSourceUnit] = []
    for group in matches.rank_groups:
        selected.extend(nsmallest(
            MAX_CONTEXT_UNITS - len(selected), group, key=lambda match: match.unit.reference.chunk_key
        ))
        if len(selected) == MAX_CONTEXT_UNITS:
            break
    return EvidenceBatch(query, tuple(selected))
