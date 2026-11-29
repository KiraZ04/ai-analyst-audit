"""Shared paths and seeds. Every random step in this project uses a seed defined here."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
GT = ROOT / "groundtruth"
RUNS = ROOT / "runs"
FIXTURES = ROOT / "fixtures"

SEED_PM = 20270101       # Task 2 simulation
SEED_SURVEY = 1          # Task 3 simulation: first seed >= 1 that satisfies TRAP_CONDITION (see 01_make_data.py)
SEED_ANALYSIS = 12345    # CV splits, bootstraps, permutations in the answer-key script
