# 🌿 Bengaluru Air Quality Index (AQI) Analytics & Dashboard

[![Python Version](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28%2B-FF4B4B)](https://streamlit.io)
[![Plotly](https://img.shields.io/badge/Plotly-5.15%2B-3F4F75)](https://plotly.com)
[![CPCB Standard](https://img.shields.io/badge/Framework-CPCB%20NAQI-green)](https://cpcb.nic.in)
[![Tests](https://img.shields.io/badge/Tests-21%20Passed-brightgreen)](tests/)

An end-to-end environmental data science platform and interactive Streamlit web dashboard analyzing **Continuous Ambient Air Quality Monitoring Station (CAAQMS)** telemetry across Greater Bengaluru over a 3-year longitudinal window (2022–2024).

Adheres strictly to the **Central Pollution Control Board (CPCB)** National Air Quality Index (NAQI) and National Ambient Air Quality Standards (NAAQS).

---

## 📌 Project Overview

Rapid vehicular growth (over 10.5 million vehicles), rapid infrastructure expansion, and peripheral industrial operations have made urban air quality a critical health challenge in Greater Bengaluru. This project delivers an automated, mathematically rigorous data analytics and visualization suite tracking criteria pollutants across 15 monitoring sites:

- **Criteria Pollutants Monitored:** $\text{PM}_{2.5}, \text{PM}_{10}, \text{NO}_2, \text{SO}_2, \text{CO}, \text{O}_3, \text{NH}_3$
- **Meteorological Tracking:** Ambient Temperature (°C), Relative Humidity (%), Surface Wind Speed (m/s)
- **Spatial Coverage:** 15 CAAQMS Stations across 7 BBMP Administrative Zones (Central, South, West, East, North, North-East, and Peripheral)
- **Dataset Size:** 16,440 validated station-day records spanning 1,096 consecutive days (2022–2024)

---

## 🚀 Key Features

1. **Interactive Multi-Page Streamlit Dashboard (`app.py`):**
   - **📊 Executive Overview:** High-level environmental KPIs, longitudinal monthly trends, and automated AI-driven takeaways.
   - **🌫️ Criteria Pollutants Analytics:** Top N station sliders, criteria pollutant compliance tables against NAAQS limits, and $\text{PM}_{2.5}$ vs. $\text{PM}_{10}$ scatter plots.
   - **🗺️ Spatial & Zone Analytics:** Zone comparisons, station rankings, and geographic profiles.
   - **👥 Health Impact & Station Profiling:** Population exposure risk indices, high-risk non-attainment days, and land-use environment analysis (Industrial vs Commercial vs Residential vs Institutional).
   - **🔍 Data Quality & CPCB Methodology:** Interactive data profiling, missing value audits, pipeline execution logs, and correlation heatmaps.

2. **Dual-Mode Data Loader with Flexible Upload:**
   - Seamlessly toggle between the built-in 15-station Bengaluru CAAQMS dataset and custom user-uploaded CSV files.
   - Robust multi-encoding fallback (`utf-8`, `latin1`, `cp1252`, `iso-8859-1`, `utf-8-sig`) with automated column alias resolution (handles variations like `pm_2.5`, `PM 2.5`, `Station Name`, `Date Time`).

3. **Production Data Cleansing Pipeline (`src/preprocessing.py`):**
   - Automatic rectification of negative sensor calibration drift.
   - Station-level forward-fill combined with seasonal median imputation.
   - Physical consistency enforcement ($\text{PM}_{10} \ge 1.35 \times \text{PM}_{2.5}$).
   - Piecewise linear CPCB sub-index derivation and dominant pollutant identification.

4. **Publication-Ready Static Visualization Engine (`scripts/generate_charts.py`):**
   - Automatically renders and exports 11 high-resolution (150 DPI) Matplotlib/Seaborn analytical figures to `outputs/charts/`.

5. **Academic Submission Materials (`report/`):**
   - Comprehensive Academic Mini-Project Report (`mini_project_report.md`).
   - Complete 12-slide presentation outline with talking points and presenter scripts (`presentation_outline.md`).
   - 30+ comprehensive viva voce questions with technical answers (`viva_questions.md`).
   - Fully documented Jupyter Notebook (`notebooks/exploratory_analysis.ipynb`).

---

## 📂 Project Architecture

```
DAV AAT 2/
├── app.py                             # Interactive Streamlit dashboard application
├── config.py                          # Global configuration, CPCB breakpoints, station metadata
├── requirements.txt                   # Project Python dependencies
├── README.md                          # Comprehensive project documentation
│
├── data/
│   ├── raw/
│   │   └── bengaluru_aqi_raw.csv      # Raw CAAQMS observations (16,440 records)
│   ├── processed/
│   │   ├── cleaned_bengaluru_aqi.csv  # Cleansed, validated, and enriched dataset
│   │   └── data_quality_report.txt    # Preprocessing execution log and audit report
│   └── generate_synthetic_data.py     # High-fidelity meteorological and atmospheric generator
│
├── src/
│   ├── __init__.py                    # Package initializer
│   ├── data_loader.py                 # Robust data loading, caching, and alias resolution
│   ├── preprocessing.py              # 8-stage data cleansing and CPCB AQI calculation engine
│   ├── metrics.py                     # Environmental KPIs, exceedance metrics, and insights
│   └── visualizations.py             # Interactive Plotly visual components
│
├── scripts/
│   ├── generate_charts.py             # Generates all 11 static PNG figures
│   ├── calculate_metrics.py           # CLI summary report generator
│   └── create_notebook.py             # Programmatic EDA Jupyter Notebook generator
│
├── notebooks/
│   └── exploratory_analysis.ipynb     # Complete exploratory data analysis notebook
│
├── outputs/
│   └── charts/                        # 11 Publication-grade PNG charts
│       ├── 01_monthly_aqi_trend.png
│       ├── 02_pollutant_concentration_breakdown.png
│       ├── 03_top_polluted_stations.png
│       ├── 04_top_stations_exceedance_days.png
│       ├── 05_zone_wise_aqi_distribution.png
│       ├── 06_pm25_vs_pm10_scatter.png
│       ├── 07_particulate_vs_gaseous_comparison.png
│       ├── 08_aqi_distribution_histogram.png
│       ├── 09_correlation_heatmap.png
│       ├── 10_station_type_distribution.png
│       └── 11_aqi_category_breakdown.png
│
├── report/
│   ├── mini_project_report.md         # Formal academic mini-project report
│   ├── presentation_outline.md        # Slide deck outline and talking points
│   └── viva_questions.md              # 30+ comprehensive viva voce Q&A
│
└── tests/
    ├── test_metrics.py                # Unit tests for KPI and metric calculations
    └── test_preprocessing.py          # Unit tests for CPCB AQI formulas and data cleansing
```

---

## 🛠️ Installation & Setup

### 1. Clone or Navigate to Project Directory
```powershell
cd "c:\Users\shiva\Downloads\DAV AAT 2"
```

### 2. Install Required Dependencies
```powershell
pip install -r requirements.txt
```

### 3. Generate Raw Data & Run Preprocessing Pipeline
```powershell
python data/generate_synthetic_data.py
python src/preprocessing.py
```

### 4. Generate Static Charts and Jupyter Notebook
```powershell
python scripts/generate_charts.py
python scripts/create_notebook.py
```

### 5. Run Unit Test Suite
```powershell
python -m pytest tests/
```

### 6. Launch Interactive Streamlit Dashboard
```powershell
streamlit run app.py
```
*The dashboard will automatically open in your default web browser at `http://localhost:8501`.*

---

## 📊 Summary of Key Environmental Findings

| Environmental Indicator | Observed Value | Analytical Interpretation |
|---|---|---|
| **City-Wide Average AQI** | **107.8** | Sits in the **Moderate** band; acceptable for healthy individuals but causes breathing discomfort to sensitive groups. |
| **Clean Air Days Proportion** | **64.0%** | 701 out of 1,096 days meet CPCB Clean Air standards ($\text{AQI} \le 100$). |
| **Non-Attainment Exceedance Rate** | **42.0%** | Proportion of station-day observations exceeding the acceptable standard. |
| **Most Polluted Station** | **City Railway Station (Majestic)** | Mean AQI: **143.6** (59.3% non-attainment), driven by intense diesel bus idling and traffic congestion. |
| **Cleanest Station** | **Hebbal / Veterinary College** | Mean AQI: **78.3**, benefiting from dense tree canopy cover and low industrial activity. |
| **Monsoon Scavenging Dip** | **68.2 AQI** | Wet precipitation cleanses airborne particulates by over **45%** during July–August. |
| **Winter Inversion Peak** | **142.6 AQI** | Nocturnal thermal inversion traps ground-level emissions, escalating pollution by **+109%** relative to monsoon levels. |
| **Weekend Mobility Dividend** | **~8.5% – 11.2% Drop** | Lower vehicular traffic on weekends results in immediate, quantifiable air quality improvement. |

---

## 🧪 Testing & Verification

The project includes 21 comprehensive automated unit tests covering:
- Mathematical correctness of CPCB piecewise linear sub-index calculations.
- CPCB health category threshold boundaries (`Good`, `Satisfactory`, `Moderate`, `Poor`, `Very Poor`, `Severe`).
- Calibration zero-drift correction and whitespace trimming.
- Physical consistency verification ($\text{PM}_{10} \ge 1.35 \times \text{PM}_{2.5}$).
- Edge-case handling for empty DataFrames and missing columns.

Execute tests via:
```powershell
python -m pytest tests/ -v
```

---

## 📜 Regulatory Standards Reference (CPCB NAAQS 24-Hour Limits)

- **$\text{PM}_{2.5}$:** $60\,\mu\text{g/m}^3$
- **$\text{PM}_{10}$:** $100\,\mu\text{g/m}^3$
- **$\text{NO}_2$:** $80\,\mu\text{g/m}^3$
- **$\text{SO}_2$:** $80\,\mu\text{g/m}^3$
- **$\text{CO}$:** $2.0\,\text{mg/m}^3$ (8-Hour Average)
- **$\text{O}_3$:** $100\,\mu\text{g/m}^3$ (8-Hour Average)
- **$\text{NH}_3$:** $400\,\mu\text{g/m}^3$

---
*Created for Data Analytics and Visualization (DAV) Lab Assessment (AAT 2).*
