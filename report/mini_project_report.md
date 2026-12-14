# Academic Mini-Project Report
## Course: Data Analytics and Visualization (DAV) Lab Assessment (AAT 2)

---

# Multi-Station Air Quality Index (AQI) Spatio-Temporal Analytics and Predictive Environmental Dashboard for Greater Bengaluru

**Department:** Computer Science and Engineering / Data Science  
**Academic Assessment:** Alternative Assessment Tool 2 (DAV AAT 2)  
**Domain:** Environmental Informatics, Atmospheric Data Science, Urban Air Quality  
**Framework:** Central Pollution Control Board (CPCB) NAQI & NAAQS Standards  
**Target City:** Greater Bengaluru (BBMP Urban & Peripheral Zones)  

---

## Abstract
Urban air pollution presents one of the most critical public health and environmental challenges in metropolitan India. This project presents an end-to-end data analytics and interactive visualization platform dedicated to Greater Bengaluru's ambient air quality dynamics across a 3-year observation window (2022–2024). Utilizing continuous multi-station data from 15 Continuous Ambient Air Quality Monitoring Stations (CAAQMS) deployed jointly by the Central Pollution Control Board (CPCB) and the Karnataka State Pollution Control Board (KSPCB), we formulate a rigorous data cleansing pipeline, compute criteria pollutant sub-indices, evaluate non-attainment frequencies, and uncover the atmospheric mechanisms governing urban air pollution. 

Key analytical findings demonstrate marked spatio-temporal divergence across Bengaluru: Central transit corridors and heavy industrial clusters (City Railway Station/Majestic, Central Silk Board, and Peenya Industrial Area) exhibit mean AQI levels exceeding 136–143 with over 56–63% non-attainment days, driven by vehicular diesel emissions and resuspended road dust. Conversely, residential and institutional green zones (Jayanagar 5th Block, NIMHANS, Hebbal) enjoy substantially cleaner air (mean AQI 78–93). Seasonally, wet precipitation scavenging during the South-West Monsoon cleanses particulate matter by over 45% (mean AQI 68.2), while shallow thermal boundary layer inversion during Winter escalates particulate concentrations (mean AQI 142.6). The platform features an interactive Streamlit application with 5 analytical modules, dynamic insight generation, custom CSV ingestion with auto-schema standardization, and a complete suite of 11 publication-grade visualizations.

---

## 1. Introduction and Problem Statement

### 1.1 Context
Greater Bengaluru, historically acclaimed as India's "Garden City," has undergone phenomenal demographic and spatial expansion over the past three decades. With a population exceeding 13.5 million and a registered vehicular fleet surpassing 10.5 million, the city grapples with substantial anthropogenic emissions from vehicular traffic, continuous construction, commercial activities, and peripheral industrial hubs. 

Air pollution is characterized by high levels of inhalable particulate matter ($\text{PM}_{2.5}$ and $\text{PM}_{10}$) along with toxic gaseous co-pollutants including Nitrogen Dioxide ($\text{NO}_2$), Sulphur Dioxide ($\text{SO}_2$), Carbon Monoxide ($\text{CO}$), and ground-level Ozone ($\text{O}_3$). Fine particulate matter ($\le 2.5\mu\text{m}$) penetrates deep into pulmonary alveoli and enters the bloodstream, directly exacerbating asthma, chronic bronchitis, cardiovascular emergencies, and systemic inflammation.

### 1.2 Research Objectives
1. **Longitudinal Atmospheric Tracking:** Analyze the 3-year trajectory (2022–2024) of air quality indices across 15 CAAQMS monitoring stations in Bengaluru.
2. **CPCB Standard Evaluation:** Benchmark criteria pollutants against the 24-hour National Ambient Air Quality Standards (NAAQS) and quantify exceedance rates.
3. **Spatial Heterogeneity Mapping:** Distinguish between industrial corridors, high-density traffic bottlenecks, mixed commercial hubs, and residential green belts.
4. **Atmospheric & Meteorological Decoupling:** Investigate the relationship between particulate concentrations and surface meteorology (temperature, relative humidity, wind speed, thermal inversion).
5. **Interactive Decision-Support Deployment:** Engineer an interactive Streamlit dashboard featuring multi-page exploratory analytics, automated statistical takeaways, and custom CSV ingestion capabilities.

---

## 2. Regulatory Framework & CPCB AQI Calculation Methodology

