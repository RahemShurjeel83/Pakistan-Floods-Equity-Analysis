import subprocess
import sys

# Rainfall is not downloaded again: its CSV is already in data/raw
STEPS = ["download_data", "extract_poverty", "merge", "analyse", "make_map", "check_cutoffs"]

for step in STEPS:
    print(f"\n######## {step} ########", flush=True)
    # check=True stops the run if any step fails
    subprocess.run([sys.executable, f"src/{step}.py"], check=True)

print("\nAll steps finished.")