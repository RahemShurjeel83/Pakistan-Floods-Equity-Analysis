import pandas as pd
from pypdf import PdfReader

PROVINCES = ["KHYBER PAKHTUNKHWA", "PUNJAB", "SINDH", "BALOCHISTAN"]
# Last words of the three names that wrap onto two lines in the PDF
WRAPPED = ["Abad", "Khan"]


def is_number(text):
    try:
        float(text.replace(",", ""))
        return True
    except ValueError:
        return False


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

        parts = line.split()
        # A district row is a name followed by exactly 11 numbers
        if len(parts) < 12 or not all(is_number(p) for p in parts[-11:]):
            continue

        name = " ".join(parts[:-11])
        if name == "National":
            continue
        if name in WRAPPED:
            name = first_part + " " + name

        numbers = [float(p.replace(",", "")) for p in parts[-11:]]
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