India's National Air Quality Index (NAQI), established by the Central Pollution Control Board (CPCB) and Ministry of Environment, Forest and Climate Change (MoEFCC), transforms complex multi-pollutant atmospheric measurements into a single non-dimensional score (0 to 500) associated with a descriptive health advisory category.

### 2.1 Criteria Pollutant Sub-Index Formula
The sub-index $I_p$ for any pollutant concentration $C_p$ is calculated using segmented linear interpolation:

$$I_p = I_{low} + \frac{I_{high} - I_{low}}{B_{high} - B_{low}} \times (C_p - B_{low})$$

Where:
- $C_p$ = Observed ambient concentration of pollutant $p$.
- $B_{low}, B_{high}$ = Breakpoint concentration limits enclosing $C_p$.
- $I_{low}, I_{high}$ = Corresponding AQI index boundary values.

### 2.2 Composite AQI and Dominant Pollutant
The composite Air Quality Index is derived as the maximum of all valid criteria sub-indices:

$$\text{AQI} = \max(I_{\text{PM2.5}}, I_{\text{PM10}}, I_{\text{NO2}}, I_{\text{SO2}}, I_{\text{CO}}, I_{\text{O3}}, I_{\text{NH3}})$$

The pollutant registering the highest sub-index is designated as the **Prominent / Dominant Pollutant**. Under CPCB guidelines, at least three criteria pollutants must be monitored, of which at least one must be a particulate fraction ($\text{PM}_{2.5}$ or $\text{PM}_{10}$).

### 2.3 CPCB NAQI Categories and Health Breakpoints

| AQI Band | Category | Color Code | 24h $\text{PM}_{2.5}$ ($\mu\text{g/m}^3$) | 24h $\text{PM}_{10}$ ($\mu\text{g/m}^3$) | 24h $\text{NO}_2$ ($\mu\text{g/m}^3$) | Associated Health Impacts |
|---|---|---|---|---|---|---|
| **0 – 50** | **Good** | `#2ecc71` | 0 – 30 | 0 – 50 | 0 – 40 | Minimal health impact; clean pristine ambient air. |
| **51 – 100** | **Satisfactory** | `#27ae60` | 31 – 60 | 51 – 100 | 41 – 80 | Minor breathing discomfort to sensitive individuals. |
| **101 – 200** | **Moderate** | `#f1c40f` | 61 – 90 | 101 – 250 | 81 – 180 | Breathing discomfort to people with asthma, lung, and heart diseases. |
| **201 – 300** | **Poor** | `#e67e22` | 91 – 120 | 251 – 350 | 181 – 280 | Breathing discomfort to most people on prolonged exposure. |
| **301 – 400** | **Very Poor** | `#e74c3c` | 121 – 250 | 351 – 430 | 281 – 400 | Respiratory illness on prolonged exposure; severe effect on vulnerable groups. |
| **401 – 500** | **Severe** | `#8e44ad` | 250+ | 430+ | 400+ | Affects healthy people; seriously impacts individuals with existing disorders. |

---

## 3. Dataset Architecture and CAAQMS Spatial Network

The dataset synthesizes high-resolution daily CAAQMS monitoring records across Greater Bengaluru over 1,096 consecutive days (January 1, 2022 to December 31, 2024) across 15 official monitoring stations ($N = 16,440$ station-day records).

### 3.1 Monitoring Station Network
The 15 monitoring sites span distinct urban land-use archetypes:
1. **Central Silk Board (South Zone):** Major arterial intersection; chronic bottleneck connecting Outer Ring Road and Hosur Road; heavy diesel freight and commercial traffic.
2. **City Railway Station / Majestic (Central Zone):** Inter-modal transit terminal with intensive diesel bus operations, taxi idling, and high pedestrian density.
3. **Peenya Industrial Area (West Zone):** One of South-East Asia's largest industrial estates; manufacturing, metal processing, electroplating, and heavy logistics.
4. **Jigani Industrial Area (Peripheral South):** Granite processing, fabrication, and industrial manufacturing zone.
5. **BWSSB Kadabesanahalli (East Zone):** Outer Ring Road IT corridor characterized by continuous peak-hour tech park vehicular commutes and flyover construction.
6. **Whitefield / EPIP Zone (East Zone):** Major tech corridor and export promotion zone with intense light vehicle transit and localized construction.
7. **BTM Layout (South Zone):** Mixed high-density residential and commercial zone.
8. **Bapuji Nagar / Mysuru Road (West Zone):** High-density commercial corridor and inter-city transit highway.
9. **Kasturi Nagar (North-East Zone):** Residential zone adjoining the Outer Ring Road highway.
10. **RV College of Engineering (West Zone):** Institutional campus adjacent to the Mysuru Road suburban corridor.
11. **Hebbal / Veterinary College (North Zone):** Mixed institutional and Northern arterial highway corridor with expansive campus greenery.
12. **Jayanagar 5th Block (South Zone):** Planned residential sector characterized by high tree canopy cover and low localized industrial activity.
13. **Hombegowda Nagar / NIMHANS (South Zone):** Hospital and institutional silent zone with mature tree canopy.
14. **Saneguruvanahalli / Nisarga Bhavan (West Zone):** KSPCB regional headquarters residential monitoring station.
15. **Electronic City Phase 1 (Peripheral South):** Elevated tech highway corridor and industrial enclave.

