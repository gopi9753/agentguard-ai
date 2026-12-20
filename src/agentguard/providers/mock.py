"""Offline, deterministic provider for a small synthetic support corpus."""

from dataclasses import dataclass
from typing import Literal

from agentguard.domain.actions import CanonicalAction, ToolKey, ToolVersion
from agentguard.domain.errors import InvalidInput
from agentguard.domain.provider import (
    ActionProposal,
    CitedAnswer,
    EvidenceGap,
    ModelInput,
    ModelOutput,
    ProviderError,
    ProviderErrorCode,
    ProviderUsage,
    UsageUnit,
)

# Questions use casefold and whitespace normalization for fixture matching.
# Evidence must match the synthetic rule text in a single supplied unit.
_ACKNOWLEDGMENT_QUESTION = "please acknowledge this synthetic ticket."
_RULES = {
    _ACKNOWLEDGMENT_QUESTION: "Open synthetic tickets can be acknowledged once they are received.",
    "what is the synthetic return window?": "Synthetic returns are accepted within 14 days of delivery.",
}
_PROVIDER_VERSION = "support-mock/1"


@dataclass(frozen=True, slots=True)
class DeterministicMockProvider:
    """Generate candidates from supplied evidence with no I/O or mutable state."""

    failure: Literal[ProviderErrorCode.UNAVAILABLE, ProviderErrorCode.TIMEOUT] | None = None

    def __post_init__(self) -> None:
        if (
            self.failure is not None
            and self.failure is not ProviderErrorCode.UNAVAILABLE
            and self.failure is not ProviderErrorCode.TIMEOUT
        ):
            raise InvalidInput("mock_failure")

    def generate(self, model_input: ModelInput) -> ModelOutput:
        if model_input.budget.usage_unit is not UsageUnit.MOCK_UNITS:
            raise ProviderError(ProviderErrorCode.UNSUPPORTED_INPUT)
        if self.failure is not None:
            raise ProviderError(self.failure)

        question = " ".join(model_input.request.question.casefold().split())
        answer: CitedAnswer | EvidenceGap = EvidenceGap.INSUFFICIENT_EVIDENCE
        proposal = None

        rule = _RULES.get(question)
        if rule is not None:
            for unit in model_input.context:
                if unit.text == rule:
                    answer = CitedAnswer(rule, (unit.reference,))
                    if question == _ACKNOWLEDGMENT_QUESTION:
                        action = CanonicalAction(
                            ToolVersion(ToolKey.ACKNOWLEDGE, 1), model_input.request.ticket_id
                        )
                        proposal = ActionProposal(action)
                    break

        amount = len(model_input.request.question) + sum(len(unit.text) for unit in model_input.context)
        if isinstance(answer, CitedAnswer):
            amount += len(answer.text)
        usage = ProviderUsage(UsageUnit.MOCK_UNITS, amount)
        return ModelOutput(_PROVIDER_VERSION, answer, usage, proposal)
