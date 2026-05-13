# src/04_viz_mplsoccer.py

# Step 4: Football radar / pizza charts — mplsoccer

# Input : data/processed/immobile_seasons_clean.csv
# Output: outputs/mplsoccer/*.png

# Charts produced:
#   01_pizza_best_season.png      — Full pizza chart of peak season (2019-20)
#   02_pizza_comparison.png       — Side-by-side: best vs final season

# Usage:   python:   src/04_viz_mplsoccer.py

import os
import sys
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.colors import to_rgba

pd.set_option("display.max_columns", 50)
pd.set_option("display.float_format", "{:.3f}".format)

warnings.filterwarnings("ignore")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import (
    CLEAN_CSV, OUT_SOCCER_DIR, PLAYER_NAME,
    COLOR_PRIMARY, COLOR_ACCENT, COLOR_HIGHLIGHT, COLOR_DECLINE,
    SEASON_LABELS, NOTABLE_SEASONS, DPI,
)

os.makedirs(OUT_SOCCER_DIR, exist_ok=True)

try:
    from mplsoccer import PyPizza, Bumpy
    MPLSOCCER_OK = True
except ImportError:
    MPLSOCCER_OK = False
    print("WARNING: mplsoccer not installed — pizza/bumpy charts will use fallback renderers.")
    print("         Install with: pip install mplsoccer")


# ===== Palette =================================================
BG        = "#0D1117"
FG        = "#E6EDF3"
GRID      = "#21262D"
MUTED     = "#8B949E"
SKY       = COLOR_PRIMARY    # "#87CEEB"
NAVY      = COLOR_ACCENT     # "#1C3F6E"
GOLD      = COLOR_HIGHLIGHT  # "#E8D44D"
RED       = COLOR_DECLINE    # "#E74C3C"
GREEN     = "#3FB950"
ORANGE    = "#E07B54"

# ===== Pizza metric definition ==================================================

# Each tuple: (display_label, column_name, slice_colour, higher_is_better)
PIZZA_PARAMS = [
    # Attacking (sky blue)
    ("Goals/90",         "goals_per90",              SKY,    True),
    ("xG/90",            "xg_per90",                 SKY,    True),
    ("xG +/-",           "xg_overperformance",       SKY,    True),
    ("Assists/90",       "assists_per90",            SKY,    True),
    ("Shots/90",         "shots_per90",              SKY,    True),
    ("Shot Acc %",       "shots_on_target_pct",      SKY,    True),
    ("Goals/Game",       "goals_per_game",           SKY,    True),
    ("Assists/Game",     "assists_per_game",         SKY,    True),
    ("Shots/Game",       "shots_per_game",           SKY,    True),
    ("ShotsOnTarget/Game","shots-on-target_per_game",SKY,    True),

    # Creation (gold)
    ("SCA/90",           "sca_per90",                GOLD,   True),
    ("GCA/90",           "gca_per90",                GOLD,   True),
    ("Key Passes/90",    "key_passes_per90",         GOLD,   True),

    # Pressing (green)
    ("Pressures/90",     "pressures_per90",          GREEN,  True),
    ("Press Succ %",     "pressure_success_pct",     GREEN,  True),
    ("Tackles/90",       "tackles_per90",            GREEN,  True),
    ("Interceptions/90", "interceptions_per90",      GREEN,  True),
    ("Tackles Won",      "tackles_won",              GREEN,  True),
    ("Interceptions",    "interceptions",            GREEN,  True),

    # Physical (orange)
    ("Prog Carries/90",  "progressive_carries_per90", ORANGE, True),
    ("Aerials Won %",    "aerials_won_pct",           ORANGE, True),
    ("Crosses",          "crosses",                   ORANGE, True),
    ("Fouls Commited",   "fouls_committed",           RED,    False),
    ("Fouls Drawn",      "fouls_drawn",               RED,    True),
]

SEASON_LABELS  = {
    1718:   "17/18",
    1819:   "18/19",
    1920:   "19/20",
    2021:   "20/21",
    2122:   "21/22",
    2223:   "22/23",
    2324:   "23/24",
}

