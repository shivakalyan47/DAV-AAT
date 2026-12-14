"""
Script to create a standalone, easy-to-read exploratory analysis Jupyter Notebook
for Bengaluru AQI. Reads the raw CSV via file path and performs all preprocessing
directly inside the notebook without external module dependencies.
"""
import os
import sys
import nbformat as nbf

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import NOTEBOOKS_DIR


def create_notebook():
    nb = nbf.v4.new_notebook()
    cells = []

    # 1. Title & Problem Statement
    cells.append(nbf.v4.new_markdown_cell("""# Bengaluru Air Quality Index (AQI) - Exploratory Data Analysis

**Course:** Data Analytics and Visualization (DAV) Lab Assessment (AAT 2)  
**Domain:** Environmental Data Science & Atmospheric Monitoring  
**Data Source:** Continuous Ambient Air Quality Monitoring Stations (CAAQMS) - CPCB & KSPCB  
**Temporal Coverage:** 2022 - 2024  

---

## 1. Objective
This standalone notebook loads the raw Bengaluru air quality dataset from a CSV file path, performs all data cleaning and CPCB AQI preprocessing steps inline, and explores temporal, spatial, and meteorological pollution patterns across 15 monitoring stations:
1. Audit and clean raw sensor data (missing values, negative drift, physical consistency).
2. Compute CPCB pollutant sub-indices, overall AQI, prominent pollutant, and AQI category.
3. Analyze monthly, seasonal, and station-level AQI trends.
4. Explore relationships between particulate matter ($PM_{2.5}$, $PM_{10}$), gaseous pollutants, and weather.
"""))

    # 2. Imports & Load Raw CSV
    cells.append(nbf.v4.new_markdown_cell("""## 2. Import Libraries & Load Raw CSV
Only standard Python data science libraries are used so this notebook runs independently."""))

    cells.append(nbf.v4.new_code_cell("""import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Plot styling
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
plt.rcParams["figure.dpi"] = 120
plt.rcParams["figure.autolayout"] = True

# Path to the raw CSV file (works whether launched from notebooks/ or project root)
DATA_PATH = "../data/raw/bengaluru_aqi_raw.csv"
if not os.path.exists(DATA_PATH):
    DATA_PATH = "data/raw/bengaluru_aqi_raw.csv"

df_raw = pd.read_csv(DATA_PATH)
print(f"Loaded raw dataset from: {DATA_PATH}")
print(f"Shape: {df_raw.shape[0]:,} rows x {df_raw.shape[1]} columns")
df_raw.head()"""))

    # 3. Raw Data Quality Audit
    cells.append(nbf.v4.new_markdown_cell("""## 3. Raw Data Quality Audit
Before cleaning, we inspect missing values, negative sensor readings (zero-drift), and physically invalid records (`pm10 < pm25`)."""))

    cells.append(nbf.v4.new_code_cell("""pollutant_cols = ["pm25", "pm10", "no2", "so2", "co", "o3", "nh3"]
weather_cols = ["temperature", "relative_humidity", "wind_speed"]
numeric_sensor_cols = pollutant_cols + weather_cols

# 1. Missing values per column
missing = df_raw.isna().sum()
print("Missing values before cleaning:")
print(missing[missing > 0] if (missing > 0).any() else "No missing values.")

# 2. Negative sensor readings
neg_counts = (df_raw[numeric_sensor_cols] < 0).sum()
print("\\nNegative sensor readings (zero-drift):")
print(neg_counts[neg_counts > 0] if (neg_counts > 0).any() else "No negative values.")

# 3. Physical consistency check: PM10 should be >= PM2.5
inconsistent_pm = (df_raw["pm10"] < df_raw["pm25"]).sum()
print(f"\\nRows where PM10 < PM2.5: {inconsistent_pm}")"""))

    # 4. Data Preprocessing
    cells.append(nbf.v4.new_markdown_cell("""## 4. Data Preprocessing
We clean the dataset in clear, sequential steps:
1. **Parse dates & clean text columns** (`station`, `zone`, `station_type`).
2. **Fix negative sensor values** by replacing `< 0` with `NaN`.
3. **Impute missing values** using station-level forward/backward fill, followed by column medians.
4. **Enforce physical consistency** (`pm10 >= pm25`, setting `pm10 = pm25 * 1.35` where violated).
5. **Compute CPCB AQI** from pollutant sub-indices and assign health categories.
6. **Engineer time & ratio features** (`year`, `month`, `season`, `is_weekend`, `exceedance_day`, `pm_ratio`)."""))

    cells.append(nbf.v4.new_code_cell("""df = df_raw.copy()

# Step 1: Parse dates and strip extra whitespace from text columns
df["date"] = pd.to_datetime(df["date"], dayfirst=True, errors="coerce")
df = df.dropna(subset=["date"]).copy()

for col in ["station", "zone", "station_type"]:
    df[col] = df[col].astype(str).str.strip()

# Sort chronologically per station so time-based fill is accurate
df = df.sort_values(["station", "date"]).reset_index(drop=True)

# Step 2: Convert sensor columns to numeric and replace negative drift with NaN
for col in numeric_sensor_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")
    df.loc[df[col] < 0, col] = np.nan

# Step 3: Impute missing values per station (forward-fill + back-fill), then global median
for col in numeric_sensor_cols:
    df[col] = df.groupby("station")[col].transform(lambda s: s.ffill().bfill())
    df[col] = df[col].fillna(df[col].median())

# Step 4: Enforce physical consistency (PM10 >= PM2.5)
bad_pm = df["pm10"] < df["pm25"]
df.loc[bad_pm, "pm10"] = df.loc[bad_pm, "pm25"] * 1.35

print(f"Cleaned rows: {len(df):,} | Remaining nulls: {df[numeric_sensor_cols].isna().sum().sum()}")"""))

    cells.append(nbf.v4.new_code_cell("""# Step 5: Calculate CPCB Sub-Indices, Overall AQI, Prominent Pollutant & Category
CPCB_BREAKPOINTS = {
    "pm25": [(0, 30, 0, 50), (30, 60, 51, 100), (60, 90, 101, 200), (90, 120, 201, 300), (120, 250, 301, 400), (250, 500, 401, 500)],
    "pm10": [(0, 50, 0, 50), (50, 100, 51, 100), (100, 250, 101, 200), (250, 350, 201, 300), (350, 430, 301, 400), (430, 600, 401, 500)],
    "no2":  [(0, 40, 0, 50), (40, 80, 51, 100), (80, 180, 101, 200), (180, 280, 201, 300), (280, 400, 301, 400), (400, 600, 401, 500)],
    "so2":  [(0, 40, 0, 50), (40, 80, 51, 100), (80, 380, 101, 200), (380, 800, 201, 300), (800, 1600, 301, 400), (1600, 2000, 401, 500)],
    "co":   [(0, 1.0, 0, 50), (1.0, 2.0, 51, 100), (2.0, 10.0, 101, 200), (10.0, 17.0, 201, 300), (17.0, 34.0, 301, 400), (34.0, 50.0, 401, 500)],
    "o3":   [(0, 50, 0, 50), (50, 100, 51, 100), (100, 168, 101, 200), (168, 208, 201, 300), (208, 748, 301, 400), (748, 1000, 401, 500)],
    "nh3":  [(0, 200, 0, 50), (200, 400, 51, 100), (400, 800, 101, 200), (800, 1200, 201, 300), (1200, 1800, 301, 400), (1800, 2400, 401, 500)],
}

def calculate_subindex(param, value):
    if pd.isna(value) or value < 0:
        return np.nan
    for c_lo, c_hi, i_lo, i_hi in CPCB_BREAKPOINTS[param]:
        if c_lo <= value <= c_hi:
            return round(i_lo + ((i_hi - i_lo) / (c_hi - c_lo)) * (value - c_lo), 1)
    return 500.0

def get_aqi_category(aqi):
    v = round(aqi)
    if v <= 50: return "Good"
    if v <= 100: return "Satisfactory"
    if v <= 200: return "Moderate"
    if v <= 300: return "Poor"
    if v <= 400: return "Very Poor"
    return "Severe"

display_names = {"pm25": "PM2.5", "pm10": "PM10", "no2": "NO2", "so2": "SO2", "co": "CO", "o3": "O3", "nh3": "NH3"}
sub_indices = pd.DataFrame({
    display_names[p]: df[p].apply(lambda val: calculate_subindex(p, val))
    for p in pollutant_cols
})

df["aqi"] = sub_indices.max(axis=1).round().astype(int)
df["prominent_pollutant"] = sub_indices.idxmax(axis=1)
df["aqi_category"] = df["aqi"].apply(get_aqi_category)

# Step 6: Feature Engineering
def get_season(month):
    if month in [12, 1, 2]: return "Winter"
    if month in [3, 4, 5]: return "Summer / Pre-Monsoon"
    if month in [6, 7, 8, 9]: return "Monsoon"
    return "Post-Monsoon"

df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month
df["month_name"] = df["date"].dt.strftime("%b")
df["day_of_week"] = df["date"].dt.strftime("%A")
df["is_weekend"] = df["date"].dt.weekday >= 5
df["year_month"] = df["date"].dt.strftime("%Y-%m")
df["season"] = df["month"].apply(get_season)
df["exceedance_day"] = df["aqi"] > 100
df["pm_ratio"] = (df["pm25"] / df["pm10"].replace(0, np.nan)).round(3)

print(f"Date Range: {df['date'].min().date()} to {df['date'].max().date()}")
print(f"Stations: {df['station'].nunique()} | Mean AQI: {df['aqi'].mean():.1f}")
df.head()"""))

    # 5. Descriptive Statistics
    cells.append(nbf.v4.new_markdown_cell("""## 5. Descriptive Statistics"""))
    cells.append(nbf.v4.new_code_cell("""analysis_cols = ["aqi", "pm25", "pm10", "no2", "so2", "co", "o3", "temperature", "relative_humidity", "wind_speed"]
df[analysis_cols].describe().T.round(2)"""))

    # 6. Monthly & Seasonal Trends
    cells.append(nbf.v4.new_markdown_cell("""## 6. Temporal Trend & Seasonal Analysis"""))
    cells.append(nbf.v4.new_code_cell("""monthly = df.groupby("year_month")["aqi"].mean().reset_index()

plt.figure(figsize=(14, 5))
plt.plot(monthly["year_month"], monthly["aqi"], marker="o", color="#1f77b4", linewidth=2.2, label="Bengaluru Mean AQI")
plt.axhline(100, color="#2ca02c", linestyle="--", linewidth=1.5, label="CPCB Clean Air Limit (100)")
plt.title("Monthly Mean Air Quality Index (AQI) in Bengaluru (2022 - 2024)", fontsize=14, fontweight="bold")
plt.xlabel("Year-Month")
plt.ylabel("Air Quality Index (AQI)")
plt.xticks(rotation=45, ha="right")
plt.legend()
plt.show()"""))

    cells.append(nbf.v4.new_code_cell("""seasonal = (
    df.groupby("season")
    .agg(
        mean_aqi=("aqi", "mean"),
        mean_pm25=("pm25", "mean"),
        mean_pm10=("pm10", "mean"),
        mean_no2=("no2", "mean"),
        exceedance_pct=("exceedance_day", lambda s: s.mean() * 100),
    )
    .round(1)
    .reindex(["Monsoon", "Post-Monsoon", "Winter", "Summer / Pre-Monsoon"])
)
seasonal"""))

    # 7. Station Rankings
    cells.append(nbf.v4.new_markdown_cell("""## 7. Station-Wise Pollution Ranking"""))
    cells.append(nbf.v4.new_code_cell("""station_rank = (
    df.groupby("station")["aqi"]
    .mean()
    .sort_values(ascending=True)
    .reset_index(name="avg_aqi")
)

plt.figure(figsize=(12, 6))
plt.barh(station_rank["station"], station_rank["avg_aqi"], color="#e67e22")
plt.axvline(100, color="#2ca02c", linestyle="--", label="Clean Air Standard (100)")
plt.title("Monitoring Station Ranking by Average AQI (15 CAAQMS Sites)", fontsize=14, fontweight="bold")
plt.xlabel("Average AQI")
plt.legend()
plt.show()"""))

    # 8. PM2.5 vs PM10
    cells.append(nbf.v4.new_markdown_cell("""## 8. Particulate Matter Dynamics ($PM_{2.5}$ vs. $PM_{10}$)"""))
    cells.append(nbf.v4.new_code_cell("""sample = df.sample(min(3000, len(df)), random_state=42)
palette = {
    "Good": "#2ca02c",
    "Satisfactory": "#8fce00",
    "Moderate": "#f1c40f",
    "Poor": "#e67e22",
    "Very Poor": "#e74c3c",
    "Severe": "#8e44ad",
}

plt.figure(figsize=(10, 6))
sns.scatterplot(data=sample, x="pm10", y="pm25", hue="aqi_category", palette=palette, alpha=0.7, s=40)
plt.title("PM2.5 vs PM10 Concentration Relationship", fontsize=14, fontweight="bold")
plt.xlabel("PM10 (µg/m³)")
plt.ylabel("PM2.5 (µg/m³)")
plt.legend(title="AQI Category", bbox_to_anchor=(1.05, 1), loc="upper left")
plt.show()"""))

    # 9. Correlation Heatmap
    cells.append(nbf.v4.new_markdown_cell("""## 9. Pollutant & Meteorological Correlation Matrix"""))
    cells.append(nbf.v4.new_code_cell("""plt.figure(figsize=(9, 7))
corr = df[analysis_cols].corr()
sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", vmin=-1, vmax=1, linewidths=0.5)
plt.title("Correlation Heatmap: Criteria Pollutants & Surface Meteorology", fontsize=14, fontweight="bold")
plt.show()"""))

    # 10. Key Findings
    cells.append(nbf.v4.new_markdown_cell("""## 10. Key Findings & Takeaways
1. **Critical Hotspots:** Traffic-heavy transit hubs and industrial corridors (City Railway Station, Central Silk Board, Peenya Industrial Area) record the highest average AQI and exceedance rates.
2. **Seasonal Scavenging:** Monsoon rainfall (June–September) washes out airborne particulates, lowering AQI into `Good`/`Satisfactory` bands, whereas Winter inversions (December–January) trap pollutants near the surface.
3. **Particulate Dominance:** $PM_{2.5}$ and $PM_{10}$ strongly co-vary and drive most exceedance days across Bengaluru.
"""))

    nb.cells = cells
    os.makedirs(NOTEBOOKS_DIR, exist_ok=True)
    nb_path = os.path.join(NOTEBOOKS_DIR, "exploratory_analysis.ipynb")
    with open(nb_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Generated standalone notebook: {nb_path}")


if __name__ == "__main__":
    create_notebook()
