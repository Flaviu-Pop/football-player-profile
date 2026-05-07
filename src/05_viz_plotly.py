# src/05_viz_plotly.py
# Step 5: Interactive dashboard — Plotly
# Input : data/processed/immobile_seasons_clean.csv
# Output: outputs/plotly/*.html
#
# Dashboards produced:
#   01_interactive_trends.html    — Multi-metric line chart with dropdown
#   02_season_comparison.html     — Season-by-season bar comparison
#   03_full_dashboard.html        — Combined interactive dashboard
#
# Usage:
#   python src/05_viz_plotly.py

# ── TO BE COMPLETED IN PHASE D ─────────────────────────────────────────────────

import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import CLEAN_CSV, OUT_PLOTLY_DIR, PLAYER_NAME
os.makedirs(OUT_PLOTLY_DIR, exist_ok=True)

def main():
    print("=" * 60)
    print(f" Plotly Interactive Dashboard — {PLAYER_NAME}")
    print(" Phase D — TO BE IMPLEMENTED")
    print("=" * 60)

if __name__ == "__main__":
    main()
