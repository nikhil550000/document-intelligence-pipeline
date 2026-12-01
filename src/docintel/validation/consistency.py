"""The second check: the answers of a record must agree with each other."""

from datetime import date

from docintel.domain.fields import CLAUSE_FIELD_NAMES, NON_CLAUSE_FIELDS
from docintel.domain.problems import Problem, Severity
from docintel.domain.record import ClauseAnswer, ContractRecord, PartiesAnswer

LAYER = "consistency"

# A date outside these years is more likely a misreading than a contract's date.
FIRST_YEAR = 1980
LAST_YEAR = 2100


def check_consistency(record: ContractRecord) -> list[Problem]:
    """Checks the record against every rule, and returns the problems found."""
    problems = []
    problems += find_clauses_without_quote(record)
    problems += find_values_without_quote(record)
    problems += find_dates_out_of_range(record)
    problems += find_effective_after_expiration(record)
    problems += find_notice_without_renewal(record)
    problems += find_fewer_than_two_parties(record)
    return problems


def find_clauses_without_quote(record: ContractRecord) -> list[Problem]:
    """Finds the clauses marked present with no quote to show them.

    A clause marked absent may have a quote: it can be what shows the absence.
    """
    problems = []
    for field_name in CLAUSE_FIELD_NAMES:
        answer: ClauseAnswer = getattr(record, field_name)
        if answer.present and not answer.evidence:
            message = "The clause is marked present and has no quote."
            problems.append(Problem(LAYER, "clause_without_quote", field_name, message))
    return problems


def find_values_without_quote(record: ContractRecord) -> list[Problem]:
    """Finds the answers, other than clauses, that no quote supports."""
    problems = []
    for field in NON_CLAUSE_FIELDS:
        answer = getattr(record, field.name)
        if isinstance(answer, PartiesAnswer):
            is_answered = len(answer.names) > 0
        else:
            is_answered = answer.value is not None
        if is_answered and not answer.evidence:
            message = "The field has an answer and no quote."
            problems.append(Problem(LAYER, "value_without_quote", field.name, message))
    return problems


def find_dates_out_of_range(record: ContractRecord) -> list[Problem]:
    """Finds the dates too early or too late to be a contract's."""
    answers = {
        "agreement_date": record.agreement_date.value,
        "effective_date": record.effective_date.value,
        "expiration_date": record.expiration_date.value,
    }
    problems = []
    for field_name, value in answers.items():
        # Null and perpetual are answers too, and are in no year.
        if not isinstance(value, date):
            continue
        if not FIRST_YEAR <= value.year <= LAST_YEAR:
            message = f"{value} is not between {FIRST_YEAR} and {LAST_YEAR}."
            problems.append(Problem(LAYER, "date_out_of_range", field_name, message))
    return problems


def find_effective_after_expiration(record: ContractRecord) -> list[Problem]:
    """Finds a contract that ends before it takes effect."""
    effective = record.effective_date.value
    expiration = record.expiration_date.value
    if effective is None or not isinstance(expiration, date):
        return []
    if effective <= expiration:
        return []
    message = f"{effective} is after the expiration date, {expiration}."
    return [Problem(LAYER, "effective_after_expiration", "effective_date", message)]


def find_notice_without_renewal(record: ContractRecord) -> list[Problem]:
    """Finds a notice period to stop a renewal where no renewal is given."""
    notice = record.notice_to_terminate_renewal.value
    if notice is None or record.renewal_term.value is not None:
        return []
    return [
        Problem(
            LAYER,
            "notice_without_renewal",
            "notice_to_terminate_renewal",
            "There is a notice period and no renewal term.",
            Severity.WARNING,
        )
    ]


def find_fewer_than_two_parties(record: ContractRecord) -> list[Problem]:
    """Finds a contract that names one party, or none."""
    if len(record.parties.names) >= 2:
        return []
    return [
        Problem(
            LAYER,
            "fewer_than_two_parties",
            "parties",
            "Fewer than two parties are named.",
            Severity.WARNING,
        )
    ]
