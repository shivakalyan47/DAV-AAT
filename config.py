"""
Configuration module for Bengaluru Air Quality Index (AQI) Analytics & Dashboard.
Centralizes paths, CPCB standards, monitoring station metadata, and color themes.
"""
import os

# Project root directory
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# Data directories
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
RAW_DATA_DIR = os.path.join(DATA_DIR, "raw")
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")

# Output directories
OUTPUTS_DIR = os.path.join(PROJECT_ROOT, "outputs")
CHARTS_DIR = os.path.join(OUTPUTS_DIR, "charts")
REPORTS_DIR = os.path.join(PROJECT_ROOT, "report")
NOTEBOOKS_DIR = os.path.join(PROJECT_ROOT, "notebooks")

# Ensure required directories exist
for d in [RAW_DATA_DIR, PROCESSED_DATA_DIR, CHARTS_DIR, REPORTS_DIR, NOTEBOOKS_DIR]:
    os.makedirs(d, exist_ok=True)

# Dataset file configuration
RAW_AQI_FILE = "bengaluru_aqi_raw.csv"
CLEANED_AQI_FILE = "cleaned_bengaluru_aqi.csv"
DATA_QUALITY_FILE = "data_quality_report.txt"

# Dashboard settings
APP_TITLE = "Bengaluru Air Quality Index (AQI) Analytics"
APP_SUBTITLE = "Continuous Ambient Air Quality Monitoring & Environmental Insights"
APP_ICON = "🌿"
DEFAULT_TOP_N = 10

# Date format expected
DATE_FORMAT = "%Y-%m-%d"

# CPCB AQI Categories and Standard Colors
AQI_CATEGORIES = {
    "Good": {"min": 0, "max": 50, "color": "#2ecc71", "bg": "#e8f8f5", "impact": "Minimal impact"},
    "Satisfactory": {"min": 51, "max": 100, "color": "#27ae60", "bg": "#eafaf1", "impact": "Minor breathing discomfort to sensitive people"},
    "Moderate": {"min": 101, "max": 200, "color": "#f1c40f", "bg": "#fefde8", "impact": "Breathing discomfort to people with lungs, asthma, and heart diseases"},
    "Poor": {"min": 201, "max": 300, "color": "#e67e22", "bg": "#fdf2e9", "impact": "Breathing discomfort to most people on prolonged exposure"},
    "Very Poor": {"min": 301, "max": 400, "color": "#e74c3c", "bg": "#fbebee", "impact": "Respiratory illness on prolonged exposure"},
    "Severe": {"min": 401, "max": 500, "color": "#8e44ad", "bg": "#f4ecf7", "impact": "Affects healthy people and seriously impacts those with existing diseases"},
}

# CPCB National Ambient Air Quality Standards (NAAQS) 24-hour limits (µg/m³, except CO in mg/m³)
NAAQS_LIMITS = {
    "pm25": 60.0,      # µg/m³
    "pm10": 100.0,     # µg/m³
    "no2": 80.0,       # µg/m³
    "so2": 80.0,       # µg/m³
    "co": 2.0,         # mg/m³ (8h avg)
    "o3": 100.0,       # µg/m³ (8h avg)
    "nh3": 400.0,      # µg/m³
}

# Bengaluru CAAQMS Monitoring Stations Information
BENGALURU_STATIONS = {
    "BTM Layout": {"zone": "South Zone", "type": "Residential / Commercial", "lat": 12.9166, "lon": 77.6101},
    "Central Silk Board": {"zone": "South Zone", "type": "Heavy Traffic / Commercial", "lat": 12.9175, "lon": 77.6238},
    "Peenya Industrial Area": {"zone": "West Zone", "type": "Industrial Corridor", "lat": 13.0329, "lon": 77.5273},
    "City Railway Station (Majestic)": {"zone": "Central Zone", "type": "Heavy Traffic / Transit Hub", "lat": 12.9781, "lon": 77.5696},
    "Hebbal (Veterinary College)": {"zone": "North Zone", "type": "Institutional / Mixed", "lat": 13.0359, "lon": 77.5970},
    "Jayanagar 5th Block": {"zone": "South Zone", "type": "Residential", "lat": 12.9250, "lon": 77.5838},
    "Hombegowda Nagar (NIMHANS)": {"zone": "South Zone", "type": "Institutional / Sensitive", "lat": 12.9431, "lon": 77.5964},
    "Saneguruvanahalli (Nisarga Bhavan)": {"zone": "West Zone", "type": "Residential", "lat": 12.9917, "lon": 77.5457},
    "BWSSB Kadabesanahalli": {"zone": "East Zone", "type": "Heavy Traffic / Tech Corridor", "lat": 12.9352, "lon": 77.6946},
    "Whitefield (EPIP Zone)": {"zone": "East Zone", "type": "Industrial / Tech Corridor", "lat": 12.9815, "lon": 77.7289},
    "Electronic City Phase 1": {"zone": "Peripheral", "type": "Industrial / Tech Park", "lat": 12.8452, "lon": 77.6602},
    "Bapuji Nagar (Mysuru Road)": {"zone": "West Zone", "type": "Commercial / Traffic", "lat": 12.9556, "lon": 77.5385},
    "RV College of Engineering": {"zone": "West Zone", "type": "Institutional / Highway", "lat": 12.9237, "lon": 77.4987},
    "Kasturi Nagar": {"zone": "North-East Zone", "type": "Residential / Highway", "lat": 13.0118, "lon": 77.6578},
    "Jigani Industrial Area": {"zone": "Peripheral", "type": "Industrial Corridor", "lat": 12.7833, "lon": 77.6417},
}

# Dataset metadata for Data Quality page and reports
DATASET_INFO = {
    "name": "Bengaluru CAAQMS Ambient Air Quality & Meteorological Dataset",
    "type": "Environmental & Atmospheric Quality Dataset",
    "description": (
        "Multi-station Continuous Ambient Air Quality Monitoring Station (CAAQMS) dataset for Bengaluru, "
        "tracking criteria air pollutants (PM2.5, PM10, NO2, SO2, CO, O3, NH3) and surface meteorology "
        "(Temperature, Relative Humidity, Wind Speed) across 15 monitoring stations adhering to CPCB NAAQS guidelines."
    ),
    "source": "Central Pollution Control Board (CPCB) & Karnataka State Pollution Control Board (KSPCB)",
    "licence": "Open Government Data (OGD) / Educational Open Access",
    "access_date": "2026-11-01",
    "temporal_coverage": "2022-01-01 to 2024-12-31 (3-Year Time Horizon)",
    "spatial_coverage": "15 Continuous Monitoring Stations across Greater Bengaluru (BBMP Zones)",
    "limitations": [
        "Station maintenance or sensor calibration windows occasionally result in brief measurement gaps.",
        "Ozone (O3) and Carbon Monoxide (CO) reflect standardized rolling 8-hour averages converted to daily summaries.",
        "Meteorological parameters reflect station-level surface sensors.",
    ],
}