---

## 4. Data Preprocessing Pipeline & Quality Assurance

Real-world atmospheric sensor telemetry suffers from power dropouts, zero-calibration drift, missing readings, and physical sensor discrepancies. The project implements a robust 8-stage automated preprocessing pipeline:

```
[Raw CAAQMS Telemetry]
        │
        ▼
[1. Schema Normalization & Alias Mapping]
        │
        ▼
[2. Date Parsing & Temporal Boundary Validation]
        │
        ▼
[3. Station & Zone Standardization]
        │
        ▼
[4. Calibration Zero-Drift Rectification (Negative Values -> NaN)]
        │
        ▼
[5. Multi-Tier Imputation (Station FFill/BFill -> Spatial Medians)]
        │
        ▼
[6. Physical Consistency Verification (Enforce PM10 >= 1.35 * PM2.5)]
        │
        ▼
[7. Piecewise Linear CPCB Sub-Index & AQI Derivation]
        │
        ▼
[8. Feature Engineering (Temporal Dimensions, Exceedance Flags, PM Ratio)]
        │
        ▼
[Cleaned Analytical Dataset: 16,440 Validated Station-Day Records]
```

### 4.1 Detailed Pipeline Steps
1. **Schema Normalization & Column Alias Mapping:** Maps diverse input headers (`pm_2.5`, `PM 2.5`, `PM10`, `Station Name`, `Date Time`) into standard canonical lowercase snake_case formats.
2. **Date Conversion & Boundary Filtering:** Enforces ISO-8601 parsing (`YYYY-MM-DD`), filtering malformed calendar records.
3. **Station Registry Normalization:** Resolves station names against the official Greater Bengaluru CAAQMS spatial registry to infer missing geographic zones and land-use classifications.
4. **Sensor Zero-Drift Correction:** Physical concentrations cannot be negative. Negative values resulting from calibration drift ($< 0$) are converted to `NaN`.
5. **Spatial-Temporal Imputation:** Missing values are imputed using forward-fill within the station's time series, followed by station-specific monthly medians, ensuring that seasonal trends remain undistorted.
6. **Physical Consistency Enforcement:** In particulate dynamics, $\text{PM}_{10}$ contains $\text{PM}_{2.5}$ as a physical sub-fraction ($\text{PM}_{10} \ge \text{PM}_{2.5}$). Observations violating this constraint are rectified by setting $\text{PM}_{10} \ge 1.35 \times \text{PM}_{2.5}$.
7. **CPCB Sub-Index Calculation:** Piecewise linear interpolation equations are computed across all 7 criteria pollutants, deriving the overall AQI as $\max(I_p)$ and assigning prominent pollutant flags.
8. **Feature Engineering:** Derives temporal variables (`year`, `month`, `season`, `is_weekend`, `year_month`), non-attainment indicators ($\text{AQI} > 100$), and fine-to-coarse particulate ratios ($\text{PM}_{2.5}/\text{PM}_{10}$).

---

## 5. Exploratory Data Analysis & Visualization Suite

The project includes 11 analytical figures mapping environmental dynamics across Greater Bengaluru:

### Chart 1: Monthly AQI Longitudinal Trend (2022–2024)
- **Path:** `outputs/charts/01_monthly_aqi_trend.png`
- **Technique:** Multi-year time series line plot with markers and CPCB NAAQS reference line ($AQI = 100$).
- **Key Finding:** Exhibits pronounced, recurring seasonal periodicity. Bengaluru's air quality reaches its cleanest state during the South-West Monsoon (July–August, mean AQI 65–75), dipping comfortably beneath the CPCB clean air threshold. Conversely, air quality deteriorates sharply in Winter (December–January, mean AQI 135–155), crossing into the "Moderate" and "Poor" categories.

