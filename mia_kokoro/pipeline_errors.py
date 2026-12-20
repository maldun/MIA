"""The errors of the pipeline runner."""

__all__ = [
    "BudgetExceeded",
    "BudgetExceededError",
    "NodeError",
    "PipelineError",
    "Stopped",
    "StoppedError",
]


class PipelineError(Exception):
    """The pipeline file is not valid."""


class BudgetExceededError(Exception):
    """A budget of the run is spent; the text names it (seconds, steps, tokens ...)."""


class StoppedError(Exception):
    """The user stopped the run."""


class NodeError(Exception):
    """A node failed; the text says why."""


# the names the callers use
BudgetExceeded = BudgetExceededError
Stopped = StoppedError
