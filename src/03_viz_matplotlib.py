# src/03_viz_matplotlib.py

# Step 3: Static charts — Matplotlib & Seaborn

# Input : data/processed/immobile_seasons_clean.csv
# Output: outputs/matplotlib/*.png

# Charts produced:
#   01_standard_stats.png         — Games vs Goals vs Assists vs Yellow Cards vs Red Cards - per game - across seasons
#   02_attacking_stats.png        — Goals, Assist and Shots respectively - per game
#   03_minutes_stats.png          — Minutes played per season and match starts per season
#   "04_full_heatmap.png"         — All metrics heatmap across seasons

# Usage:   python src/03_viz_matplotlib.py


import os
import sys
import warnings
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mtick
import seaborn as sns
import numpy as np

warnings.filterwarnings("ignore")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import (
    CLEAN_CSV, OUT_MPL_DIR, PLAYER_NAME,
    COLOR_PRIMARY, COLOR_ACCENT, COLOR_HIGHLIGHT, COLOR_DECLINE,
    NOTABLE_SEASONS, SEASON_COLORS, SEASON_LABELS,
    FIG_SIZE_WIDE, FIG_SIZE_TALL, DPI,
)

os.makedirs(OUT_MPL_DIR, exist_ok=True)


season_label_map  = {
    1718:   "17/18",
    1819:   "18/19",
    1920:   "19/20",
    2021:   "20/21",
    2122:   "21/22",
    2223:   "22/23",
    2324:   "23/24",
}


# ===== Global style ==================================================================================================

BG        = "#0D1117"
FG        = "#E6EDF3"
GRID      = "#21262D"
MUTED     = "#8B949E"
SKY       = COLOR_PRIMARY    # "#87CEEB"
NAVY      = COLOR_ACCENT     # "#1C3F6E"
GOLD      = COLOR_HIGHLIGHT  # "#E8D44D"
RED       = COLOR_DECLINE    # "#E74C3C"
GREEN     = "#3FB950"
YELLOW    = '#FFFF00'


def apply_dark_style(ax, fig):
    """Apply consistent dark-mode styling to an axes object."""
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.tick_params(colors=FG, labelsize=9)
    ax.xaxis.label.set_color(FG)
    ax.yaxis.label.set_color(FG)
    ax.title.set_color(FG)
    for spine in ax.spines.values():
        spine.set_edgecolor(GRID)
    ax.yaxis.grid(True, color=GRID, linewidth=0.6, linestyle="--", zorder=0)
    ax.set_axisbelow(True)
    ax.xaxis.grid(False)


def add_footer(fig, text="Data: FBref via soccerdata  |  Chart: Ciro Immobile Analysis"):
    fig.text(
        0.5, 0.01, text,
        ha="center", va="bottom",
        color=MUTED, fontsize=7, style="italic",
    )


def season_x(df):
    """Return short season labels aligned to df row order."""
    return [SEASON_LABELS.get(s, s) for s in df["season"]]


