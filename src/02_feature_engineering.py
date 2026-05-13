# src/02_feature_engineering.py

# Step 2: Clean raw data

# Input : data/raw/immobile_seasons_raw.csv
# Output: data/processed/immobile_seasons_clean.csv

# Usage:  python src/02_feature_engineering.py

import os
import sys
import warnings
import pandas as pd
import numpy as np
import matplotlib as plt
import config


warnings.filterwarnings("ignore")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import (
    RAW_CSV, CLEAN_CSV, DATA_PROC_DIR,
    SEASON_LABELS, PLAYER_NAME
)

os.makedirs(DATA_PROC_DIR, exist_ok=True)

plt.rcParams["figure.figsize"] = (12, 5)
pd.set_option("display.max_columns", 50)
pd.set_option("display.float_format", "{:.3f}".format)


# ===== Column name normalization =====================================================================================

# FBref column names can vary slightly between soccerdata versions.
# This map covers the most common variants → standardized names used in config.py

general = ['league', 'season', 'team', 'player', 'nation', 'pos',  'age',  'born']
standard_KPIs = ['season', 'MP', 'Starts', 'Min', '90s', 'Gls', 'Ast', 'G+A', 'G-PK', 'PK', 'PKatt', 'CrdY', 'CrdR',
                 'Gls.1', 'Ast.1', 'G+A.1', 'G-PK.1', 'G+A-PK']
shooting_KPIs = ['season', '90s.1', 'Gls.2', 'Sh', 'SoT', 'SoT%', 'Sh/90', 'SoT/90', 'G/Sh', 'G/SoT', 'PK.1', 'PKatt.1']
misc_KPIs = ['season', 'Fls', 'Fld', 'Off', 'Crs', 'Int', 'TklW', 'OG']


COLUMN_MAP = {
    # Standard stats
    "Gls":                       "goals",
    "Ast":                       "assists",
    "xg":                        "xg",
    "xag":                       "xag",
    "npxg":                      "npxg",
    "Min":                       "minutes",
    "minutes_90s":               "minutes_90s",
    "MP":                        "games",
    "Starts":                    "games_starts",
    "CrdY":                      "yellow_cards",
    "CrdR":                      "red_cards",

    "G+A":                       "goals+assists",

    # Shooting
    "Sh":                       "shots",
    "SoT":                      "shots_on_target",
    "SoT%":                     "shots_on_target_pct",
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
    "Tkl":                       "tackles",
    "TklW":                      "tackles_won",
    "Int":                       "interceptions",
    "blocks":                    "blocks",

    # Creation
    "sca":                       "sca",
    "gca":                       "gca",

    # Misc
    "Fls":                      "fouls_committed",
    "Fld":                      "fouls_drawn",
    "aerials_won":               "aerials_won",
    "aerials_lost":              "aerials_lost",

    # Others
    "Crs":                       "crosses",
    "OG":                        "own_goals",
    "Off":                       "off_sides",
    "PK":                        "penalties",
    "PKatt":                     "penalties_attended",

    "90s":                       "goals_per_90min",
    "G-PK":                      "goals-penalties",
    "Gls.1":                     "goals_per_game",
    "Ast.1":                     "assists_per_game",
    "G+A.1":                     "goals+assists_per_game",
    "G-PK.1":                    "goals-penalties_per_game",
    "G+A-PK":                    "goals+assists-penalties_per_game",
    "Sh/90":                     "shots_per_game",
    "SoT/90":                    "shots-on-target_per_game",
    "G/Sh":                      "goals_per_shots",
    "G/SoT":                     "goals_per_shots-on-target"
}


# ===== Helpers ========================================================================================================

def per90(series: pd.Series, minutes: pd.Series) -> pd.Series:
    """Normalize a counting stat to per-90-minutes rate."""
    return (series / minutes * 90).round(3)


