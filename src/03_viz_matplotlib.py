# src/03_viz_matplotlib.py
# Step 3: Static charts — Matplotlib & Seaborn
# Input : data/processed/immobile_seasons_clean.csv
# Output: outputs/matplotlib/*.png
#
# Charts produced:
#   01_goals_xg_per90.png         — Goals vs xG per 90 across seasons
#   02_attacking_trends.png       — Multi-metric attacking line chart
#   03_pressing_physical.png      — Pressing & defensive metrics
#   04_minutes_availability.png   — Minutes played per season
#   05_full_heatmap.png           — All metrics heatmap across seasons
#
# Usage:
#   python src/03_viz_matplotlib.py

# ── TO BE COMPLETED IN PHASE B ─────────────────────────────────────────────────
# This file will be built after data collection and feature engineering
# are confirmed working correctly in steps 01 and 02.

import os
import sys
import warnings
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import numpy as np

warnings.filterwarnings("ignore")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import (
    CLEAN_CSV, OUT_MPL_DIR, PLAYER_NAME,
    COLOR_PRIMARY, COLOR_ACCENT, COLOR_HIGHLIGHT, COLOR_DECLINE,
    NOTABLE_SEASONS, SEASON_COLORS, FIG_SIZE_WIDE, FIG_SIZE_TALL, DPI
)

os.makedirs(OUT_MPL_DIR, exist_ok=True)


def load_data() -> pd.DataFrame:
    if not os.path.exists(CLEAN_CSV):
        print(f"ERROR: Clean CSV not found at {CLEAN_CSV}")
        print("Run 02_feature_engineering.py first.")
        sys.exit(1)
    return pd.read_csv(CLEAN_CSV)


def main():
    print("=" * 60)
    print(f" Matplotlib Visualizations — {PLAYER_NAME}")
    print("=" * 60)

    df = load_data()
    print(f"Loaded: {df.shape} | Seasons: {df['season'].tolist()}")

    # ── Chart 1: Goals vs xG per 90 ───────────────────────────────────────────
    # TODO: implement in Phase B
    print("\n[1/5] Goals vs xG per 90 — TO BE IMPLEMENTED")

    # ── Chart 2: Attacking trends ──────────────────────────────────────────────
    print("[2/5] Attacking trends — TO BE IMPLEMENTED")

    # ── Chart 3: Pressing & physical ──────────────────────────────────────────
    print("[3/5] Pressing & physical — TO BE IMPLEMENTED")

    # ── Chart 4: Minutes availability ─────────────────────────────────────────
    print("[4/5] Minutes availability — TO BE IMPLEMENTED")

    # ── Chart 5: Full heatmap ─────────────────────────────────────────────────
    print("[5/5] Full heatmap — TO BE IMPLEMENTED")

    print("\n Phase B visualization will be built here.")
    print("=" * 60)


if __name__ == "__main__":
    main()
