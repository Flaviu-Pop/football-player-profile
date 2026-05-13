# src/config.py
# Central configuration — edit this file to analyze a different player or seasons


# ── -------------------------------- Player & Competition ───────────────────────────────────────────────────────
PLAYER_NAME = "Ciro Immobile"
LEAGUE      = "ITA-Serie A"
SEASONS     = [
    "2017-18",
    "2018-19",
    "2019-20",
    "2020-21",
    "2021-22",
    "2022-23",
    "2023-24",
]

# Season labels for chart axes (short display format)
SEASON_LABELS = {
    "2017-18": "17/18",
    "2018-19": "18/19",
    "2019-20": "19/20",
    "2020-21": "20/21",
    "2021-22": "21/22",
    "2022-23": "22/23",
    "2023-24": "23/24",
}

# Notable seasons to annotate on charts
NOTABLE_SEASONS = {
    "2018-19": "29 goals\n(Capocannoniere)",
    "2019-20": "36 goals\n(World Record)",
    "2022-23": "Injury\naffected",
}

NOTABLE_SEASONS = {
    "1819": "29 goals\n(Capocannoniere)",
    "1920": "36 goals\n(World Record)",
    "2223": "Injury\naffected",
}


# ── -------------------------------------- FBref Stat Categories ──────────────────────────────────────────────────────
STAT_TYPES = [
    "standard",     # Goals, assists, xG, xAG, minutes, cards
    "shooting",     # Shots, shots on target, xG per shot
    "passing",      # Passes, progressive passes, key passes
    "possession",   # Carries, progressive carries, take-ons
    "defense",      # Tackles, interceptions, blocks, pressures
    "misc",         # Fouls, aerials won
]


# ── -------------------------------------- Metrics for Analysis ───────────────────────────────────────────────────────
# These are the final per-90 columns used in all visualizations
# Column names will be confirmed after data collection in 02_feature_engineering.py

ATTACKING_METRICS = [
    "goals_per90",
    "xg_per90",
    "xg_overperformance",   # goals_per90 - xg_per90
    "assists_per90",
    "xag_per90",
    "shots_per90",
    "shots_on_target_pct",
]

PRESSING_METRICS = [
    "pressures_per90",
    "pressure_success_pct",
    "tackles_per90",
    "interceptions_per90",
    "blocks_per90",
]

CREATION_METRICS = [
    "sca_per90",            # Shot-creating actions
    "gca_per90",            # Goal-creating actions
    "key_passes_per90",
    "pass_completion_pct",
]

PHYSICAL_METRICS = [
    "progressive_carries_per90",
    "progressive_passes_received_per90",
    "aerials_won_pct",
]

ALL_METRICS = (
    ATTACKING_METRICS
    + PRESSING_METRICS
    + CREATION_METRICS
    + PHYSICAL_METRICS
)


# ── -------------------------------------- File Paths ─────────────────────────────────────────────────────────────────
import os

BASE_DIR        = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_RAW_DIR    = os.path.join(BASE_DIR, "data", "raw")
DATA_PROC_DIR   = os.path.join(BASE_DIR, "data", "processed")
OUT_MPL_DIR     = os.path.join(BASE_DIR, "outputs", "matplotlib")
OUT_SOCCER_DIR  = os.path.join(BASE_DIR, "outputs", "mplsoccer")
OUT_PLOTLY_DIR  = os.path.join(BASE_DIR, "outputs", "plotly")

RAW_CSV         = os.path.join(DATA_RAW_DIR,  "immobile_seasons_raw.csv")
CLEAN_CSV       = os.path.join(DATA_PROC_DIR, "immobile_seasons_clean.csv")


# ── -------------------------------------- Visual Style ───────────────────────────────────────────────────────────────
# Lazio brand colors used throughout all charts
COLOR_PRIMARY   = "#87CEEB"   # Lazio sky blue
COLOR_SECONDARY = "#FFFFFF"   # White
COLOR_ACCENT    = "#1C3F6E"   # Dark navy (for contrast)
COLOR_HIGHLIGHT = "#E8D44D"   # Gold (for peak season annotation)
COLOR_DECLINE   = "#E74C3C"   # Red (for decline annotation)
BACKGROUND      = "#0D1117"   # Dark background (GitHub dark style)

# Season color map — each season gets a distinct color in multi-series charts
SEASON_COLORS = {
    "2017-18": "#4C72B0",
    "2018-19": "#55A868",
    "2019-20": "#C44E52",
    "2020-21": "#8172B2",
    "2021-22": "#CCB974",
    "2022-23": "#64B5CD",
    "2023-24": "#E07B54",
}

# Chart dimensions
FIG_SIZE_WIDE   = (14, 6)
FIG_SIZE_SQUARE = (10, 10)
FIG_SIZE_TALL   = (10, 14)
DPI             = 150
