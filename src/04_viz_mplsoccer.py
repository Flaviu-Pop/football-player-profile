# src/04_viz_mplsoccer.py
# Step 4: Football radar / pizza charts — mplsoccer
# Input : data/processed/immobile_seasons_clean.csv
# Output: outputs/mplsoccer/*.png
#
# Charts produced:
#   01_pizza_best_season.png      — Full pizza chart of peak season (2019-20)
#   02_pizza_comparison.png       — Side-by-side: best vs final season
#   03_bumpy_chart.png            — Ranking evolution across seasons
#
# Usage:
#   python src/04_viz_mplsoccer.py

# ── TO BE COMPLETED IN PHASE C ─────────────────────────────────────────────────

import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import CLEAN_CSV, OUT_SOCCER_DIR, PLAYER_NAME
os.makedirs(OUT_SOCCER_DIR, exist_ok=True)

def main():
    print("=" * 60)
    print(f" mplsoccer Visualizations — {PLAYER_NAME}")
    print(" Phase C — TO BE IMPLEMENTED")
    print("=" * 60)

if __name__ == "__main__":
    main()
