"""Precision, recall and F1 per field, per field type and over all fields."""

from dataclasses import dataclass
from statistics import mean

from docintel.domain.fields import ALL_FIELDS, FieldType
from docintel.evaluation.scoring import Counts

# With fewer answers than this, one contract moves a field's recall by over 10 points.
LOW_SUPPORT_LIMIT = 10


@dataclass(frozen=True)
class Scores:
    """Precision, recall and F1. Each is None when there is nothing to divide by."""

    precision: float | None
    recall: float | None
    f1: float | None


@dataclass(frozen=True)
class Report:
    """The scores of one set of answers, per field, per field type and overall.

    `micro` adds up the counts of all fields before dividing, so common fields
    weigh more. `macro` is the plain mean of the fields' scores.
    """

    scores_by_field: dict[str, Scores]
    scores_by_field_type: dict[FieldType, Scores]
    micro: Scores
    macro: Scores


def add_up_by_field(counts_by_contract: list[dict[str, Counts]]) -> dict[str, Counts]:
    """Adds up the counts of each field over the contracts of a set.

    Args:
        counts_by_contract: For each contract of the set, the counts of each of
            its fields that is not skipped.

    Returns:
        The counts of every field. A field skipped in every contract has none.
    """
    return {
        field.name: add_counts(
            [row[field.name] for row in counts_by_contract if field.name in row]
        )
        for field in ALL_FIELDS
    }


def score_report(counts_by_field: dict[str, Counts]) -> Report:
    """Computes the scores of one set of answers from the counts of every field."""
    scores_by_field = {
        name: scores_from_counts(counts) for name, counts in counts_by_field.items()
    }
    scores_by_field_type = {
        kind: scores_from_counts(counts)
        for kind, counts in counts_by_type(counts_by_field).items()
    }
    micro = scores_from_counts(add_counts(list(counts_by_field.values())))
    macro = mean_scores(list(scores_by_field.values()))
    return Report(scores_by_field, scores_by_field_type, micro, macro)


def counts_by_type(counts_by_field: dict[str, Counts]) -> dict[FieldType, Counts]:
    """Group counts by the type of each field in the catalogue."""
    groups: dict[FieldType, list[Counts]] = {kind: [] for kind in FieldType}
    for field in ALL_FIELDS:
        groups[field.type].append(counts_by_field[field.name])
    return {kind: add_counts(group) for kind, group in groups.items()}


def add_counts(counts_list: list[Counts]) -> Counts:
    """Adds up counts."""
    true_positives = 0
    false_positives = 0
    false_negatives = 0
    for counts in counts_list:
        true_positives += counts.true_positives
        false_positives += counts.false_positives
        false_negatives += counts.false_negatives
    return Counts(true_positives, false_positives, false_negatives)


def support(counts: Counts) -> int:
    """Gives the number of CUAD answers: contracts with an answer, or party names."""
    # Each CUAD answer is either found or missed.
    return counts.true_positives + counts.false_negatives


def is_low_support(counts: Counts) -> bool:
    """Tells whether a field's score rests on too few CUAD answers to be read alone."""
    return support(counts) < LOW_SUPPORT_LIMIT


def scores_from_counts(counts: Counts) -> Scores:
    """Compute the three scores, leaving a score undefined for a zero denominator."""
    matched = counts.true_positives
    predicted = matched + counts.false_positives
    expected = support(counts)
    return Scores(
        precision=matched / predicted if predicted else None,
        recall=matched / expected if expected else None,
        f1=2 * matched / (predicted + expected) if predicted + expected else None,
    )


def mean_scores(scores_list: list[Scores]) -> Scores:
    """Each mean includes just the fields where that score is defined."""
    return Scores(
        mean_of_defined([s.precision for s in scores_list]),
        mean_of_defined([s.recall for s in scores_list]),
        mean_of_defined([s.f1 for s in scores_list]),
    )


def mean_of_defined(values: list[float | None]) -> float | None:
    """Return the mean, or None when no field has a score."""
    defined = [value for value in values if value is not None]
    return mean(defined) if defined else None