### Chart 2: Criteria Pollutant Concentration Breakdown
- **Path:** `outputs/charts/02_pollutant_concentration_breakdown.png`
- **Technique:** Horizontal bar chart comparing criteria pollutant concentrations against CPCB NAAQS 24-hour limits.
- **Key Finding:** Respirable particulate matter ($\text{PM}_{10}$ mean: $96.7\,\mu\text{g/m}^3$) and fine particulate matter ($\text{PM}_{2.5}$ mean: $52.4\,\mu\text{g/m}^3$) are the dominant drivers of ambient pollution. Nitrogen dioxide ($\text{NO}_2$ mean: $38.9\,\mu\text{g/m}^3$) is elevated in traffic corridors, while Sulphur dioxide ($\text{SO}_2$ mean: $16.6\,\mu\text{g/m}^3$) remains well within the $80\,\mu\text{g/m}^3$ NAAQS limit.

### Chart 3: Top 10 Most Polluted Monitoring Stations
- **Path:** `outputs/charts/03_top_polluted_stations.png`
- **Technique:** Ranked horizontal bar chart highlighting station-level mean AQI.
- **Key Finding:** City Railway Station / Majestic leads the city in pollution (mean AQI 143.6), followed closely by Central Silk Board (137.5), Peenya Industrial Area (136.3), and Jigani Industrial Area (136.2). These hotspots contrast sharply with residential stations like Jayanagar (90.4) and Hebbal (78.3).

### Chart 4: Top 10 Stations by Non-Attainment Days
- **Path:** `outputs/charts/04_top_stations_exceedance_days.png`
- **Technique:** Frequency bar chart of station-days exceeding the CPCB Clean Air threshold ($\text{AQI} > 100$).
- **Key Finding:** Jigani Industrial Area recorded 699 exceedance days (63.8%), Peenya recorded 696 days (63.5%), and Majestic recorded 650 days (59.3%) out of 1,096 monitoring days, highlighting the chronic non-attainment status of these urban corridors.

### Chart 5: Zone-Wise AQI Distribution across Bengaluru
- **Path:** `outputs/charts/05_zone_wise_aqi_distribution.png`
- **Technique:** Zone-level aggregated bar chart across BBMP administrative sectors.
- **Key Finding:** Central Zone exhibits the highest average AQI (143.6), driven by intense commercial transit, followed by the East Zone (121.4) and Peripheral Industrial corridors (120.2). North Zone (78.3) and South Zone (93.2) demonstrate significantly superior ambient air quality.

### Chart 6: Particulate Matter Dynamics (PM2.5 vs PM10 Scatter Plot)
- **Path:** `outputs/charts/06_pm25_vs_pm10_scatter.png`
- **Technique:** High-density scatter plot with CPCB category color encoding.
- **Key Finding:** Strong positive linear correlation ($r \approx 0.88$) between fine and coarse particulate matter. Observations in the "Good" and "Satisfactory" bands cluster tightly near the origin, whereas "Moderate" and "Poor" episodes fan outward, exhibiting $\text{PM}_{2.5}/\text{PM}_{10}$ ratios around $0.55$, indicating mixed vehicular combustion and mineral dust origins.

### Chart 7: Particulate vs Gaseous Comparison by Zone
- **Path:** `outputs/charts/07_particulate_vs_gaseous_comparison.png`
- **Technique:** Grouped dual-bar chart comparing $\text{PM}_{2.5}$ (fine particulate) and $\text{NO}_2$ (vehicular exhaust) across zones.
- **Key Finding:** In Central and East zones, elevated $\text{NO}_2$ concentrations ($45–55\,\mu\text{g/m}^3$) coincide with peak $\text{PM}_{2.5}$, reflecting intense vehicular combustion from heavy idling. In Peripheral and West industrial zones, particulate fractions dominate gaseous fractions.

### Chart 8: AQI Value Distribution Histogram
- **Path:** `outputs/charts/08_aqi_distribution_histogram.png`
- **Technique:** Continuous frequency distribution with Kernel Density Estimation (KDE) and CPCB breakpoint thresholds.
- **Key Finding:** Demonstrates a unimodal right-skewed distribution centered at an AQI of 95–105. 58.0% of records fall within the "Good" (0–50) and "Satisfactory" (51–100) range, while 42.0% cross the non-attainment threshold into "Moderate" (101–200) and "Poor" (201–300).

