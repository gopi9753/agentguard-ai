"""Safe domain errors whose messages omit submitted values."""


class DomainError(ValueError):
    """Base class for expected domain failures."""

    code: str


class InvalidInput(DomainError):
    code = "invalid_input"

    def __init__(self, field: str) -> None:
        self.field = field
        super().__init__(f"Invalid value for {field}.")


class BindingConflict(DomainError):
    code = "binding_conflict"


class InvalidTransition(DomainError):
    code = "invalid_transition"


class StaleRunState(DomainError):
    code = "stale_run_state"
