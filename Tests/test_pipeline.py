import pandas as pd

from names import key


def test_spellings_match():
    assert key("Bunair") == key("Buner")
    assert key("T.T. Singh") == key("Toba Tek Singh")
    assert key("Korangi") == key("Karachi East")


def test_similar_names_stay_apart():
    assert key("D. G. Khan") != key("D. I. Khan")
    assert key("Qilla Abdullah") != key("Qilla Saifullah")


def test_final_table():
    data = pd.read_csv("data/processed/districts.csv")
    assert len(data) == 119
    assert data["key"].is_unique
    assert data["exposed_share"].between(0, 1).all()
    assert data[["mpi", "rainfall_mm"]].notna().all().all()