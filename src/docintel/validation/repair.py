"""The repair of a record: what the model is told, and a repair it did not give."""

from docintel.domain.problems import Problem, errors_in

LAYER = "repair"


def list_errors(problems: list[Problem]) -> str:
    """Writes each error on a line, with its field. Warnings are left out."""
    lines = []
    for problem in errors_in(problems):
        if problem.field is None:
            lines.append(f"- {problem.message}")
        else:
            lines.append(f"- `{problem.field}`: {problem.message}")
    return "\n".join(lines)


def no_answer(reason: str) -> Problem:
    """Gives the problem of a record whose repair got no answer from the model."""
    return Problem(LAYER, "no_answer", None, f"The repair got no answer: {reason}")
