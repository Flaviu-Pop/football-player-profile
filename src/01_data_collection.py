# src/01_data_collection.py

# Step 1: Fetch Ciro Immobile's season stats from FBref via soccerdata
# Run this script ONCE —-- output saved to: data/raw/immobile_seasons_raw.csv

# Usage: python src/01_data_collection.py

import os
import sys
import time
import warnings
import pandas as pd
import soccerdata as sd


pd.set_option("display.max_columns", 50)
pd.set_option("display.float_format", "{:.3f}".format)

warnings.filterwarnings("ignore")

# Add src/ to path so config.py is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import (
    PLAYER_NAME, LEAGUE, SEASONS, STAT_TYPES,
    DATA_RAW_DIR, RAW_CSV
)

os.makedirs(DATA_RAW_DIR, exist_ok=True)


# ===== Helpers ========================================================================================================

def fetch_stat_type(fbref: sd.FBref, stat_type: str) -> pd.DataFrame:
    """
    Fetch one stat category for all configured seasons.
    Returns rows for PLAYER_NAME only.
    """
    try:
        time_init = time.time()
        df = fbref.read_player_season_stats(stat_type=stat_type)
        timme_fin = time.time()
        total_time_scraping = timme_fin-time_init
        print(f"\nTotal time for scraping is: {total_time_scraping} sec.")

        df = df.reset_index()

        # Debug: show columns on first call so you can verify names
        if stat_type == STAT_TYPES[0]:
            print(f"\n  Columns in '{stat_type}' table:")
            print(f"  {df.columns.tolist()}\n")

        # FBref player column — try common variants
        player_col = None
        for candidate in ["player", "Player", "name", "Name"]:
            if candidate in df.columns:
                player_col = candidate
                break

        if player_col is None:
            print(f"  WARNING: Could not find player column in {stat_type}.")
            print(f"  Available columns: {df.columns.tolist()}")
            return pd.DataFrame()

        mask = df[player_col].str.contains(PLAYER_NAME, case=False, na=False)
        player_df = df[mask].copy()
        player_df["stat_type"] = stat_type

        if player_df.empty:
            print(f"  WARNING: No rows found for '{PLAYER_NAME}' in {stat_type}")
        else:
            n = len(player_df)
            seasons_found = player_df.get("season", pd.Series()).unique().tolist()
            print(f"  OK  {stat_type:<12} — {n} rows | seasons: {seasons_found}")

        return player_df

    except Exception as exc:
        print(f"  ERROR in {stat_type}: {exc}")
        return pd.DataFrame()


# ===== Main ===========================================================================================================

def main():
    print("=" * 60)
    print(f" FBref Data Collection")
    print(f" Player : {PLAYER_NAME}")
    print(f" League : {LEAGUE}")
    print(f" Seasons: {SEASONS[0]} → {SEASONS[-1]}")
    print("=" * 60)

    fbref = sd.FBref(leagues=LEAGUE, seasons=SEASONS)

    all_frames = []
    columns_per_stat_type = {}

    for i, stat_type in enumerate(STAT_TYPES):
        print(f"\n[{i+1}/{len(STAT_TYPES)}] Fetching: {stat_type}")
        df = fetch_stat_type(fbref, stat_type)

        if not df.empty:
            all_frames.append(df)
            columns_per_stat_type[stat_type] = df.columns.tolist()

        # Polite delay to avoid FBref rate limiting
        if i < len(STAT_TYPES) - 1:
            time.sleep(3)

    if not all_frames:
        print("\nERROR: No data collected. Possible causes:")
        print("  1. Player name spelling — check FBref for exact name")
        print("  2. Season format — try '2017-2018' instead of '2017-18'")
        print("  3. Network/rate limit — wait and retry")
        sys.exit(1)


    raw_df = pd.concat(all_frames, ignore_index=True)


    # ===== Summary ===================================================================================================

    print("\n" + "=" * 60)
    print(" Raw Data Summary")
    print("=" * 60)
    print(f" Shape       : {raw_df.shape}")
    print(f" Stat types  : {sorted(raw_df['stat_type'].unique())}")

    if "season" in raw_df.columns:
        print(f" Seasons: {sorted(raw_df['season'].unique())}")


    print(f"\nAll rows ... ")
    print(raw_df.head(raw_df.shape[0]).to_string())
    print(f"\nRAW_CSV shape: {raw_df.shape}")


    col_names = []
    column_names = {}

    for i in range(len(raw_df.columns.tolist())):
        if raw_df.columns.tolist()[i][1] == '':
            col_names.append(raw_df.columns.tolist()[i][0])
            column_names[raw_df.columns.tolist()[i]] = raw_df.columns.tolist()[i][0]
        else:
            col_names.append(raw_df.columns.tolist()[i][1])
            column_names[raw_df.columns.tolist()[i]] = raw_df.columns.tolist()[i][1]

    raw_df.columns = col_names


    #===== Save =====================================================================================================

    raw_df.to_csv(RAW_CSV, index=False)
    print(f"\n Saved → {RAW_CSV}")

    print("=" * 60)
    print(" NEXT STEP: run python: src/02_feature_engineering.py")
    print("=" * 60)


#======================================================================================================================
if __name__ == "__main__":
    main()
