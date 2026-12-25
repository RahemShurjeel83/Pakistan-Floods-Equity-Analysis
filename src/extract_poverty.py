import pandas as pd
from pypdf import PdfReader

from cleaning import read_row

PROVINCES = ["KHYBER PAKHTUNKHWA", "PUNJAB", "SINDH", "BALOCHISTAN"]

reader = PdfReader("data/raw/mpi_2019_20.pdf")
rows = []
province = None

# Appendix D is on PDF pages 75-82 (Python counts from 0)
for page in reader.pages[74:82]:
    previous = ""
    for line in page.extract_text().splitlines():
        line = line.strip()
        first_part, previous = previous, line

        if line in PROVINCES:
            province = line.title()
            continue

        row = read_row(line, first_part)
        if row is None or row[0] == "National":
            continue

        name, numbers = row
        rows.append({
            "province": province,
            "district": name,
            "mpi": numbers[0],
            "headcount_pct": numbers[3],
            "intensity_pct": numbers[6],
            "population_share": numbers[9],  # needed to combine Karachi
        })

poverty = pd.DataFrame(rows)
poverty.to_csv("data/processed/poverty.csv", index=False)

print(poverty["province"].value_counts())
print("Total districts:", len(poverty))