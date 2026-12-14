"""
Unit tests for src.preprocessing module.
Tests CPCB sub-index formulas, AQI categorization, missing value detection, and the cleaning pipeline.
"""
import pytest
import pandas as pd
import numpy as np
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.preprocessing import (
    calculate_subindex,
    get_aqi_category,
    get_season,
    detect_missing_values,
    clean_data,
)
from src.data_loader import map_column_aliases


def test_calculate_subindex_pm25():
    # PM2.5 breakpoints: (0, 30, 0, 50), (30, 60, 51, 100), (60, 90, 101, 200)
    assert calculate_subindex("pm25", 15.0) == 25.0
    assert calculate_subindex("pm25", 30.0) == 50.0
    # At 45: 51 + (49/30)*15 = 51 + 24.5 = 75.5
    assert calculate_subindex("pm25", 45.0) == 75.5
    # Negative or NaN
    assert np.isnan(calculate_subindex("pm25", -5.0))
    assert np.isnan(calculate_subindex("pm25", np.nan))


def test_calculate_subindex_pm10():
    # PM10: (0, 50, 0, 50), (50, 100, 51, 100)
    assert calculate_subindex("pm10", 25.0) == 25.0
    assert calculate_subindex("pm10", 50.0) == 50.0
    assert calculate_subindex("pm10", 100.0) == 100.0


def test_calculate_subindex_co():
    # CO: (0, 1.0, 0, 50), (1.0, 2.0, 51, 100)
    assert calculate_subindex("co", 0.5) == 25.0
    assert calculate_subindex("co", 1.0) == 50.0
    assert calculate_subindex("co", 1.5) == 75.5


def test_get_aqi_category():
    assert get_aqi_category(25) == "Good"
    assert get_aqi_category(50) == "Good"
    assert get_aqi_category(51) == "Satisfactory"
    assert get_aqi_category(100) == "Satisfactory"
    assert get_aqi_category(101) == "Moderate"
    assert get_aqi_category(200) == "Moderate"
    assert get_aqi_category(201) == "Poor"
    assert get_aqi_category(300) == "Poor"
    assert get_aqi_category(301) == "Very Poor"
    assert get_aqi_category(400) == "Very Poor"
    assert get_aqi_category(450) == "Severe"
    assert get_aqi_category(np.nan) == "Unknown"


def test_get_season():
    assert get_season(1) == "Winter"
    assert get_season(4) == "Summer / Pre-Monsoon"
    assert get_season(7) == "Monsoon"
    assert get_season(10) == "Post-Monsoon"


def test_detect_missing_values():
    df = pd.DataFrame({
        "a": [1, 2, np.nan],
        "b": [4, 5, 6],
        "c": [np.nan, np.nan, 9],
    })
    missing = detect_missing_values(df)
    assert len(missing) == 2
    assert "c" in missing["Column"].values
    assert "a" in missing["Column"].values
    assert "b" not in missing["Column"].values


def test_map_column_aliases():
    df = pd.DataFrame({
        "Date Time": ["2024-01-01"],
        "Station Name": ["Silk Board"],
        "PM 2.5": [45.0],
        "PM_10": [80.0],
        "NO_2": [30.0],
    })
    mapped = map_column_aliases(df)
    assert "date" in mapped.columns
    assert "station" in mapped.columns
    assert "pm25" in mapped.columns
    assert "pm10" in mapped.columns
    assert "no2" in mapped.columns


def test_clean_data_pipeline():
    raw_sample = pd.DataFrame({
        "Date": ["2024-01-01", "2024-01-02", "2024-01-03"],
        "Station": ["Central Silk Board  ", "Central Silk Board", "Central Silk Board"],
        "PM2.5": [50.0, -9.99, 65.0],  # Negative sensor drift on row 1
        "PM10": [80.0, 110.0, 40.0],  # PM10 < PM2.5 on row 2 (40 < 65)
        "NO2": [35.0, np.nan, 45.0],  # Missing value on row 1
    })

    cleaned, report = clean_data(raw_sample)

    assert len(cleaned) == 3
    # Check whitespace stripped
    assert cleaned["station"].iloc[0] == "Central Silk Board"
    # Check negative drift fixed
    assert (cleaned["pm25"] >= 0).all()
    # Check PM10 >= PM2.5 enforced
    assert (cleaned["pm10"] >= cleaned["pm25"]).all()
    # Check missing NO2 imputed
    assert not cleaned["no2"].isna().any()
    # Check AQI and category computed
    assert "aqi" in cleaned.columns
    assert "aqi_category" in cleaned.columns
    assert "season" in cleaned.columns
    assert "year_month" in cleaned.columns
