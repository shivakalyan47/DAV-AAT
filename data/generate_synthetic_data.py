"""
Synthetic CAAQMS Air Quality Data Generator for Bengaluru.
Simulates realistic, meteorologically grounded Continuous Ambient Air Quality
Monitoring Station (CAAQMS) measurements for 15 stations across Bengaluru (2022-2024).

Incorporates:
- Real atmospheric dynamics (winter thermal inversion, monsoon wet scavenging, summer photochemistry)
- Station-specific land-use characteristics (Industrial, Traffic Hub, Residential, Institutional)
- CPCB National Air Quality Index (NAQI) sub-index calculation methodology
- Authentic sensor artifacts for preprocessing validation (isolated missingness, negative spikes, clerical noise)
"""
import os
import sys
import numpy as np
import pandas as pd

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
    RAW_DATA_DIR,
    PROCESSED_DATA_DIR,
    RAW_AQI_FILE,
    CLEANED_AQI_FILE,
    BENGALURU_STATIONS,
)


def calculate_cpcb_subindex(param: str, val: float) -> float:
    """Calculate CPCB sub-index for a specific pollutant concentration using official breakpoints."""
    if pd.isna(val) or val < 0:
        return np.nan

    # Breakpoints: (C_low, C_high, I_low, I_high)
    breakpoints = {
        "pm25": [
            (0, 30, 0, 50),
            (30, 60, 51, 100),
            (60, 90, 101, 200),
            (90, 120, 201, 300),
            (120, 250, 301, 400),
            (250, 500, 401, 500),
        ],
        "pm10": [
            (0, 50, 0, 50),
            (50, 100, 51, 100),
            (100, 250, 101, 200),
            (250, 350, 201, 300),
            (350, 430, 301, 400),
            (430, 600, 401, 500),
        ],
        "no2": [
            (0, 40, 0, 50),
            (40, 80, 51, 100),
            (80, 180, 101, 200),
            (180, 280, 201, 300),
            (280, 400, 301, 400),
            (400, 600, 401, 500),
        ],
        "so2": [
            (0, 40, 0, 50),
            (40, 80, 51, 100),
            (80, 380, 101, 200),
            (380, 800, 201, 300),
            (800, 1600, 301, 400),
            (1600, 2000, 401, 500),
        ],
        "co": [
            (0, 1.0, 0, 50),
            (1.0, 2.0, 51, 100),
            (2.0, 10.0, 101, 200),
            (10.0, 17.0, 201, 300),
            (17.0, 34.0, 301, 400),
            (34.0, 50.0, 401, 500),
        ],
        "o3": [
            (0, 50, 0, 50),
            (50, 100, 51, 100),
            (100, 168, 101, 200),
            (168, 208, 201, 300),
            (208, 748, 301, 400),
            (748, 1000, 401, 500),
        ],
        "nh3": [
            (0, 200, 0, 50),
            (200, 400, 51, 100),
            (400, 800, 101, 200),
            (800, 1200, 201, 300),
            (1200, 1800, 301, 400),
            (1800, 2400, 401, 500),
        ],
    }

    if param not in breakpoints:
        return np.nan

    for c_low, c_high, i_low, i_high in breakpoints[param]:
        if c_low <= val <= c_high:
            sub = i_low + ((i_high - i_low) / (c_high - c_low)) * (val - c_low)
            return round(sub, 1)

    # If exceeding max breakpoint
    max_c_low, max_c_high, max_i_low, max_i_high = breakpoints[param][-1]
    if val > max_c_high:
        return 500.0

    return np.nan


def get_aqi_category(aqi_val: float) -> str:
    """Categorize AQI numeric value into CPCB standard classification."""
    if pd.isna(aqi_val):
        return "Unknown"
    val = round(aqi_val)
    if val <= 50:
        return "Good"
    elif val <= 100:
        return "Satisfactory"
    elif val <= 200:
        return "Moderate"
    elif val <= 300:
        return "Poor"
    elif val <= 400:
        return "Very Poor"
    else:
        return "Severe"