def pct(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    """Safe percentage: returns NaN when denominator is 0."""
    return (numerator / denominator.replace(0, np.nan) * 100).round(1)


# ===== Main ===========================================================================================================

def main():
    print("=" * 60)
    print(" Feature Engineering")
    print(f" Input : {RAW_CSV}")
    print(f" Output: {CLEAN_CSV}")
    print("=" * 60)


    # ===== Load ======================================================================================================
    if not os.path.exists(RAW_CSV):
        print(f"\nERROR: Raw CSV not found at {RAW_CSV}")
        print("Run 01_data_collection.py first.")
        sys.exit(1)

    raw = pd.read_csv(RAW_CSV)

    print(f"\nLoaded raw data: {raw.shape}")
    print(f"Stat types present: {raw['stat_type'].unique()}")


    # ===== One row per season, columns from all stat types ============================================================

    # Drop duplicate columns (player, season appear in every stat_type block)
    id_cols = ["season", "player", "team", "stat_type"]
    id_cols = [c for c in id_cols if c in raw.columns]

    # Separate each stat type, drop the stat_type tag, then merge on season
    stat_frames = {}


    my_stat_frames = {}
    my_stat_frames['general'] = raw[general][0:len(config.SEASONS)]


    for stype, group in raw.groupby(by="stat_type", sort=False):
        group = group.drop(columns=["stat_type"], errors="ignore")
        # Drop fully duplicate rows
        group = group.drop_duplicates(subset=["season"] if "season" in group.columns else None)
        stat_frames[stype] = group
        my_col = str(stype)
        my_col = my_col + '_KPIs'
        if my_col == 'misc_KPIs':
            my_stat_frames[stype] = group[misc_KPIs][:]
        elif my_col == 'shooting_KPIs':
            my_stat_frames[stype] = group[shooting_KPIs][:]
        elif my_col == 'standard_KPIs':
            my_stat_frames[stype] = group[standard_KPIs][0:7]

    # Merge all stat frames on season
    merge_on = ["season"] + [c for c in ["player", "team"] if c in raw.columns]

    """
    df = None
    for stype, frame in stat_frames.items():
        if df is None:
            df = frame
        else:
            # Avoid duplicate columns by suffixing overlaps
            overlap = [c for c in frame.columns if c in df.columns and c not in merge_on]
            df = df.merge(frame, on=merge_on, how="outer")
    """

    my_merged_df = None
    for stype, frame in my_stat_frames.items():
        if my_merged_df is None:
            my_merged_df = frame
        else:
            my_merged_df = my_merged_df.merge(frame, on="season", how="outer")

    my_merged_df = my_merged_df.drop(columns=['90s.1', 'Gls.2','PK.1', 'PKatt.1'])


    # ===== Rename columns to standard names ==========================================================================

    my_merged_df = my_merged_df.rename(columns={k: v for k, v in COLUMN_MAP.items() if k in my_merged_df.columns})


    if "minutes" not in my_merged_df.columns and "minutes_90s" in my_merged_df.columns:
        my_merged_df["minutes"] = my_merged_df["minutes_90s"] * 90
    elif "minutes" not in my_merged_df.columns:
        print("WARNING: Could not find a minutes column. Per-90 stats will be NaN.")
        my_merged_df["minutes"] = np.nan

    my_merged_df["minutes"] = pd.to_numeric(my_merged_df["minutes"], errors="coerce")

    # ── --------------------------------------- Summary ───────────────────────────────────────────────────────────────
    print("\n========================== Clean Data Summary =============================================")
    print(f"Shape  : {my_merged_df.shape}")
    print(f"Seasons: {my_merged_df['season'].tolist() if 'season' in my_merged_df.columns else 'N/A'}")


    # ===== Save =======================================================================================================

    my_merged_df.to_csv(CLEAN_CSV, index=False)
    print(f"\nSaved → {CLEAN_CSV}")

    print("=" * 60)
    print(" NEXT STEP: run python src/03_viz_matplotlib.py")
    print("=" * 60)


# =====================================================================================================================
if __name__ == "__main__":
    main()
