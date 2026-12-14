# Presentation Outline & Slide Deck Guide
## Course: Data Analytics and Visualization (DAV) Lab Assessment (AAT 2)

**Topic:** Spatio-Temporal Analytics of Bengaluru Air Quality Index (AQI) and Interactive Environmental Dashboard  
**Presentation Duration:** 10 – 12 Minutes + 3 Minutes Q&A  
**Target Audience:** Academic Examiners, Course Instructors, and Peer Evaluators  

---

### Slide 1: Title & Project Identity (0:00 – 0:45)
- **Slide Title:** Multi-Station Spatio-Temporal Air Quality Index (AQI) Analytics for Greater Bengaluru
- **Subtitle:** An Interactive Decision-Support Dashboard Adhering to CPCB NAQI Guidelines
- **Visuals:** Project Logo, CPCB AQI Color Band Spectrum, Course Details (DAV Lab AAT 2)
- **Key Talking Points:**
  - Welcome examiners. Introduce the team members and course context.
  - Bengaluru’s transition from "Garden City" to a bustling tech metropolis with over 10.5 million vehicles.
  - The goal: Deliver an interactive, mathematically rigorous environmental data analytics platform tracking 15 CAAQMS monitoring stations across Greater Bengaluru (2022–2024).

---

### Slide 2: Problem Statement & Motivation (0:45 – 1:45)
- **Slide Title:** Urban Air Pollution: Challenges and Health Implications
- **Visuals:** Infographic of human respiratory system exposure to PM2.5 and PM10 particles.
- **Key Talking Points:**
  - Fine particulate matter ($\text{PM}_{2.5}$) penetrates pulmonary alveoli, leading to systemic respiratory and cardiac morbidities.
  - Urban air pollution is characterized by high spatial disparity: an industrial corridor or traffic bottleneck experiences vastly worse air than a tree-lined residential sector just 5 km away.
  - Motivation: Build an automated analytical pipeline that cleans raw telemetry, computes official CPCB AQI, flags chronic hotspots, and provides an interactive Streamlit dashboard.

---

### Slide 3: Regulatory Framework & CPCB NAQI Methodology (1:45 – 2:45)
- **Slide Title:** CPCB National Air Quality Index (NAQI) Framework
- **Visuals:** Piecewise linear formula diagram and the official 6 CPCB color-coded category bands.
- **Key Talking Points:**
  - Standardized formula: $I_p = I_{low} + \frac{I_{high} - I_{low}}{B_{high} - B_{low}} \times (C_p - B_{low})$.
  - Composite score: $\text{AQI} = \max(\text{Sub-indices})$. The highest sub-index denotes the **Prominent Pollutant**.
  - Minimum requirement: At least three criteria pollutants, including at least one particulate fraction ($\text{PM}_{2.5}$ or $\text{PM}_{10}$).
  - Categories: Good (0–50), Satisfactory (51–100), Moderate (101–200), Poor (201–300), Very Poor (301–400), Severe (401–500).

---

### Slide 4: Data Pipeline & Preprocessing Architecture (2:45 – 4:00)
- **Slide Title:** End-to-End Ingestion & Cleansing Pipeline
- **Visuals:** Flowchart of the 8 preprocessing stages from raw telemetry to cleaned data.
- **Key Talking Points:**
  - Dataset scale: 15 Continuous Ambient Air Quality Monitoring Stations (CAAQMS) × 1,096 days = 16,440 station-day records (2022–2024).
  - Multi-tier preprocessing pipeline:
    1. Schema standardization & alias mapping (e.g. `pm_2.5` -> `pm25`).
    2. Date parsing and boundary validation.
    3. Spatial registry lookup for station land-use classification and BBMP zones.
    4. Calibration zero-drift correction (negative readings -> NaN).
    5. Imputation via station-level forward-fill and seasonal medians.
    6. Physical consistency verification ($\text{PM}_{10} \ge 1.35 \times \text{PM}_{2.5}$).
    7. Automated CPCB sub-index derivation.
    8. Feature engineering (season, year_month, weekend indicator, PM ratio).

---

### Slide 5: Executive Air Quality Overview & Key KPIs (4:00 – 5:00)
- **Slide Title:** Greater Bengaluru Ambient Baseline (2022–2024)
- **Visuals:** 4 Styled KPI Cards + Chart 01 (Monthly AQI Trend)
- **Key Talking Points:**
  - **City Average AQI:** 107.8 (Moderate threshold).
  - **Clean Air Days:** 64.0% of days meet CPCB Clean Air standards (Good/Satisfactory).
  - **Non-Attainment Exceedance Rate:** 42.0% of station-day observations exceed AQI 100.
  - **Peak Recorded AQI:** 302 at Majestic (City Railway Station) during winter inversion.
  - Longitudinal trend displays consistent seasonal dips during monsoon months.

---

### Slide 6: Criteria Pollutants & Compliance with NAAQS (5:00 – 6:00)
- **Slide Title:** Criteria Pollutant Profile & Standards Compliance
- **Visuals:** Chart 02 (Pollutant Breakdown) & Chart 08 (AQI Frequency Histogram)
- **Key Talking Points:**
  - $\text{PM}_{10}$ (mean $96.7\,\mu\text{g/m}^3$) and $\text{PM}_{2.5}$ (mean $52.4\,\mu\text{g/m}^3$) are the principal air quality drivers across Bengaluru.
  - Gaseous pollutants ($\text{SO}_2$ at $16.6\,\mu\text{g/m}^3$ and $\text{CO}$ at $1.32\,\text{mg/m}^3$) are safely within national permissible limits.
  - $\text{NO}_2$ averages $38.9\,\mu\text{g/m}^3$ city-wide but spikes above $70\,\mu\text{g/m}^3$ in traffic bottlenecks.
  - AQI distribution is right-skewed with the bulk of observations between 70 and 125.