# ===== Chart 1: Standard =============================================================================================
def chart_standard_stats(df: pd.DataFrame):
    needed = ["games", "goals", "assists", "penalties", "penalties_attended", "yellow_cards", "red_cards"]
    missing = [c for c in needed if c not in df.columns]
    if missing:
        print(f"  SKIP — missing columns: {missing}")
        return

    labels = season_x(df)
    x = np.arange(len(labels))
    width  = 0.15

    fig, ax = plt.subplots(figsize=FIG_SIZE_WIDE)
    apply_dark_style(ax, fig)

    # Bars
    bars_mp  = ax.bar(x - 5*width / 2, df["games"], width, label="Games", color=GREEN,   alpha=0.9, zorder=3)
    bars_g  = ax.bar(x - 3*width / 2, df["goals"], width, label="Goals", color=SKY,   alpha=0.9, zorder=3)
    bars_a = ax.bar(x - width / 2, df["assists"],    width, label="Assists",    color=NAVY,  alpha=0.9, zorder=3)
    bars_yc  = ax.bar(x + width / 2, df["yellow_cards"], width, label="Yellow Cards", color= YELLOW,   alpha=0.9, zorder=3)
    bars_rc  = ax.bar(x + 3*width / 2, df["red_cards"], width, label="Red Cards", color=RED,   alpha=0.9, zorder=3)

    # Notable season annotations
    for i, season in enumerate(df["season"]):
        if season in NOTABLE_SEASONS:
            ax.text(
                x[i], df["goals"].iloc[i] + 0.12,
                NOTABLE_SEASONS[season],
                ha="center", va="bottom",
                color=GOLD, fontsize=7, fontweight="bold",
                linespacing=1.3,
                      )

    # Value labels on bars
    for bar in [*bars_mp, *bars_g, *bars_a, *bars_yc, *bars_rc]:
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2, h + 0.01,
            f"{h:.2f}", ha="center", va="bottom",
            color=FG, fontsize=7.5,
            )

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Number of ", color=FG)
    ax.set_title(f"{PLAYER_NAME} — Standard \nGames vs Goals vs Assists vs Yellow Cards vs Red Cards",
                 color=FG, fontsize=13, pad=12)

    # Legend
    legend_handles = [
        mpatches.Patch(color=GREEN, label="Games"),
        mpatches.Patch(color=SKY,  label="Goals"),
        mpatches.Patch(color=NAVY, label="Assists"),
        mpatches.Patch(color=YELLOW, label="Yellow Cards"),
        mpatches.Patch(color=RED, label="Red Cards"),
    ]

    ax.legend(handles=legend_handles, facecolor=BG, edgecolor=GRID,
              labelcolor=FG, fontsize=8, loc="upper right")

    add_footer(fig)
    plt.tight_layout(rect=[0, 0.03, 1, 1])

    # ===== Save =============================================
    out = os.path.join(OUT_MPL_DIR, "01_standard_stats.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor=BG)

    plt.close(fig)
    print(f"  Saved → {out}")


# ===== Chart 2: Attacking trends ======================================================================================
def chart_attacking_stats(df: pd.DataFrame):
    metrics = {
        "goals_per_game":          ("Goals / Game",    SKY,   "o",  2.0),
        "assists_per_game":        ("Assists / Game",   GOLD,  "^",  1.5),
        "shots_per_game":          ("Shots / Game",     MUTED, "D",  1.0),
    }

    available = {k: v for k, v in metrics.items() if k in df.columns}

    if not available:
        print("  SKIP — no attacking metric columns found")
        return

    labels = season_x(df)
    x = np.arange(len(labels))

    fig, axes = plt.subplots(2, 1, figsize=(14, 8), gridspec_kw={"hspace": 0.05})
    fig.patch.set_facecolor(BG)

    # Primary axis: goals, assists
    ax1 = axes[0]
    apply_dark_style(ax1, fig)
    ax1.set_xticks(x)
    ax1.set_xticklabels([])
    ax1.set_ylabel("Goals / Assists per Game", color=FG)
    ax1.set_title(f"{PLAYER_NAME} — Attacking Metrics Across Seasons", color=FG, fontsize=13, pad=10)

    primary_keys = ["goals_per_game", "assists_per_game"]
    for key in primary_keys:
        if key not in available:
            continue
        label, colour, marker, lw = available[key]
        ax1.plot(x, df[key], color=colour, marker=marker, linewidth=lw,
                 markersize=7, label=label, zorder=3)
        for xi, yi in zip(x, df[key]):
            ax1.text(xi, yi + 0.02, f"{yi:.2f}", ha="center", va="bottom",
                     color=colour, fontsize=7)

    ax1.legend(facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=8)


    # Secondary axis: shots per game
    ax2 = axes[1]
    apply_dark_style(ax2, fig)
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels)
    ax2.set_ylabel("Shots per Game", color=FG)

    if "shots_per_game" in df.columns:
        ax2.fill_between(x, df["shots_per_game"], alpha=0.25, color=GREEN)
        ax2.plot(x, df["shots_per_game"], color=GREEN, marker="D",
                 linewidth=1.2, markersize=6, label="Shots / Game", zorder=3)
        ax2.legend(facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=8)

    # Notable annotations on bottom axis
    for i, season in enumerate(df["season"]):
        if season in NOTABLE_SEASONS:
            ax2.axvline(x[i], color=GOLD, linestyle=":", linewidth=1, alpha=0.6)
            ax2.text(x[i], ax2.get_ylim()[1] * 0.9,
                     NOTABLE_SEASONS[season].split("\n")[0],
                     ha="center", color=GOLD, fontsize=7)

    add_footer(fig)

    # ===== Save ==================================================
    out = os.path.join(OUT_MPL_DIR, "02_attacking_stats.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  Saved → {out}")


