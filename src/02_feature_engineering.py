# src/02_feature_engineering.py
# Step 2: Clean raw data and engineer per-90 features
# Input : data/raw/immobile_seasons_raw.csv
# Output: data/processed/immobile_seasons_clean.csv
#
# Usage:
#   python src/02_feature_engineering.py

import os
import sys
import warnings
import pandas as pd
import numpy as np

warnings.filterwarnings("ignore")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import (
    RAW_CSV, CLEAN_CSV, DATA_PROC_DIR,
    SEASON_LABELS, PLAYER_NAME
)

os.makedirs(DATA_PROC_DIR, exist_ok=True)

# ── Column name normalization ──────────────────────────────────────────────────
# FBref column names can vary slightly between soccerdata versions.
# This map covers the most common variants → standardized names used in config.py

COLUMN_MAP = {
    # Standard stats
    "goals":                     "goals",
    "assists":                   "assists",
    "xg":                        "xg",
    "xag":                       "xag",
    "npxg":                      "npxg",
    "minutes":                   "minutes",
    "minutes_90s":               "minutes_90s",
    "games":                     "games",
    "games_starts":              "games_starts",
    "cards_yellow":              "yellow_cards",
    "cards_red":                 "red_cards",

    # Shooting
    "shots":                     "shots",
    "shots_on_target":           "shots_on_target",
    "shots_on_target_pct":       "shots_on_target_pct",
    "average_shot_distance":     "avg_shot_distance",
    "xg_per_shot":               "xg_per_shot",

    # Passing
    "passes_completed":          "passes_completed",
    "passes":                    "passes_attempted",
    "passes_pct":                "pass_completion_pct",
    "passes_progressive":        "progressive_passes",
    "assisted_shots":            "key_passes",

    # Possession / carries
    "carries_progressive":       "progressive_carries",
    "progressive_passes_received": "progressive_passes_received",
    "take_ons":                  "take_ons_attempted",
    "take_ons_won":              "take_ons_won",

    # Defense
    "pressures":                 "pressures",
    "pressure_regains":          "pressure_regains",
    "tackles":                   "tackles",
    "tackles_won":               "tackles_won",
    "interceptions":             "interceptions",
    "blocks":                    "blocks",

    # Creation
    "sca":                       "sca",
    "gca":                       "gca",

    # Misc
    "fouls":                     "fouls_committed",
    "fouled":                    "fouls_drawn",
    "aerials_won":               "aerials_won",
    "aerials_lost":              "aerials_lost",
}


# ── Helpers ───────────────────────────────────────────────────────────────────

def per90(series: pd.Series, minutes: pd.Series) -> pd.Series:
    """Normalize a counting stat to per-90-minutes rate."""
    return (series / minutes * 90).round(3)


