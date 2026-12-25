import hashlib
from pathlib import Path

import requests

# These two files are not in the repository, because their terms
# do not clearly allow sharing copies. See "Data sources and licences".
FILES = {
    "mpi_2019_20.pdf": (
        "https://ophi.org.uk/sites/default/files/2025-01/"
        "Pakistan_MPI_2019%E2%80%9320_%282024%29.pdf",
        "2ead59320fef933874ebbed908e31358e19dfd0974eef88db0e6cd0d65f6523a"),
    "unosat_flood_jul_aug_2022.xlsx": (
        "https://unosat.org/static/unosat_filesystem/3346/"
        "UNOSAT_Population_Exposure_FL20220808PAK_20220701_20220831.xlsx",
        "4d3f37843ca006f2148f368e234d7e5e0fec362684afda32d5fe26fc4c9f9296"),
}

for name, (url, expected) in FILES.items():
    path = Path("data/raw") / name
    if not path.exists():
        print("Downloading", name)
        response = requests.get(url, timeout=120)
        response.raise_for_status()
        path.write_bytes(response.content)
    # The fingerprint shows whether this is the same file the results are based on
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        print(f"Warning: {name} differs from the version used here, so results may change")
    else:
        print(name, "is ready")