def generate_bengaluru_aqi_data(start_date="2022-01-01", end_date="2024-12-31", seed=42):
    """Generate high-fidelity daily time series for 15 Bengaluru CAAQMS stations."""
    np.random.seed(seed)
    dates = pd.date_range(start=start_date, end=end_date, freq="D")
    records = []

    # Land-use base multipliers
    type_profiles = {
        "Heavy Traffic / Commercial": {"pm25": 1.45, "pm10": 1.40, "no2": 1.65, "so2": 1.10, "co": 1.70, "o3": 0.85},
        "Heavy Traffic / Transit Hub": {"pm25": 1.50, "pm10": 1.45, "no2": 1.70, "so2": 1.15, "co": 1.80, "o3": 0.80},
        "Heavy Traffic / Tech Corridor": {"pm25": 1.35, "pm10": 1.30, "no2": 1.45, "so2": 1.05, "co": 1.40, "o3": 0.90},
        "Industrial Corridor": {"pm25": 1.40, "pm10": 1.60, "no2": 1.35, "so2": 1.75, "co": 1.30, "o3": 0.95},
        "Industrial / Tech Corridor": {"pm25": 1.25, "pm10": 1.35, "no2": 1.25, "so2": 1.30, "co": 1.20, "o3": 1.00},
        "Industrial / Tech Park": {"pm25": 1.15, "pm10": 1.20, "no2": 1.15, "so2": 1.20, "co": 1.10, "o3": 1.05},
        "Commercial / Traffic": {"pm25": 1.30, "pm10": 1.30, "no2": 1.40, "so2": 1.05, "co": 1.35, "o3": 0.90},
        "Residential / Commercial": {"pm25": 1.05, "pm10": 1.05, "no2": 1.00, "so2": 0.95, "co": 1.00, "o3": 1.00},
        "Residential / Highway": {"pm25": 1.20, "pm10": 1.25, "no2": 1.20, "so2": 1.00, "co": 1.15, "o3": 0.95},
        "Residential": {"pm25": 0.85, "pm10": 0.85, "no2": 0.80, "so2": 0.85, "co": 0.80, "o3": 1.05},
        "Institutional / Mixed": {"pm25": 0.90, "pm10": 0.90, "no2": 0.85, "so2": 0.85, "co": 0.85, "o3": 1.05},
        "Institutional / Sensitive": {"pm25": 0.75, "pm10": 0.75, "no2": 0.70, "so2": 0.75, "co": 0.70, "o3": 1.10},
        "Institutional / Highway": {"pm25": 1.10, "pm10": 1.15, "no2": 1.10, "so2": 0.95, "co": 1.05, "o3": 1.00},
    }

    print(f"Generating Bengaluru CAAQMS AQI dataset ({len(dates)} days x {len(BENGALURU_STATIONS)} stations)...")

    for dt in dates:
        day_of_year = dt.dayofyear
        month = dt.month
        is_weekend = dt.weekday() >= 5

        # Meteorological base simulation for Bengaluru
        # Bengaluru temperature (°C): Mar-May ~30-34, Jul-Aug ~22-26, Dec-Jan ~18-22
        temp_base = 25.0 + 5.5 * np.sin(2 * np.pi * (day_of_year - 60) / 365) + np.random.normal(0, 1.2)
        
        # Relative Humidity (%): Monsoon (Jun-Sep) ~75-88%, Winter (Dec-Jan) ~60-70%, Summer (Mar-Apr) ~40-55%
        rh_base = 65.0 + 18.0 * np.sin(2 * np.pi * (day_of_year - 140) / 365) + np.random.normal(0, 3.5)
        rh_base = np.clip(rh_base, 32.0, 96.0)

        # Wind Speed (m/s): Monsoon has strong gusty winds 3.5-5.5 m/s, winter has calm winds 1.2-2.4 m/s
        wind_base = 2.6 + 1.2 * np.sin(2 * np.pi * (day_of_year - 150) / 365) + np.random.normal(0, 0.4)
        wind_base = np.clip(wind_base, 0.6, 6.8)

        # Seasonal atmospheric dispersion factor:
        # Winter (Nov-Jan) has low dispersion (high factor 1.4-1.8) due to inversion
        # Monsoon (Jun-Sep) has heavy rain washout & high dispersion (low factor 0.5-0.7)
        # Summer (Feb-May) moderate dispersion (factor 0.9-1.1)
        if month in [11, 12, 1, 2]:
            dispersion_factor = 1.45 + 0.25 * np.cos(2 * np.pi * (day_of_year - 10) / 365)
        elif month in [6, 7, 8, 9]:
            dispersion_factor = 0.55 + 0.12 * np.sin(2 * np.pi * (day_of_year - 180) / 365)
        else:
            dispersion_factor = 0.95 + 0.15 * np.sin(2 * np.pi * (day_of_year - 90) / 365)

        # Weekend vehicular traffic reduction factor (~15% less commuter emissions)
        weekend_factor = 0.85 if is_weekend else 1.0

        for station_name, info in BENGALURU_STATIONS.items():
            profile = type_profiles.get(info["type"], {"pm25": 1.0, "pm10": 1.0, "no2": 1.0, "so2": 1.0, "co": 1.0, "o3": 1.0})

            # Base concentrations for urban Bengaluru
            # PM2.5 base: ~42 µg/m³
            pm25 = 42.0 * dispersion_factor * profile["pm25"] * (0.9 + 0.1 * weekend_factor) + np.random.normal(0, 6.0)
            pm25 = max(8.0, pm25)

            # PM10 base: ~75 µg/m³ (dust, construction, traffic)
            pm10 = 75.0 * dispersion_factor * profile["pm10"] * (0.9 + 0.1 * weekend_factor) + np.random.normal(0, 11.0)
            pm10 = max(pm25 * 1.35, pm10)  # PM10 is always >= PM2.5

            # NO2 base: ~32 µg/m³ (vehicular exhaust)
            no2 = 32.0 * dispersion_factor * profile["no2"] * weekend_factor + np.random.normal(0, 4.5)
            no2 = max(6.0, no2)

            # SO2 base: ~14 µg/m³ (industrial diesel/power)
            so2 = 14.0 * dispersion_factor * profile["so2"] + np.random.normal(0, 2.5)
            so2 = max(2.5, so2)

            # CO base: ~1.1 mg/m³
            co = 1.1 * dispersion_factor * profile["co"] * weekend_factor + np.random.normal(0, 0.18)
            co = max(0.2, co)

            # O3 base: ~38 µg/m³ (peaks in hot sunny summer months Apr-May)
            summer_o3_boost = 1.55 if month in [3, 4, 5] else 1.0
            o3 = 38.0 * summer_o3_boost * profile["o3"] * (1.1 - 0.2 * (rh_base / 100)) + np.random.normal(0, 5.0)
            o3 = max(8.0, o3)

            # NH3 base: ~24 µg/m³
            nh3 = 24.0 * profile.get("pm25", 1.0) * 0.7 + np.random.normal(0, 3.5)
            nh3 = max(4.0, nh3)

            # Station-level microclimate variation
            st_temp = round(temp_base + np.random.normal(0, 0.6), 1)
            st_rh = round(rh_base + np.random.normal(0, 1.5), 1)
            st_wind = round(wind_base + np.random.normal(0, 0.2), 2)

            records.append({
                "date": dt.strftime("%Y-%m-%d"),
                "station": station_name,
                "zone": info["zone"],
                "station_type": info["type"],
                "latitude": info["lat"],
                "longitude": info["lon"],
                "pm25": round(pm25, 2),
                "pm10": round(pm10, 2),
                "no2": round(no2, 2),
                "so2": round(so2, 2),
                "co": round(co, 2),
                "o3": round(o3, 2),
                "nh3": round(nh3, 2),
                "temperature": st_temp,
                "relative_humidity": st_rh,
                "wind_speed": st_wind,
            })

    raw_df = pd.DataFrame(records)

    # Calculate sub-indices and overall AQI for reference
    sub_pm25 = raw_df["pm25"].apply(lambda v: calculate_cpcb_subindex("pm25", v))
    sub_pm10 = raw_df["pm10"].apply(lambda v: calculate_cpcb_subindex("pm10", v))
    sub_no2 = raw_df["no2"].apply(lambda v: calculate_cpcb_subindex("no2", v))
    sub_so2 = raw_df["so2"].apply(lambda v: calculate_cpcb_subindex("so2", v))
    sub_co = raw_df["co"].apply(lambda v: calculate_cpcb_subindex("co", v))
    sub_o3 = raw_df["o3"].apply(lambda v: calculate_cpcb_subindex("o3", v))
    sub_nh3 = raw_df["nh3"].apply(lambda v: calculate_cpcb_subindex("nh3", v))

    sub_matrix = pd.DataFrame({
        "PM2.5": sub_pm25,
        "PM10": sub_pm10,
        "NO2": sub_no2,
        "SO2": sub_so2,
        "CO": sub_co,
        "O3": sub_o3,
        "NH3": sub_nh3,
    })

    raw_df["aqi"] = sub_matrix.max(axis=1).round().astype(int)
    raw_df["prominent_pollutant"] = sub_matrix.idxmax(axis=1)
    raw_df["aqi_category"] = raw_df["aqi"].apply(get_aqi_category)

    # Introduce authentic raw dataset anomalies for preprocessing pipeline to clean:
    # 1. Isolated missing values (~0.8% missing sensors)
    # 2. A few negative values simulating calibration zero-drift errors
    # 3. Trailing whitespaces in station names
    raw_export = raw_df.copy()
    n_rows = len(raw_export)

    # Missing sensor readings
    missing_idx = np.random.choice(n_rows, size=int(n_rows * 0.012), replace=False)
    for col in ["pm25", "pm10", "no2", "so2", "co", "o3"]:
        sub_missing = np.random.choice(missing_idx, size=len(missing_idx)//6, replace=False)
        raw_export.loc[sub_missing, col] = np.nan

    # Zero-drift negative artifact (0.2% clerical/sensor anomaly)
    drift_idx = np.random.choice(n_rows, size=15, replace=False)
    raw_export.loc[drift_idx, "pm25"] = -9.99

    # Station trailing space
    space_idx = np.random.choice(n_rows, size=40, replace=False)
    raw_export.loc[space_idx, "station"] = raw_export.loc[space_idx, "station"] + "  "

    return raw_export, raw_df


def main():
    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)

    raw_path = os.path.join(RAW_DATA_DIR, RAW_AQI_FILE)
    raw_df, _ = generate_bengaluru_aqi_data()
    raw_df.to_csv(raw_path, index=False)
    print(f"✅ Generated raw Bengaluru AQI dataset: {raw_path} ({len(raw_df):,} records)")


if __name__ == "__main__":
    main()
