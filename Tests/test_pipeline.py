import pandas as pd
import pytest

from cleaning import combine_districts, read_row, to_number
from names import key


def test_spellings_match():
    assert key("Bunair") == key("Buner")
    assert key("T.T. Singh") == key("Toba Tek Singh")
    assert key("Korangi") == key("Karachi East")


def test_similar_names_stay_apart():
    assert key("D. G. Khan") != key("D. I. Khan")
    assert key("Qilla Abdullah") != key("Qilla Saifullah")


# The numbers in the next three tests are made up

def test_read_district_row():
    name, numbers = read_row("Dera Example 0.25 1 2 48.5 4 5 51.0 7 8 1,234.5 10")
    assert name == "Dera Example"
    assert len(numbers) == 11
    assert numbers[0] == 0.25
    assert numbers[9] == 1234.5  # the comma is removed

    # A name that wraps onto two lines gets its first part back
    name, _ = read_row("Abad 0.25 1 2 48.5 4 5 51.0 7 8 9 10", "Shaheed Example")
    assert name == "Shaheed Example Abad"

    # Headings and rows with too few numbers are not districts
    assert read_row("District MPI Headcount Intensity") is None
    assert read_row("Dera Example 0.25 1 2") is None


def test_karachi_is_weighted_by_population():
    poverty = pd.DataFrame({
        "key": ["karachi", "karachi", "badin"],
        "district": ["Karachi East", "Korangi", "Badin"],
        "province": ["Sindh"] * 3,
        "mpi": [0.1, 0.5, 0.3],
        "headcount_pct": [10, 50, 30],
        "population_share": [3, 1, 2],
    })
    result = combine_districts(poverty).set_index("key")
    assert len(result) == 2
    assert result.loc["karachi", "district"] == "Karachi"
    # (3 x 0.1 + 1 x 0.5) / 4 = 0.2, while a plain average would give 0.3
    assert result.loc["karachi", "mpi"] == pytest.approx(0.2)
    assert result.loc["karachi", "headcount_pct"] == pytest.approx(20)
    # A district on its own keeps its values
    assert result.loc["badin", "mpi"] == pytest.approx(0.3)


def test_dash_becomes_zero():
    result = to_number(pd.Series(["-", "–", "1,234", "-5", "unknown", None]))
    assert result[:4].tolist() == [0, 0, 1234, -5]
    # Unknown or empty values stay empty instead of becoming 0
    assert result[4:].isna().all()


def test_final_table():
    data = pd.read_csv("data/processed/districts.csv")
    assert len(data) == 119
    assert data["key"].is_unique
    assert data["exposed_share"].between(0, 1).all()
    assert data[["mpi", "rainfall_mm"]].notna().all().all()