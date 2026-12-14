"""
Data Loader Module for Bengaluru Air Quality Index (AQI) Analytics.
Handles loading raw and processed datasets, column schema validation, and alias resolution.
"""
import os
import sys
import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
    RAW_DATA_DIR,
    PROCESSED_DATA_DIR,
    RAW_AQI_FILE,
    CLEANED_AQI_FILE,
)

# Canonical column aliases mapping for custom CSV imports
COLUMN_ALIASES = {
    # Date aliases
    "date": ["date", "datetime", "date_time", "timestamp", "observation_date", "reading_date", "time", "date_and_time"],
    # Station aliases
    "station": ["station", "station_name", "location", "monitoring_station", "site", "site_name"],
    # Zone aliases
    "zone": ["zone", "region", "area", "bbmp_zone", "district"],
    # Station type aliases
    "station_type": ["station_type", "type", "area_type", "land_use", "category_type", "classification"],
    # Particulate Matter aliases
    "pm25": ["pm25", "pm2.5", "pm_25", "pm_2.5", "pm2_5", "particulate_matter_2.5", "fine_particles", "pm_2_5"],
    "pm10": ["pm10", "pm_10", "particulate_matter_10", "respirable_dust", "rspm"],
    # Gaseous Pollutants aliases
    "no2": ["no2", "nitrogen_dioxide", "no_2"],
    "so2": ["so2", "sulphur_dioxide", "sulfur_dioxide", "so_2"],
    "co": ["co", "carbon_monoxide"],
    "o3": ["o3", "ozone", "o_3"],
    "nh3": ["nh3", "ammonia", "nh_3"],
    # Weather parameters
    "temperature": ["temperature", "temp", "temp_c", "ambient_temp"],
    "relative_humidity": ["relative_humidity", "humidity", "rh", "rh_percent"],
    "wind_speed": ["wind_speed", "wind", "ws", "wind_velocity"],
    # AQI
    "aqi": ["aqi", "air_quality_index", "cpcb_aqi", "overall_aqi"],
    "prominent_pollutant": ["prominent_pollutant", "dominant_pollutant", "lead_pollutant", "pollutant"],
    "aqi_category": ["aqi_category", "category", "air_quality_status", "health_category"],
}

REQUIRED_COLUMNS = ["date", "station", "pm25", "pm10"]


def _clean_str(s: str) -> str:
    """Normalize string by removing spaces, dashes, dots, and converting to lowercase."""
    return str(s).strip().lower().replace(" ", "_").replace("-", "_").replace(".", "_")


def map_column_aliases(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize column names to lower_snake_case and resolve known domain aliases."""
    normalized = {}
    lower_map = {_clean_str(col): col for col in df.columns}
    
    for canonical, aliases in COLUMN_ALIASES.items():
        matched = False
        for alias in aliases:
            clean_alias = _clean_str(alias)
            if clean_alias in lower_map:
                normalized[lower_map[clean_alias]] = canonical
                matched = True
                break
        if not matched and _clean_str(canonical) in lower_map:
            normalized[lower_map[_clean_str(canonical)]] = canonical

    df_renamed = df.rename(columns=normalized)
    # Ensure remaining columns are lowercase snake_case
    df_renamed.columns = [_clean_str(c) for c in df_renamed.columns]
    return df_renamed


def validate_required_columns(df: pd.DataFrame) -> tuple[bool, list[str]]:
    """Verify that essential air quality analysis columns are present."""
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    return len(missing) == 0, missing


def load_raw_data() -> pd.DataFrame:
    """Load raw CAAQMS dataset from data/raw/."""
    raw_path = os.path.join(RAW_DATA_DIR, RAW_AQI_FILE)
    if not os.path.exists(raw_path):
        raise FileNotFoundError(f"Raw data file not found at: {raw_path}. Run generate_synthetic_data.py first.")
    df = pd.read_csv(raw_path)
    return map_column_aliases(df)


def load_cleaned_data() -> pd.DataFrame:
    """Load cleaned dataset from data/processed/, or clean raw data if not found."""
    clean_path = os.path.join(PROCESSED_DATA_DIR, CLEANED_AQI_FILE)
    if os.path.exists(clean_path):
        df = pd.read_csv(clean_path)
        return map_column_aliases(df)
    
    # Fallback to cleaning raw data
    raw_df = load_raw_data()
    from src.preprocessing import clean_data
    cleaned_df, _ = clean_data(raw_df)
    cleaned_df.to_csv(clean_path, index=False)
    return cleaned_df


@st.cache_data(show_spinner="Loading Bengaluru AQI dataset...")
def load_data_cached() -> pd.DataFrame:
    """Cached loader for Streamlit dashboard."""
    return load_cleaned_data()
