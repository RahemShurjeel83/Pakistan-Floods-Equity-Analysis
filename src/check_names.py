import difflib
import re

import pandas as pd


def clean(name):
    # "T.T. Singh" -> "ttsingh": ignore case, spaces and punctuation
    return re.sub(r"[^a-z]", "", str(name).lower())


poverty = pd.read_csv("data/processed/poverty.csv")
borders = pd.read_csv("data/raw/rainfall_jul_aug_2022.csv")
flood = pd.read_excel("data/raw/unosat_flood_jul_aug_2022.xlsx",
                      sheet_name="Statistics the whole country")

sources = {
    "BORDERS": borders["district"].dropna().str.strip(),
    "FLOOD": flood.iloc[:, 0].dropna().astype(str).str.strip(),
}

for label, names in sources.items():
    exact = poverty["district"].isin(set(names)).sum()
    lookup = {clean(n): n for n in names}
    missing = [d for d in poverty["district"] if clean(d) not in lookup]

    print(f"\n=== {label} ===")
    print("Exact matches:", exact, "of", len(poverty))
    print("After basic cleaning:", len(poverty) - len(missing))
    for district in missing:
        close = difflib.get_close_matches(clean(district), list(lookup), n=3, cutoff=0.5)
        print(f"  {district} -> {[lookup[c] for c in close]}")