"""Tests for what the model is told about the errors in its record."""

from docintel.domain.problems import Problem, Severity, errors_in
from docintel.validation.repair import list_errors, no_answer


def test_each_error_is_a_line_with_its_field_and_warnings_are_left_out() -> None:
    """An error of the whole output, such as broken JSON, has no field to name."""
    problems = [
        Problem("structure", "json_invalid", None, "Invalid JSON."),
        Problem("consistency", "a_rule", "parties", "Unusual.", Severity.WARNING),
        Problem("grounding", "quote_not_found", "insurance", "Not there."),
    ]

    assert list_errors(problems) == "- Invalid JSON.\n- `insurance`: Not there."


def test_a_repair_that_got_no_answer_is_an_error_with_the_reason() -> None:
    """The record still has the errors it was to be repaired of."""
    problem = no_answer("timed out on the last of 4 attempts")

    assert problem.layer == "repair"
    assert problem.rule == "no_answer"
    assert "timed out on the last of 4 attempts" in problem.message
    assert errors_in([problem]) == [problem]