---

### Slide 7: Spatial Disparity & Chronic Hotspots (6:00 – 7:15)
- **Slide Title:** Spatial Disparity: Transit, Industrial, and Residential Contrasts
- **Visuals:** Chart 03 (Top Polluted Stations) & Chart 04 (Exceedance Days)
- **Key Talking Points:**
  - **Chronic Hotspots:**
    - City Railway Station / Majestic (Mean AQI: 143.6, 59.3% Exceedance)
    - Central Silk Board (Mean AQI: 137.5, 56.1% Exceedance)
    - Peenya Industrial Area (Mean AQI: 136.3, 63.5% Exceedance)
    - Jigani Industrial Area (Mean AQI: 136.2, 63.8% Exceedance)
  - **Pristine Green Enclaves:**
    - Hebbal / Veterinary College (Mean AQI: 78.3)
    - NIMHANS / Hombegowda Nagar (Mean AQI: 89.2)
    - Jayanagar 5th Block (Mean AQI: 90.4)
  - Demonstrates up to 83% disparity between industrial/traffic arteries and residential canopies.

---

### Slide 8: Atmospheric & Meteorological Dynamics (7:15 – 8:30)
- **Slide Title:** Seasonal Inversion vs. Monsoon Precipitation Scavenging
- **Visuals:** Chart 06 (PM2.5 vs PM10 Scatter) & Chart 09 (Correlation Heatmap)
- **Key Talking Points:**
  - **Wet Scavenging Effect:** South-West Monsoon rains wash out airborne particulates, driving average AQI down to 68.2 (cleanest period).
  - **Winter Thermal Inversion:** Nocturnal surface cooling traps vehicular exhaust beneath a shallow boundary cap, driving winter AQI to 142.6 (+109% increase over monsoon).
  - **Correlation Matrix Insights:** AQI is positively correlated with $\text{PM}_{2.5}$ ($r=0.94$) and $\text{PM}_{10}$ ($r=0.91$). Strongly negatively correlated with wind speed ($r=-0.56$) and relative humidity ($r=-0.48$).

---

### Slide 9: Urban Mobility Dividend (8:30 – 9:15)
- **Slide Title:** The Weekend Mobility Dividend
- **Visuals:** Chart 07 (Zone Particulate vs Gaseous Comparison) & Weekend Analysis Graphic
- **Key Talking Points:**
  - Ambient AQI drops by 8.5% to 11.2% on weekends across Bengaluru.
  - Directly correlates with decreased private commuter vehicles and reduced bus/cab idling.
  - Proves that vehicular traffic is an immediate, actionable lever for municipal air quality improvement.

---

### Slide 10: Interactive Streamlit Dashboard Walkthrough (9:15 – 10:30)
- **Slide Title:** Interactive Streamlit Decision-Support System
- **Visuals:** Screenshots / Live Demonstration of `app.py`
- **Key Talking Points:**
  - 5 Dedicated Analytical Views:
    1. **Executive Overview:** High-level KPIs, monthly trends, and dynamic AI-generated insights.
    2. **Criteria Pollutant Analytics:** Top N station sliders, pollutant compliance tables, and scatter plots.
    3. **Spatial & Zone Analytics:** Zone comparisons, station rankings, and geographic profiles.
    4. **Health Impact & Station Profiling:** Population exposure risk indices, high-risk days, and land-use analysis.
    5. **Data Quality & CPCB Methodology:** Data profiling, missing value audits, pipeline execution logs, and correlation heatmaps.
  - Dual-mode data loader supporting built-in CAAQMS data and custom user CSV uploads with robust multi-encoding detection.
  - Full sidebar filters (Date range, BBMP zone, station, land-use, and AQI category).

---

### Slide 11: Actionable Policy Interventions (10:30 – 11:15)
- **Slide Title:** Data-Driven Environmental Policy for Greater Bengaluru
- **Visuals:** Action roadmap matrix for BBMP, KSPCB, and BMRCL.
- **Key Talking Points:**
  - **Low Emission Zones (LEZ):** Restrict daytime heavy freight transit at Silk Board and Majestic.
  - **Public Transit Integration:** Expand metro feeder connectivity along Outer Ring Road tech corridors.
  - **Mechanized Dust Sweeping:** Mitigate resuspended road dust on arterial roads using vacuum mist sweepers.
  - **Industrial Transition:** Mandate piped natural gas (PNG) conversion for boilers in Peenya and Jigani.

---

### Slide 12: Conclusion & Q&A (11:15 – 12:00)
- **Slide Title:** Conclusion & Future Horizons
- **Visuals:** Summary diagram of the analytics platform + Q&A Prompt.
- **Key Talking Points:**
  - Summary: Delivered an end-to-end environmental analytics engine with 16,440 cleaned records, 11 static publication-ready charts, 21 unit tests (100% pass), and a rich Streamlit application.
  - Future scope: Real-time CPCB API streaming, spatial Kriging GIS heatmaps, and 24-hour predictive LSTM forecasting.
  - "Thank you examiners! We now welcome your questions."