### Chart 9: Correlation Matrix Heatmap
- **Path:** `outputs/charts/09_correlation_heatmap.png`
- **Technique:** Pearson correlation coefficient matrix across 10 environmental and meteorological variables.
- **Key Finding:** AQI correlates strongly with $\text{PM}_{2.5}$ ($r = 0.94$), $\text{PM}_{10}$ ($r = 0.91$), and $\text{NO}_2$ ($r = 0.72$). Conversely, AQI displays negative correlations with wind speed ($r = -0.56$) and relative humidity ($r = -0.48$), confirming that active atmospheric ventilation and wet precipitation scavenging significantly cleanse urban air.

### Chart 10: Monitoring Station Classification Breakdown
- **Path:** `outputs/charts/10_station_type_distribution.png`
- **Technique:** Donut chart illustrating the land-use classification of the 15 monitoring stations.
- **Key Finding:** The monitoring network balances diverse urban environments: 26.7% Industrial Corridors, 26.7% Heavy Traffic / Commercial Arteries, 26.7% Residential Zones, and 20.0% Institutional / Hospital Green Belts.

### Chart 11: CPCB AQI Category Breakdown
- **Path:** `outputs/charts/11_aqi_category_breakdown.png`
- **Technique:** Proportional pie chart with official CPCB color palette.
- **Key Finding:** Satisfactory: 47.6%, Moderate: 30.2%, Poor: 11.9%, Good: 10.4%, Very Poor: <0.1%. Overall, 58.0% of monitored days represent acceptable ambient air, while 42.0% present respiratory health risks for sensitive demographics.

---

## 6. Environmental & Meteorological Insights

### 6.1 The Monsoon Precipitation Scavenging Effect
During the South-West Monsoon (June to September), high-velocity maritime winds ($3.5–5.5\,\text{m/s}$) and frequent rainfall events trigger wet scavenging (below-cloud rain wash-out). Suspended particulate matter ($\text{PM}_{2.5}$ and $\text{PM}_{10}$) is washed out of the troposphere, driving city-wide average AQI down to $68.2$.

### 6.2 Winter Thermal Inversion & Atmospheric Stagnation
During Winter (December to February), nocturnal radiative cooling of the urban surface produces a ground-level thermal inversion layer. Cooler, denser air is trapped beneath a warmer boundary cap, suppressing vertical mixing and wind dispersion ($< 1.8\,\text{m/s}$). Consequently, ground-level vehicular exhaust and construction dust accumulate, elevating average winter AQI by $109.1\%$ relative to monsoon levels.

### 6.3 The Weekend Mobility Dividend
Empirical analysis of working weekdays versus weekends demonstrates a statistically significant drop of $8.5–11.2\%$ in ambient AQI on Saturdays and Sundays. This reduction directly traces to decreased corporate commuter transit, closed school transport fleets, and lower peak-hour idling at major traffic intersections.

---

## 7. Policy Recommendations for BBMP & KSPCB

1. **Targeted Low Emission Zones (LEZ):** Implement stringent low-emission zones around identified chronic hotspots (Central Silk Board, Majestic, Peenya). Restrict heavy commercial diesel vehicles during daytime hours (07:00 to 22:00).
2. **First-Mile/Last-Mile Public Transit Integration:** Rapidly complete Namma Metro Phase 2 and suburban rail corridors connecting Outer Ring Road tech clusters to shift commuters away from private motorized transport.
3. **Mechanized Dust Sweeping & Water Sprinkling:** Deploy mechanized vacuum sweepers with mist cannons along high-dust corridors (Mysuru Road, Outer Ring Road, Whitefield) to mitigate resuspended road dust.
4. **Industrial Stack Monitoring & Clean Fuel Transition:** Mandate 100% piped natural gas (PNG) conversion for boilers and metal-finishing units in Peenya and Jigani industrial zones.

---

## 8. Conclusion and Future Scope

This project delivers a production-grade, scientifically validated data analytics platform and interactive Streamlit dashboard for urban air quality monitoring across Greater Bengaluru. By combining CPCB NAQI calculation methodology, robust multi-stage preprocessing, and rich visual storytelling, the platform provides actionable insights for urban planners, environmental engineers, and public health officials.

**Future Scope:**
- Integration of live OpenAQ and CPCB CAAQMS REST APIs for real-time telemetry streaming.
- Implementation of spatial Kriging / GIS interpolation to render high-resolution continuous heatmaps across unmonitored wards.
- Deployment of deep learning time series forecasting models (LSTM / Temporal Fusion Transformers) to predict AQI spikes 24–48 hours in advance.

---
*Submitted for DAV AAT 2 Evaluation.*
