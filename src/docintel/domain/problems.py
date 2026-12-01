"""A problem that validation found in a model's output."""

from dataclasses import dataclass
from enum import Enum


class Severity(Enum):
    """What a problem does to a record: an error needs repair, a warning is noted."""

    ERROR = "error"
    WARNING = "warning"


@dataclass(frozen=True)
class Problem:
    """One problem, kept with the record so that a reviewer can see it.

    `field` is None when the problem belongs to the output as a whole, such as
    output that is not JSON.
    """

    layer: str
    rule: str
    field: str | None
    message: str
    severity: Severity = Severity.ERROR


def errors_in(problems: list[Problem]) -> list[Problem]:
    """Leaves the warnings out."""
    errors = []
    for problem in problems:
        if problem.severity is Severity.ERROR:
            errors.append(problem)
    return errors