def pct(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    """Safe percentage: returns NaN when denominator is 0."""
    return (numerator / denominator.replace(0, np.nan) * 100).round(1)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print(" Feature Engineering")
    print(f" Input : {RAW_CSV}")
    print(f" Output: {CLEAN_CSV}")
    print("=" * 60)

    # ── Load ──────────────────────────────────────────────────────────────────
    if not os.path.exists(RAW_CSV):
        print(f"\nERROR: Raw CSV not found at {RAW_CSV}")
        print("Run 01_data_collection.py first.")
        sys.exit(1)

    raw = pd.read_csv(RAW_CSV)
    print(f"\nLoaded raw data: {raw.shape}")
    print(f"Stat types present: {raw['stat_type'].unique()}")

    # ── Pivot: one row per season, columns from all stat types ────────────────
    # Drop duplicate columns (player, season appear in every stat_type block)
    id_cols = ["season", "player", "team", "stat_type"]
    id_cols = [c for c in id_cols if c in raw.columns]

    # Separate each stat type, drop the stat_type tag, then merge on season
    stat_frames = {}
    for stype, group in raw.groupby("stat_type"):
        group = group.drop(columns=["stat_type"], errors="ignore")
        # Drop fully duplicate rows
        group = group.drop_duplicates(subset=["season"] if "season" in group.columns else None)
        stat_frames[stype] = group

    # Merge all stat frames on season
    merge_on = ["season"] + [c for c in ["player", "team"] if c in raw.columns]
    df = None
    for stype, frame in stat_frames.items():
        if df is None:
            df = frame
        else:
            # Avoid duplicate columns by suffixing overlaps
            overlap = [c for c in frame.columns if c in df.columns and c not in merge_on]
            frame = frame.drop(columns=overlap)
            df = df.merge(frame, on=merge_on, how="outer")

    print(f"\nAfter pivot merge: {df.shape}")

    # ── Rename columns to standard names ─────────────────────────────────────
    df = df.rename(columns={k: v for k, v in COLUMN_MAP.items() if k in df.columns})

    # ── Ensure minutes column exists ──────────────────────────────────────────
    if "minutes" not in df.columns and "minutes_90s" in df.columns:
        df["minutes"] = df["minutes_90s"] * 90
    elif "minutes" not in df.columns:
        print("WARNING: Could not find a minutes column. Per-90 stats will be NaN.")
        df["minutes"] = np.nan

    df["minutes"] = pd.to_numeric(df["minutes"], errors="coerce")

    # ── Per-90 features ───────────────────────────────────────────────────────
    mins = df["minutes"]

    count_metrics = [
        "goals", "assists", "xg", "xag", "npxg",
        "shots", "shots_on_target",
        "progressive_carries", "progressive_passes",
        "progressive_passes_received",
        "pressures", "pressure_regains",
        "tackles", "tackles_won",
        "interceptions", "blocks",
        "sca", "gca", "key_passes",
        "fouls_committed", "fouls_drawn",
        "aerials_won", "aerials_lost",
        "take_ons_attempted", "take_ons_won",
    ]

    for metric in count_metrics:
        if metric in df.columns:
            df[f"{metric}_per90"] = per90(
                pd.to_numeric(df[metric], errors="coerce"), mins
            )

    # ── Derived / percentage features ─────────────────────────────────────────
    if "goals_per90" in df.columns and "xg_per90" in df.columns:
        df["xg_overperformance"] = (df["goals_per90"] - df["xg_per90"]).round(3)

    if "pressures" in df.columns and "pressure_regains" in df.columns:
        df["pressure_success_pct"] = pct(
            pd.to_numeric(df["pressure_regains"], errors="coerce"),
            pd.to_numeric(df["pressures"],        errors="coerce")
        )

    if "tackles_won" in df.columns and "tackles" in df.columns:
        df["tackles_won_pct"] = pct(
            pd.to_numeric(df["tackles_won"], errors="coerce"),
            pd.to_numeric(df["tackles"],     errors="coerce")
        )

    if "aerials_won" in df.columns and "aerials_lost" in df.columns:
        total_aerials = (
            pd.to_numeric(df["aerials_won"],  errors="coerce") +
            pd.to_numeric(df["aerials_lost"], errors="coerce")
        )
        df["aerials_won_pct"] = pct(
            pd.to_numeric(df["aerials_won"], errors="coerce"),
            total_aerials
        )

    if "take_ons_won" in df.columns and "take_ons_attempted" in df.columns:
        df["take_ons_success_pct"] = pct(
            pd.to_numeric(df["take_ons_won"],       errors="coerce"),
            pd.to_numeric(df["take_ons_attempted"], errors="coerce")
        )

    # ── Season display label ───────────────────────────────────────────────────
    if "season" in df.columns:
        df["season_label"] = df["season"].map(SEASON_LABELS).fillna(df["season"])
        df = df.sort_values("season").reset_index(drop=True)

    # ── Summary ───────────────────────────────────────────────────────────────
    print("\n── Clean Data Summary ────────────────────────────────────────")
    print(f"Shape  : {df.shape}")
    print(f"Seasons: {df['season'].tolist() if 'season' in df.columns else 'N/A'}")

    per90_cols = [c for c in df.columns if c.endswith("_per90")]
    print(f"\nPer-90 columns created ({len(per90_cols)}):")
    for c in per90_cols:
        print(f"  {c}")

    print(f"\nSample — goals & xG per 90:")
    sample_cols = ["season", "minutes", "goals_per90", "xg_per90",
                   "xg_overperformance", "pressures_per90"]
    sample_cols = [c for c in sample_cols if c in df.columns]
    print(df[sample_cols].to_string(index=False))

    # ── Save ──────────────────────────────────────────────────────────────────
    df.to_csv(CLEAN_CSV, index=False)
    print(f"\nSaved → {CLEAN_CSV}")
    print("=" * 60)
    print(" NEXT STEP: run python src/03_viz_matplotlib.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
