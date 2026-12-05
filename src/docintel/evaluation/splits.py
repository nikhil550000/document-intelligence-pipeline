"""Split the contracts into the dev, test, smoke and e1 lists."""

import random
from dataclasses import dataclass
from pathlib import Path

from docintel.domain.fields import CLAUSE_FIELD_NAMES
from docintel.evaluation.cuad import CuadAnswer

# Fixed before the split was ever run, so it could not be chosen after seeing it.
SPLIT_SEED = 2026
DEV_SIZE = 100
SMOKE_SIZE = 5
# Part of dev, for comparisons too slow to run on all of it, such as OCR.
E1_SIZE = 50
MIN_POSITIVES_IN_DEV = 3


@dataclass(frozen=True)
class Splits:
    """The lists of contract file names, each sorted."""

    dev: list[str]
    test: list[str]
    smoke: list[str]
    e1: list[str]


def find_positive_contracts(
    answers: dict[str, dict[str, CuadAnswer]],
) -> dict[str, set[str]]:
    """Returns, for each clause field, the contracts where CUAD's answer is Yes."""
    positives_by_field: dict[str, set[str]] = {}
    for field_name in CLAUSE_FIELD_NAMES:
        positives_by_field[field_name] = set()

    for contract, answers_by_field in answers.items():
        for field_name in CLAUSE_FIELD_NAMES:
            if answers_by_field[field_name].answer == "Yes":
                positives_by_field[field_name].add(contract)
    return positives_by_field


def split_contracts(
    contracts: list[str],
    positives_by_field: dict[str, set[str]],
    seed: int,
    dev_size: int,
    smoke_size: int,
    e1_size: int,
    min_positives_in_dev: int,
    left_out: set[str],
) -> Splits:
    """Picks the dev contracts so that every clause field has enough positives.

    Args:
        contracts: Every contract file name.
        positives_by_field: For each clause field, the contracts that are positive.
        seed: Seed for the shuffle.
        dev_size: How many contracts `dev` has before any is left out.
        smoke_size: How many contracts `smoke` has, taken from `dev`.
        e1_size: How many contracts `e1` has, taken from `dev`; it holds `smoke`.
        min_positives_in_dev: The positives each field gets in `dev`, where the
            contracts have enough of them.
        left_out: Contracts that go in no list. They are taken out once `dev` is
            filled, so every other contract stays in the list it would have had.
    """
    shuffled = sorted(contracts)
    random.Random(seed).shuffle(shuffled)

    # Rarest field first, so the contracts added for it also count for the
    # commoner fields. Fields with the same count go in alphabetical order.
    counts_and_names = []
    for field_name, positives in positives_by_field.items():
        counts_and_names.append((len(positives), field_name))
    counts_and_names.sort()

    dev: list[str] = []
    for _, field_name in counts_and_names:
        positives = positives_by_field[field_name]
        positives_in_dev = len(positives.intersection(dev))
        for contract in shuffled:
            if positives_in_dev >= min_positives_in_dev:
                break
            if contract in positives and contract not in dev:
                dev.append(contract)
                positives_in_dev += 1

    for contract in shuffled:
        if len(dev) >= dev_size:
            break
        if contract not in dev:
            dev.append(contract)

    kept_dev = []
    for contract in dev:
        if contract not in left_out:
            kept_dev.append(contract)

    smoke = first_of_dev(shuffled, kept_dev, smoke_size)
    e1 = first_of_dev(shuffled, kept_dev, e1_size)
    test = sorted(set(contracts).difference(dev).difference(left_out))
    return Splits(dev=sorted(kept_dev), test=test, smoke=smoke, e1=e1)


def first_of_dev(shuffled: list[str], dev: list[str], size: int) -> list[str]:
    """The first contracts of dev in the shuffled order, sorted.

    A seeded random sample of dev, not only the contracts added for rare fields.
    Two sizes taken this way nest: the smaller list is part of the larger.
    """
    chosen: list[str] = []
    for contract in shuffled:
        if len(chosen) >= size:
            break
        if contract in dev:
            chosen.append(contract)
    return sorted(chosen)


def count_positives(
    positives_by_field: dict[str, set[str]], contracts: list[str]
) -> dict[str, int]:
    """Returns, for each clause field, how many of the given contracts are positive."""
    counts: dict[str, int] = {}
    for field_name, positives in positives_by_field.items():
        counts[field_name] = len(positives.intersection(contracts))
    return counts


def write_lists(splits: Splits, folder: Path) -> None:
    """Writes one file per list, such as dev.txt, one contract file name per line."""
    folder.mkdir(exist_ok=True)
    lists = {
        "dev": splits.dev,
        "test": splits.test,
        "smoke": splits.smoke,
        "e1": splits.e1,
    }
    for list_name, file_names in lists.items():
        text = "\n".join(file_names) + "\n"
        # The file is committed, so line endings must not depend on the machine.
        (folder / f"{list_name}.txt").write_text(text, encoding="utf-8", newline="\n")


def read_list(folder: Path, list_name: str) -> list[str]:
    """Reads back one list written by `write_lists`, such as "dev"."""
    # Git may check the file out with CRLF line endings; splitting on lines drops them.
    text = (folder / f"{list_name}.txt").read_text(encoding="utf-8")
    return text.splitlines()
