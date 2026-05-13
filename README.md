# Football Player Performance Dashboard
### Multi-Season Performance Analysis | Ciro Immobile | SS Lazio | Serie A

**Author:** Flaviu Pop  
**Tools:** Python · Pandas · FBref API (soccerdata) · Matplotlib · mplsoccer  
**Data Source:** FBref via `soccerdata` library  
**Status:** In Progress

---

## Project Overview

This project tracks and visualizes some of the performance metrics of 
**Ciro Immobile** (SS Lazio) across **7 consecutive Serie A seasons (2017–18 to 2023–24)**.

The goal is to demonstrate a full data analytics pipeline — from raw API data collection
through feature engineering to professional-quality visualizations — relevant to a
football club's performance analysis department.

### Key Questions Answered
- How did Immobile's attacking output evolve season by season?
- How does his best season compare to his final Lazio season?

---

## Project Structure

```
football_player_profile/
│
├── README.md                        # This file
├── requirements.txt                 # Python dependencies
├── .gitignore                       # Files excluded from version control
│
├── src/                             # Core Python scripts (run in order)
│   ├── 01_data_collection.py        # Fetch data from FBref API → save raw CSV
│   ├── 02_feature_engineering.py   # Clean, normalize to per-90, derive metrics
│   ├── 03_viz_matplotlib.py         # Static bar/line/heatmap charts
│   └── 04_viz_mplsoccer.py          # Football radar / pizza charts
│   
│
├── notebooks/                       # Jupyter notebooks (exploratory analysis)
│   └── 01_data_exploration.ipynb    # Initial data inspection
│   
│
├── data/
│   ├── raw/                         # Raw data from API (auto-generated)
│   │   └── immobile_seasons_raw.csv
│   └── processed/                   # Cleaned data (auto-generated)
│       └── immobile_seasons_clean.csv
│
├── outputs/                         # All generated visualizations
│   ├── matplotlib/                  # Static PNG charts
│   └── mplsoccer/                   # Radar / pizza chart PNGs
│   
│
└── tests/                           # Basic data validation tests
    └── test_data_quality.py
```

---

## Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/Flaviu-Pop/football-player-profile.git
cd football-player-profile
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

---

## Usage — Run in Order

```bash
# Step 1: Collect data from FBref API
python src/01_data_collection.py

# Step 2: Clean and engineer features
python src/02_feature_engineering.py

# Step 3: Generate static charts (Matplotlib/Seaborn)
python src/03_viz_matplotlib.py

# Step 4: Generate radar/pizza charts (mplsoccer)
python src/04_viz_mplsoccer.py

```

All outputs are saved automatically to the `outputs/` folder.

---

## Metrics Analyzed

| Category      | Metrics                                                                               |
|---------------|---------------------------------------------------------------------------------------|
| **Standard**  | Matches played, Matches starts, Minutes played, Yellow/Red Cards, Off Sides           |
| **Attacking** | Goals(/90,/game), Assists(/90,/game), Shots(/game), Shots on Target(/game), Penalties |
| **Defending** | Tackles, Interceptions, Crosses, Fouls Committe/Drawn                                 |

---

## Seasons Covered

| Season | Club | League | Notes |
|---|---|---|---|
| 2017–18 | SS Lazio | Serie A | |
| 2018–19 | SS Lazio | Serie A | Capocannoniere (29 goals) |
| 2019–20 | SS Lazio | Serie A | Capocannoniere (36 goals — joint world record) |
| 2020–21 | SS Lazio | Serie A | COVID-affected season |
| 2021–22 | SS Lazio | Serie A | |
| 2022–23 | SS Lazio | Serie A | Injury-affected |
| 2023–24 | SS Lazio | Serie A | Final Lazio season |

---

## Sample Outputs

*Charts will be added here as the project progresses.*
![Standard Stats](assets/01_standard_stats.png)
![Attacking Stats](assets/02_attacking_stats.png)
![Time Stats](assets/03_minutes_stats.png)
![Heatmap](assets/04_full_heatmap.png)
![Best Seazon Pie Chart](assets/01_pizza_best_season.png)


---

## Technical Notes

- Some of the rate stats are normalized to **per 90 minutes** to account for varying playing time
- FBref data is fetched via the `soccerdata` library which wraps FBref's public stats tables

---

## About the Author

Flaviu Pop is a Data Scientist/Machine Learning Engineer and Football Analyst with a PhD in Mathematics and over
15 years of academic experience, currently completing some courses included in Professional Diploma in
Football Tactical Analysis program at the Barça Innovation Hub.

- GitHub: [github.com/Flaviu-Pop](https://github.com/Flaviu-Pop)
- LinkedIn: [linkedin.com/in/flaviu-pop-61b00369](https://linkedin.com/in/flaviu-pop-61b00369)

---

## License

This project is for educational and portfolio purposes.  
Data sourced from [FBref.com](https://fbref.com) (Sports Reference LLC).
