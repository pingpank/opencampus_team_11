"""Checks for the submission format of the course competition.

The course example `sample_submission.csv` (repository root) defines the format:
header `id,Umsatz`, one row per id of the test period, ids as YYMMDD followed by the product group (1-6).

Every file named `submission*.csv` anywhere in the repository (except the sample itself) is checked
against this format. To check a file from a notebook:

    from checks.test_submission import check_submission
    check_submission("3_Model/submission_v1.csv")

Run all checks with:  uv run pytest checks
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "sample_submission.csv"
COLUMNS = ["id", "Umsatz"]


def load_sample():
    return pd.read_csv(SAMPLE)


def check_submission(path):
    """Raise AssertionError if the file at `path` does not match the format of sample_submission.csv."""
    sub = pd.read_csv(path)
    sample = load_sample()
    assert list(sub.columns) == COLUMNS, f"columns must be {COLUMNS}, found {list(sub.columns)}"
    assert sub["id"].is_unique, "ids occur more than once"
    missing = set(sample["id"]) - set(sub["id"])
    extra = set(sub["id"]) - set(sample["id"])
    assert not missing, f"{len(missing)} test ids missing, e.g. {sorted(missing)[:5]}"
    assert not extra, f"{len(extra)} ids not in the test file, e.g. {sorted(extra)[:5]}"
    assert pd.api.types.is_numeric_dtype(sub["Umsatz"]), "Umsatz must be numeric"
    assert sub["Umsatz"].notna().all(), "Umsatz has missing values"
    assert np.isfinite(sub["Umsatz"]).all(), "Umsatz has infinite values"
    assert (sub["Umsatz"] >= 0).all(), "Umsatz has negative values"


# --- The example file itself: what the course expects ------------------------------------------

def test_sample_columns_and_size():
    sample = load_sample()
    assert list(sample.columns) == COLUMNS
    assert len(sample) == 1830
    assert sample["id"].is_unique


def test_sample_ids_are_test_period_and_groups():
    sample = load_sample()
    dates = pd.to_datetime((sample["id"] // 10).astype(str), format="%y%m%d")
    assert dates.min() == pd.Timestamp("2018-08-01")
    assert dates.max() == pd.Timestamp("2019-07-30")
    assert set(sample["id"] % 10) == {1, 2, 3, 4, 5, 6}


# --- Our own submission files ---------------------------------------------------------------------

SUBMISSIONS = sorted(p for p in ROOT.rglob("submission*.csv") if ".venv" not in p.parts)


@pytest.mark.parametrize("path", SUBMISSIONS, ids=[str(p.relative_to(ROOT)) for p in SUBMISSIONS])
def test_submission_matches_format(path):
    check_submission(path)


def test_check_catches_broken_file(tmp_path):
    # The check itself must fail on a wrong file: one id missing and a negative value
    broken = load_sample().iloc[1:].copy()
    broken.iloc[0, 1] = -5
    path = tmp_path / "submission_broken.csv"
    broken.to_csv(path, index=False)
    with pytest.raises(AssertionError):
        check_submission(path)
