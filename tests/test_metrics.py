"""
Unit tests for src.metrics module.
Tests environmental KPI calculations, aggregations, station rankings, and edge cases.
"""
import pytest
import pandas as pd
import numpy as np
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.metrics import (
    city_average_aqi,
    total_monitoring_days,
    total_observations,
    clean_air_days,
    critical_exceedance_rate,
    peak_aqi_record,
    station_aqi_ranking,
    pollutant_summary,
    zone_aqi_summary,
    landuse_summary,
    aqi_category_distribution,
    station_type_distribution,
    health_impact_analysis,
    generate_insights,
)


@pytest.fixture
def sample_aqi_df():
    """Create a controlled sample DataFrame for metrics testing."""
    return pd.DataFrame({
        "date": ["2024-01-01", "2024-01-01", "2024-01-02", "2024-01-02"],
        "station": ["BTM Layout", "Peenya Industrial Area", "BTM Layout", "Peenya Industrial Area"],
        "zone": ["South Zone", "West Zone", "South Zone", "West Zone"],
        "station_type": ["Residential", "Industrial Corridor", "Residential", "Industrial Corridor"],
        "pm25": [40.0, 80.0, 45.0, 95.0],
        "pm10": [70.0, 150.0, 80.0, 180.0],
        "no2": [25.0, 45.0, 30.0, 50.0],
        "so2": [10.0, 20.0, 12.0, 22.0],
        "co": [0.8, 1.5, 0.9, 1.8],
        "o3": [30.0, 40.0, 35.0, 42.0],
        "nh3": [15.0, 25.0, 18.0, 28.0],
        "aqi": [75, 160, 82, 190],
        "prominent_pollutant": ["PM10", "PM2.5", "PM10", "PM2.5"],
        "aqi_category": ["Satisfactory", "Moderate", "Satisfactory", "Moderate"],
        "year_month": ["2024-01", "2024-01", "2024-01", "2024-01"],
        "season": ["Winter", "Winter", "Winter", "Winter"],
        "is_weekend": [False, False, False, False],
    })


def test_city_average_aqi(sample_aqi_df):
    avg = city_average_aqi(sample_aqi_df)
    expected = round((75 + 160 + 82 + 190) / 4, 1)
    assert avg == expected
    assert city_average_aqi(pd.DataFrame()) == 0.0


def test_total_monitoring_days(sample_aqi_df):
    days = total_monitoring_days(sample_aqi_df)
    assert days == 2
    assert total_monitoring_days(pd.DataFrame()) == 0


def test_total_observations(sample_aqi_df):
    assert total_observations(sample_aqi_df) == 4
    assert total_observations(pd.DataFrame()) == 0


def test_clean_air_days(sample_aqi_df):
    # Day 1 mean: (75 + 160)/2 = 117.5 (>100)
    # Day 2 mean: (82 + 190)/2 = 136 (>100)
    count, pct = clean_air_days(sample_aqi_df)
    assert count == 0
    assert pct == 0.0

    # Modify sample to test clean air day detection
    clean_sample = sample_aqi_df.copy()
    clean_sample["aqi"] = [45, 55, 60, 70]
    c_count, c_pct = clean_air_days(clean_sample)
    assert c_count == 2
    assert c_pct == 100.0


def test_critical_exceedance_rate(sample_aqi_df):
    # Records with aqi > 100: 160 and 190 -> 2 out of 4 = 50.0%
    rate = critical_exceedance_rate(sample_aqi_df)
    assert rate == 50.0
    assert critical_exceedance_rate(pd.DataFrame()) == 0.0


def test_peak_aqi_record(sample_aqi_df):
    peak = peak_aqi_record(sample_aqi_df)
    assert peak["aqi"] == 190
    assert peak["station"] == "Peenya Industrial Area"
    assert peak["date"] == "2024-01-02"


def test_station_aqi_ranking(sample_aqi_df):
    ranked = station_aqi_ranking(sample_aqi_df, top_n=2)
    assert len(ranked) == 2
    assert ranked.iloc[0]["station"] == "Peenya Industrial Area"
    assert ranked.iloc[0]["avg_aqi"] == 175.0
    assert ranked.iloc[1]["station"] == "BTM Layout"
    assert ranked.iloc[1]["avg_aqi"] == 78.5


def test_pollutant_summary(sample_aqi_df):
    summary = pollutant_summary(sample_aqi_df)
    assert not summary.empty
    assert "PM2.5" in summary["pollutant"].values
    assert "PM10" in summary["pollutant"].values
    pm25_row = summary[summary["pollutant"] == "PM2.5"].iloc[0]
    assert pm25_row["mean_concentration"] == round((40.0 + 80.0 + 45.0 + 95.0) / 4, 2)


def test_zone_aqi_summary(sample_aqi_df):
    zones = zone_aqi_summary(sample_aqi_df)
    assert len(zones) == 2
    assert "West Zone" in zones["zone"].values
    assert "South Zone" in zones["zone"].values


def test_landuse_summary(sample_aqi_df):
    land = landuse_summary(sample_aqi_df)
    assert len(land) == 2
    assert "Industrial Corridor" in land["station_type"].values
    assert "Residential" in land["station_type"].values


def test_aqi_category_distribution(sample_aqi_df):
    cats = aqi_category_distribution(sample_aqi_df)
    assert "Satisfactory" in cats["category"].values
    assert "Moderate" in cats["category"].values
    assert cats[cats["category"] == "Satisfactory"]["count"].iloc[0] == 2
    assert cats[cats["category"] == "Moderate"]["count"].iloc[0] == 2


def test_health_impact_analysis(sample_aqi_df):
    health = health_impact_analysis(sample_aqi_df)
    assert health["available"] is True
    assert health["total_records"] == 4
    assert health["sensitive_risk_count"] == 2  # Moderate days


def test_generate_insights(sample_aqi_df):
    insights = generate_insights(sample_aqi_df)
    assert len(insights) >= 2
    assert all("title" in ins and "description" in ins for ins in insights)