# ===== Helpers ==================================================

def load_data() -> pd.DataFrame:
    if not os.path.exists(CLEAN_CSV):
        print(f"ERROR: Clean CSV not found at {CLEAN_CSV}")
        print("Run 02_feature_engineering.py first.")
        sys.exit(1)

    df = pd.read_csv(CLEAN_CSV)
    return df.sort_values("season").reset_index(drop=True)


def available_params(df: pd.DataFrame) -> list:
    """Filter PIZZA_PARAMS to only those columns present in df."""
    return [p for p in PIZZA_PARAMS if p[1] in df.columns]


def row_percentiles(df: pd.DataFrame, params: list) -> pd.DataFrame:
    """
    For each metric column, compute each season's percentile rank (0–100) across all seasons in df.
    Returns a DataFrame indexed by season with percentile values.
    """
    cols = [p[1] for p in params]
    pct_df = df[["season"] + [c for c in cols if c in df.columns]].copy()

    for col in cols:
        if col not in pct_df.columns:
            continue

        series = pd.to_numeric(pct_df[col], errors="coerce")

        # Rank within 0–100, handle NaN
        pct_df[col] = series.rank(pct=True, na_option="keep") * 100

    print(pct_df.set_index("season"))
    return pct_df.set_index("season")


def add_footer(fig, text="Data: FBref via soccerdata  |  Chart: Ciro Immobile Analysis"):
    fig.text(0.5, 0.01, text, ha="center", va="bottom",
             color=MUTED, fontsize=7, style="italic")


# ==================== Fallback pizza (no mplsoccer) ===================================================================

def _fallback_pizza(ax, fig, values, labels, colours, title, subtitle=""):
    """Simple polar bar chart that mimics a pizza chart when mplsoccer is absent."""
    n = len(values)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
    width  = 2 * np.pi / n * 0.85

    ax.set_facecolor(BG)
    fig.patch.set_facecolor(BG)

    for angle, val, label, col in zip(angles, values, labels, colours):
        ax.bar(angle, val, width=width, bottom=10, color=col,
               alpha=0.85, edgecolor=BG, linewidth=0.5)
        ax.text(angle, 115, label, ha="center", va="center",
                color=FG, fontsize=6.5, rotation=np.degrees(angle),
                rotation_mode="anchor")

    ax.set_ylim(0, 125)
    ax.set_xticks([])
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(["20", "40", "60", "80", "100"], fontsize=6, color=MUTED)
    ax.spines["polar"].set_visible(False)
    ax.yaxis.grid(True, color=GRID, linewidth=0.4)

    ax.set_title(title, color=FG, fontsize=11, pad=20, fontweight="bold")

    if subtitle:
        ax.text(0.5, -0.06, subtitle, transform=ax.transAxes,
                ha="center", color=MUTED, fontsize=8)


# ==================== Chart 1: Pizza — Best Season (2019-20) ==========================================================