# ===== Chart 4: Minutes & availability ================================================================================
def chart_minutes_stats(df: pd.DataFrame):
    if "minutes" not in df.columns:
        print("  SKIP — 'minutes' column not found")
        return

    labels = season_x(df)
    x = np.arange(len(labels))

    fig, axes = plt.subplots(2, 1, figsize=(14, 8), gridspec_kw={"hspace": 0.05})

    ax = axes[0]
    apply_dark_style(ax, fig)

    # Color bars by relative minutes (darker = fewer minutes)
    max_min = df["minutes"].max()

    bar_colours = [
        plt.cm.Blues(0.4 + 0.55 * (m / max_min)) if not np.isnan(m) else MUTED
        for m in df["minutes"]
    ]

    bars = ax.bar(x, df["minutes"], color=bar_colours, edgecolor=GRID,
                  linewidth=0.5, zorder=3)

    # 38-game full season reference line (38 × 90 = 3420 min)
    ax.axhline(3420, color=GREEN, linewidth=1.2, linestyle="--", alpha=0.7,
               label="Full season (38 × 90 = 3420 min)")

    # Value labels
    for bar, val in zip(bars, df["minutes"]):
        if not np.isnan(val):
            ax.text(
                bar.get_x() + bar.get_width() / 2, val + 30,
                f"{int(val):,}", ha="center", va="bottom",
                color=FG, fontsize=8.5,
                )

    # Annotate injury season
    for i, season in enumerate(df["season"]):
        if season in NOTABLE_SEASONS and "Injury\naffected" in NOTABLE_SEASONS[season]:
            ax.text(x[i], df["minutes"].iloc[i] / 2,
                    "⚠ Injury", ha="center", color=RED,
                    fontsize=8, fontweight="bold")

    # Games started overlay if available
    ax2 = axes[1]
    if "games_starts" in df.columns:
        ax2.set_facecolor(BG)
        ax2.tick_params(colors=FG, labelsize=9)
        for spine in ax2.spines.values():
            spine.set_edgecolor(GRID)
        ax2.plot(x, df["games_starts"], color=GOLD, marker="D",
                 linewidth=1.5, markersize=7, label="Games Started", zorder=5)
        ax2.set_ylabel("Games Started", color=GOLD)
        ax2.legend(facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=8, loc="lower right")

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Minutes Played", color=FG)
    ax.set_title(f"{PLAYER_NAME} — Minutes Played per Season", color=FG, fontsize=13, pad=12)
    ax.legend(facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=8, loc="upper left")

    add_footer(fig)
    plt.tight_layout(rect=[0, 0.03, 1, 1])

    # ===== Save ============================================
    out = os.path.join(OUT_MPL_DIR, "03_minutes_stats.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor=BG)

    plt.close(fig)
    print(f"  Saved → {out}")


# ===== Chart 4: Full metric heatmap ==================================================================================
def chart_full_heatmap(df: pd.DataFrame):
    # Select per-90 and percentage columns that exist
    candidate_cols = [
        "shots_on_target_pct","goals_per_game", "assists_per_game", "goals+assists_per_game", "goals-penalties_per_game",
        "goals+assists-penalties_per_game", "shots_per_game", "shots-on-target_per_game",
    ]

    cols = [c for c in candidate_cols if c in df.columns]
    if not cols:
        print("  SKIP — no metric columns found for heatmap")
        return


    # Nice display labels
    label_map = {
        "shots_on_target_pct":              "Shots on Target %",
        "goals_per_game":                   "Goals/Game",
        "assists_per_game":                 "Assists/Game",
        "goals+assists_per_game":           "Goals+Assists/Game",
        "goals-penalties_per_game":         "Goals-Penalties/Game",
        "goals+assists-penalties_per_game": "G+A-PK/g",
        "shots_per_game":                   "Shots/Game",
        "shots-on-target_per_game":         "ShotsOnTarget/Game",
    }

    heat_df = df.set_index("season")[cols].copy()
    heat_df.index = [season_label_map.get(s, s) for s in heat_df.index]
    heat_df.columns = [label_map.get(c, c) for c in heat_df.columns]

    # Z-score normalise each column so different scales are comparable
    normed = heat_df.apply(lambda col: (col - col.mean()) / col.std() if col.std() > 0 else col)

    fig_h = max(6, len(heat_df) * 0.8)
    fig_w = max(12, len(cols) * 0.75)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    cmap = sns.diverging_palette(220, 20, as_cmap=True)   # blue-white-red

    sns.heatmap(
        normed,
        ax=ax,
        cmap=cmap,
        center=0,
        annot=heat_df.round(2),     # show actual values, not z-scores
        fmt=".2f",
        linewidths=0.4,
        linecolor=BG,
        annot_kws={"size": 7.5, "color": FG},
        cbar_kws={"label": "Z-score (within metric)"},
    )

    # Style the colorbar
    cbar = ax.collections[0].colorbar
    cbar.ax.yaxis.label.set_color(FG)
    cbar.ax.tick_params(colors=FG)

    ax.tick_params(colors=FG, labelsize=9)
    ax.set_xlabel("Metric", color=FG, labelpad=8)
    ax.set_ylabel("Season", color=FG, labelpad=8)
    ax.set_title(
        f"{PLAYER_NAME} — All Metrics Heatmap (colour = z-score, value = actual)",
        color=FG, fontsize=13, pad=14,
    )
    plt.xticks(rotation=35, ha="right")

    add_footer(fig)
    plt.tight_layout(rect=[0, 0.03, 1, 1])

    # ===== Save ================================================
    out = os.path.join(OUT_MPL_DIR, "04_full_heatmap.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor=BG)

    plt.close(fig)
    print(f"  Saved → {out}")


# ===== Entry point ====================================================================================================
def load_data() -> pd.DataFrame:
    if not os.path.exists(CLEAN_CSV):
        print(f"ERROR: Clean CSV not found at {CLEAN_CSV}")
        print("Run 02_feature_engineering.py first.")
        sys.exit(1)

    df = pd.read_csv(CLEAN_CSV)
    df = df.sort_values("season").reset_index(drop=True)

    return df


def main():
    print("=" * 60)
    print(f" Matplotlib Visualizations — {PLAYER_NAME}")
    print("=" * 60)

    df = load_data()
    print(f"Loaded: {df.shape}  |  Seasons: {df['season'].tolist()}\n")

    print("[1/4] Standard Stats ...")
    chart_standard_stats(df)

    print("[2/4] Attacking Stats ...")
    chart_attacking_stats(df)

    print("[3/4] Minutes Stats ...")
    chart_minutes_stats(df)

    print("[4/4] Full heatmap ...")
    chart_full_heatmap(df)

    print("\n" + "=" * 60)
    print(f" All charts saved to: {OUT_MPL_DIR}")
    print(" NEXT STEP: run python src/04_viz_mplsoccer.py")
    print("=" * 60)


if __name__ == "__main__":
    main()