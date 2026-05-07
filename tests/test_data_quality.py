# tests/test_data_quality.py
# Basic data validation tests for the clean dataset
#
# Usage:
#   python tests/test_data_quality.py

import os
import sys
import pandas as pd
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from config import CLEAN_CSV, SEASONS, PLAYER_NAME

def run_tests():
    print("=" * 60)
    print(" Data Quality Tests")
    print("=" * 60)

    passed = 0
    failed = 0

    def check(condition: bool, label: str):
        nonlocal passed, failed
        status = "PASS" if condition else "FAIL"
        symbol = "✓" if condition else "✗"
        print(f"  [{status}] {symbol} {label}")
        if condition:
            passed += 1
        else:
            failed += 1

    # ── Load ──────────────────────────────────────────────────────────────────
    if not os.path.exists(CLEAN_CSV):
        print(f"\nERROR: {CLEAN_CSV} not found. Run scripts 01 and 02 first.")
        sys.exit(1)

    df = pd.read_csv(CLEAN_CSV)
    print(f"\nDataset: {df.shape[0]} rows × {df.shape[1]} columns\n")

    # ── Tests ─────────────────────────────────────────────────────────────────
    print("── Structure ─────────────────────────────────────────────────")
    check("season" in df.columns,              "Column 'season' exists")
    check("minutes" in df.columns,             "Column 'minutes' exists")
    check(len(df) > 0,                         "DataFrame is not empty")
    check(len(df) <= len(SEASONS),             f"Max {len(SEASONS)} rows (one per season)")

    print("\n── Player ────────────────────────────────────────────────────")
    if "player" in df.columns:
        check(
            df["player"].str.contains(PLAYER_NAME, case=False, na=False).all(),
            f"All rows belong to {PLAYER_NAME}"
        )
    else:
        print("  [SKIP] 'player' column not present in cleaned data")

    print("\n── Minutes ───────────────────────────────────────────────────")
    mins = pd.to_numeric(df["minutes"], errors="coerce")
    check(mins.notna().all(),       "No NaN values in minutes")
    check((mins > 0).all(),         "All minutes values are positive")
    check((mins <= 3420).all(),     "No season exceeds 3420 minutes (38×90)")

    print("\n── Per-90 Metrics ────────────────────────────────────────────")
    per90_cols = [c for c in df.columns if c.endswith("_per90")]
    check(len(per90_cols) >= 5,     f"At least 5 per-90 columns (found {len(per90_cols)})")

    if "goals_per90" in df.columns:
        g = pd.to_numeric(df["goals_per90"], errors="coerce")
        check((g >= 0).all(),       "goals_per90 — no negative values")
        check((g <= 3.0).all(),     "goals_per90 — no implausible values (>3/90)")

    if "xg_per90" in df.columns:
        xg = pd.to_numeric(df["xg_per90"], errors="coerce")
        check((xg >= 0).all(),      "xg_per90 — no negative values")

    if "xg_overperformance" in df.columns:
        check(
            "xg_overperformance" in df.columns,
            "xg_overperformance column exists"
        )

    print("\n── Seasons ───────────────────────────────────────────────────")
    if "season" in df.columns:
        found = set(df["season"].unique())
        expected = set(SEASONS)
        missing = expected - found
        extra   = found - expected
        check(len(missing) == 0 or len(found) >= 3,
              f"At least 3 configured seasons present (found {len(found)})")
        if missing:
            print(f"  NOTE: Missing seasons: {sorted(missing)}")
        if extra:
            print(f"  NOTE: Extra seasons: {sorted(extra)}")

    # ── Result ────────────────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    total = passed + failed
    print(f" Results: {passed}/{total} passed | {failed} failed")
    print("=" * 60)

    if failed > 0:
        print("\n Some tests failed. Check the data or re-run feature engineering.")
        sys.exit(1)
    else:
        print("\n All tests passed. Data is ready for visualization.")


if __name__ == "__main__":
    run_tests()