def chart_pizza_best_season(df: pd.DataFrame):
    BEST_SEASON = 1920

    params = available_params(df)

    if not params:
        print("  SKIP — no pizza metric columns found")
        return

    pct_df  = row_percentiles(df, params)

    labels  = [p[0] for p in params]
    colours = [p[2] for p in params]
    cols    = [p[1] for p in params]

    if BEST_SEASON not in pct_df.index:
        target = pct_df.index[-1]
        print(f"  NOTE: {BEST_SEASON} not found — using {target}")
    else:
        target = BEST_SEASON

    print(f"The target is: {target}")

    values = [
        round(pct_df.loc[target, c]) if c in pct_df.columns and not pd.isna(pct_df.loc[target, c]) else 50.0
        for c in cols
    ]

    season_label = SEASON_LABELS.get(target, target)

    title    = f"{PLAYER_NAME}"

    subtitle = f"Season {season_label}  ·  Serie A  |  Percentile rank vs own career (all seasons)"

    if MPLSOCCER_OK:
        slice_colors     = colours
        text_colors      = [BG] * len(params)

        baker = PyPizza(
            params=labels,
            background_color=BG,
            straight_line_color=GRID,
            straight_line_lw=1,
            last_circle_lw=1,
            last_circle_color=GRID,
            other_circle_ls="-.",
            other_circle_lw=0.5,
            other_circle_color=GRID,
        )

        fig, ax = baker.make_pizza(
            values,
            figsize=(10, 10),
            color_blank_space="same",
            slice_colors=slice_colors,
            value_colors=text_colors,
            value_bck_colors=slice_colors,
            blank_alpha=0.4,
            kwargs_slices=dict(edgecolor=BG, zorder=2, linewidth=1),
            kwargs_params=dict(color=FG, fontsize=8.5, fontweight="bold",
                               va="center"),
            kwargs_values=dict(color=BG, fontsize=8, fontweight="bold",
                               zorder=3,
                               bbox=dict(edgecolor=BG, facecolor=BG,
                                         boxstyle="round,pad=0.2", lw=1)),
        )

        fig.text(0.515, 0.975, title, size=16, ha="center",
                 color=FG, fontweight="bold")
        fig.text(0.515, 0.955, subtitle, size=8, ha="center", color=MUTED)

        # Category legend
        categories = [
            ("Attacking",  SKY),
            ("Creation",   GOLD),
            ("Pressing",   GREEN),
            ("Physical",   ORANGE),
        ]

        for i, (cat, col) in enumerate(categories):
            fig.text(0.15 + i * 0.185, 0.02, f"● {cat}", color=col,
                     fontsize=8, ha="center")

        add_footer(fig, "")
    else:
        fig, ax = plt.subplots(figsize=(10, 10), subplot_kw={"projection": "polar"})
        _fallback_pizza(ax, fig, values, labels, colours, title, subtitle)

    # ===== Save =================================================
    out = os.path.join(OUT_SOCCER_DIR, "01_pizza_best_season.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor=BG)

    plt.close(fig)
    print(f"  Saved → {out}")


# ==================== Chart 2: Pizza — Side-by-side Comparison (Best vs Final) ========================================
def chart_pizza_seasons_comparison(df: pd.DataFrame):
    params = available_params(df)
    if not params:
        print("  SKIP — no pizza metric columns found")
        return

    pct_df = row_percentiles(df, params)
    labels = [p[0] for p in params]
    cols   = [p[1] for p in params]

    # Identify best season (most goals per game if available, else last)
    if "goals_per_game" in df.columns:
        best_idx    = df["goals_per_game"].idxmax()
        best_season = df.loc[best_idx, "season"]
    else:
        best_season = df["season"].iloc[-2]

    final_season = df["season"].iloc[-1]

    seasons   = [best_season, final_season]
    s_labels  = [SEASON_LABELS.get(s, s) for s in seasons]
    colours_A = [p[2] for p in params]
    colours_B = [NAVY if c == SKY else c for c in colours_A]   # navy for final season

    def get_vals(season):
        if season not in pct_df.index:
            return [50.0] * len(cols)
        return [
            round(pct_df.loc[season, c], 2)
            if c in pct_df.columns and not pd.isna(pct_df.loc[season, c]) else 50.0
            for c in cols
        ]

    vals_A = get_vals(best_season)
    vals_B = get_vals(final_season)

    if MPLSOCCER_OK:
        baker = PyPizza(
            params=labels,
            background_color=BG,
            straight_line_color=GRID,
            straight_line_lw=1,
            last_circle_lw=1,
            last_circle_color=GRID,
            other_circle_ls="-.",
            other_circle_lw=0.5,
            other_circle_color=GRID,
        )

        fig, axes = baker.make_pizza(
            vals_A,
            compare_values=vals_B,
            figsize=(14, 7),
            slice_colors=colours_A,
            value_colors=[BG] * len(params),
            value_bck_colors=colours_A,
            blank_alpha=0.4,
            kwargs_slices=dict(edgecolor=BG, zorder=2, linewidth=1),
            kwargs_compare=dict(facecolor=NAVY, edgecolor=BG,
                                zorder=2, linewidth=1, alpha=0.7),
            kwargs_params=dict(color=FG, fontsize=7.5, fontweight="bold",
                               va="center"),
            kwargs_values=dict(color=BG, fontsize=7, fontweight="bold",
                               zorder=3,
                               bbox=dict(edgecolor=BG, facecolor=BG,
                                         boxstyle="round,pad=0.2", lw=1)),
            kwargs_compare_values=dict(color=FG, fontsize=7, fontweight="bold",
                                       zorder=3,
                                       bbox=dict(edgecolor=NAVY, facecolor=NAVY,
                                                 boxstyle="round,pad=0.2", lw=1)),
        )

        fig.text(0.515, 0.99, f"{PLAYER_NAME} — Career Comparison",
                 size=15, ha="center", color=FG, fontweight="bold")
        fig.text(0.515, 0.96,
                 "Percentile rank vs own career  ·  Serie A",
                 size=8, ha="center", color=MUTED)

        # Season labels as coloured patches
        fig.text(0.25, 0.92, f"● {s_labels[0]}  (peak season)",
                 color=SKY, fontsize=10, ha="center", fontweight="bold")
        fig.text(0.25, 0.90, f"● {s_labels[0]}  (peak season)",
                 color=RED, fontsize=10, ha="center", fontweight="bold")
        fig.text(0.25, 0.88, f"● {s_labels[0]}  (peak season)",
                 color=GREEN, fontsize=10, ha="center", fontweight="bold")
        fig.text(0.25, 0.86, f"● {s_labels[1]}  (final season)",
                 color=ORANGE, fontsize=10, ha="center", fontweight="bold")
        fig.text(0.75, 0.92, f"● {s_labels[1]}  (final season)",
                 color=NAVY, fontsize=10, ha="center", fontweight="bold")
        fig.text(0.75, 0.90, f"● {s_labels[1]}  (final season)",
                 color=NAVY, fontsize=10, ha="center", fontweight="bold")
        fig.text(0.75, 0.88, f"● {s_labels[1]}  (final season)",
                 color=NAVY, fontsize=10, ha="center", fontweight="bold")
        fig.text(0.75, 0.86, f"● {s_labels[1]}  (final season)",
                 color=NAVY, fontsize=10, ha="center", fontweight="bold")

        add_footer(fig)

    else:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 7),
                                       subplot_kw={"projection": "polar"})
        _fallback_pizza(ax1, fig, vals_A, labels, colours_A,
                        f"{s_labels[0]} (peak)")
        _fallback_pizza(ax2, fig, vals_B, labels, [NAVY]*len(labels),
                        f"{s_labels[1]} (final)")
        fig.suptitle(f"{PLAYER_NAME} — Career Comparison",
                     color=FG, fontsize=14, fontweight="bold", y=1.01)

    # ===== Save =============================
    out = os.path.join(OUT_SOCCER_DIR, "02_pizza_seasons_comparison.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor=BG)

    plt.close(fig)
    print(f"  Saved → {out}")

# ===== Entry point ====================================================================================================
def main():
    print("=" * 60)
    print(f" mplsoccer Visualizations — {PLAYER_NAME}")
    if not MPLSOCCER_OK:
        print(" NOTE: mplsoccer not found — using fallback renderers")
    print("=" * 60)

    df = load_data()
    print(f"Loaded: {df.shape}  |  Seasons: {df['season'].tolist()}\n")

    print("[1/3] Pizza chart — best season …")
    chart_pizza_best_season(df)

    print("[2/3] Pizza comparison — best vs final season …")
    chart_pizza_seasons_comparison(df)

    print("\n" + "=" * 60)
    print(f" All charts saved to: {OUT_SOCCER_DIR}")
    #print(" NEXT STEP: run python src/05_viz_plotly.py")
    print("=" * 60)

    df = pd.read_csv(CLEAN_CSV)
    print('SEASONS:', df['season'].tolist())
    print()
    print('ALL COLUMNS:')
    for c in sorted(df.columns): print(' ', c)


if __name__ == "__main__":
    main()