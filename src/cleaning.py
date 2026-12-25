import pandas as pd

# Last words of the three names that wrap onto two lines in the PDF
WRAPPED = ["Abad", "Khan"]


def is_number(text):
    try:
        float(text.replace(",", ""))
        return True
    except ValueError:
        return False


def read_row(line, line_above=""):
    # A district row is a name followed by exactly 11 numbers.
    # Returns (name, numbers), or None for any other line.
    parts = line.split()
    if len(parts) < 12 or not all(is_number(p) for p in parts[-11:]):
        return None
    name = " ".join(parts[:-11])
    if name in WRAPPED:
        name = line_above + " " + name
    return name, [float(p.replace(",", "")) for p in parts[-11:]]


def combine_districts(poverty):
    # Combine rows sharing a key, weighted by population
    poverty = poverty.copy()
    for col in ["mpi", "headcount_pct"]:
        poverty[col] = poverty[col] * poverty["population_share"]
    poverty = poverty.groupby("key", as_index=False).agg(
        district=("district", "first"), province=("province", "first"),
        mpi=("mpi", "sum"), headcount_pct=("headcount_pct", "sum"),
        weight=("population_share", "sum"))
    poverty["mpi"] /= poverty["weight"]
    poverty["headcount_pct"] /= poverty["weight"]
    poverty.loc[poverty["key"] == "karachi", "district"] = "Karachi"
    return poverty


def to_number(column):
    text = column.astype(str).str.replace(",", "").str.strip()
    text = text.str.replace(r"^[-–—−]$", "0", regex=True)  # dash = no flood detected
    return pd.to_numeric(text, errors="coerce")
