# Comprehensive Viva Voce Questions & Answers
## Course: Data Analytics and Visualization (DAV) Lab Assessment (AAT 2)
### Subject: Bengaluru Air Quality Index (AQI) Analytics & Dashboard

---

## Section 1: Environmental Domain & CPCB NAQI Methodology

### Q1: What is the Air Quality Index (AQI), and why is it preferred over reporting raw pollutant concentrations?
**Answer:**  
The Air Quality Index (AQI) is a non-dimensional, standardized metric established by environmental regulatory bodies (such as the Central Pollution Control Board - CPCB in India) that translates complex atmospheric concentrations of multiple airborne pollutants into a single number between 0 and 500.  
Raw concentrations are difficult for the public, municipal authorities, and healthcare providers to interpret simultaneously because different pollutants have vastly differing units (e.g. $\mu\text{g/m}^3$ for particulate matter vs $\text{mg/m}^3$ for $\text{CO}$), toxicity thresholds, and exposure timelines (24-hour vs 8-hour averages). AQI standardizes these parameters onto a uniform scale associated with explicit color-coded health risk advisories.

---

### Q2: How is the CPCB National Air Quality Index (NAQI) mathematically calculated?
**Answer:**  
CPCB uses a segmented linear interpolation formula to compute an individual sub-index $I_p$ for each monitored criteria pollutant $p$:

$$I_p = I_{low} + \frac{I_{high} - I_{low}}{B_{high} - B_{low}} \times (C_p - B_{low})$$

Where:
- $C_p$ is the observed concentration of pollutant $p$.
- $B_{low}$ and $B_{high}$ are the lower and upper concentration breakpoints of the category containing $C_p$.
- $I_{low}$ and $I_{high}$ are the corresponding index boundaries for that specific AQI band (e.g. 51 to 100 for "Satisfactory").

The overall composite AQI is then defined as the maximum of all valid sub-indices:
$$\text{AQI} = \max(I_{\text{PM2.5}}, I_{\text{PM10}}, I_{\text{NO2}}, I_{\text{SO2}}, I_{\text{CO}}, I_{\text{O3}}, I_{\text{NH3}})$$

The pollutant registering the highest sub-index is designated as the **Prominent / Dominant Pollutant**.

---

### Q3: What are the minimum data requirements set by CPCB for calculating a valid daily AQI?
**Answer:**  
According to official CPCB guidelines:
1. At least **three criteria pollutants** must be monitored and available.
2. At least one of the monitored pollutants **must be a particulate matter fraction**, specifically either $\text{PM}_{2.5}$ or $\text{PM}_{10}$.  
If only gaseous pollutants are available, an official composite AQI cannot be reported because particulate matter represents the primary health hazard in Indian urban centers.

---

### Q4: What is the physical and health difference between $\text{PM}_{2.5}$ and $\text{PM}_{10}$?
**Answer:**  
- **$\text{PM}_{10}$ (Coarse / Respirable Suspended Particulate Matter):** Particles with aerodynamic diameter $\le 10\,\mu\text{m}$. They originate primarily from mechanical processes such as road dust resuspension, construction activity, soil erosion, and agricultural operations. They penetrate into the upper respiratory tract (nasopharynx and trachea).
- **$\text{PM}_{2.5}$ (Fine Particulate Matter):** Particles with aerodynamic diameter $\le 2.5\,\mu\text{m}$ (approximately 1/30th the diameter of a human hair). They are produced primarily by combustion processes (diesel/petrol vehicle exhaust, biomass burning, coal-fired industrial boilers) and secondary atmospheric chemical reactions (aerosol precursors). Because of their microscopic size, they penetrate deep into the pulmonary alveoli and cross into the cardiovascular bloodstream, causing severe cardiopulmonary disease and systemic inflammation.

---

### Q5: What are the 6 CPCB NAQI categories and their respective AQI numerical ranges?
**Answer:**  
1. **Good (0 – 50):** Minimal impact on human health; clean air.
2. **Satisfactory (51 – 100):** Minor breathing discomfort to sensitive individuals.
3. **Moderate (101 – 200):** Breathing discomfort to people with asthma, lung, and heart diseases.
4. **Poor (201 – 300):** Breathing discomfort to most people upon prolonged exposure.
5. **Very Poor (301 – 400):** Respiratory illness upon prolonged exposure; severe effect on vulnerable groups.
6. **Severe (401 – 500):** Affects healthy individuals and severely impacts those with existing medical conditions.

---

## Section 2: Data Preprocessing & Cleansing

### Q6: What were the major data quality issues present in the raw CAAQMS dataset, and how did your pipeline address them?
**Answer:**  
The raw dataset exhibited four primary data quality challenges:
1. **Header Inconsistencies & Aliases:** Column names varied (`PM 2.5`, `pm_25`, `Station Name`, `Date Time`). We resolved this using a canonical dictionary mapping and string normalization function (`map_column_aliases`).
2. **Negative Concentration Drift:** Zero-calibration drift in automated optical and electrochemical sensors caused occasional negative values (e.g. $-9.99$). Since physical mass concentration cannot be negative, we converted all negative values to `NaN`.
3. **Missing Sensor Telemetry:** Sensor maintenance or power dropouts caused missing observations (~1.2% missingness). We applied station-level forward-filling followed by spatial monthly medians to preserve seasonal trends without introducing flatline bias.
4. **Physical Inconsistency ($\text{PM}_{10} < \text{PM}_{2.5}$):** Because fine particulate matter ($\text{PM}_{2.5}$) is physically a subset of coarse particulate matter ($\text{PM}_{10}$), any observation where $\text{PM}_{10} < \text{PM}_{2.5}$ represents a sensor calibration failure. We enforced the physical constraint by setting $\text{PM}_{10} \ge 1.35 \times \text{PM}_{2.5}$.

---

### Q7: Why did you use forward-fill combined with station-specific monthly medians for imputation instead of a simple global mean?
**Answer:**  
Air quality data exhibits strong temporal autocorrelation (today's air quality is strongly dependent on yesterday's atmospheric conditions) and distinct spatial and seasonal variance.  
Using a global mean would:
1. Flatten seasonal spikes (e.g., imputing a low monsoon average during a high winter inversion episode).
2. Erase spatial disparity (e.g., imputing a residential city average into an industrial cluster like Peenya).  
Forward-fill preserves short-term atmospheric persistence, while station-level monthly medians ensure that the imputed value respects both the local land-use baseline and the seasonal climate.

---

### Q8: How does your application ensure robust CSV uploads across diverse operating systems and software encodings?
**Answer:**  
User-uploaded CSV files frequently fail in Python due to encoding mismatches (e.g., files exported from Windows Excel often use `latin1` or `cp1252`, while web exports use `utf-8` or `utf-8-sig`).  
Our `read_csv_robust()` function attempts sequential decoding across a priority list: `utf-8` -> `latin1` -> `cp1252` -> `iso-8859-1` -> `utf-8-sig`. If single-column malformed delimitations occur, it automatically engages Python's `sep=None` sniffer engine. As a final fail-safe, it uses `latin1`, which is guaranteed to decode any byte sequence without throwing `UnicodeDecodeError`.

---

## Section 3: Exploratory Data Analysis & Atmospheric Science

### Q9: Why is Bengaluru's air quality significantly cleaner during the Monsoon (June–September) than in Winter (December–January)?
**Answer:**  
This dramatic seasonal swing is governed by two meteorological mechanisms:
1. **Monsoon Wet Scavenging (Rain Washout):** High cumulative rainfall and continuous precipitation wash suspended particulate matter ($\text{PM}_{2.5}$ and $\text{PM}_{10}$) out of the lower troposphere through droplet coalescence. Furthermore, high maritime wind velocities ($3.5–5.5\,\text{m/s}$) enhance horizontal and vertical atmospheric dispersion.
2. **Winter Thermal Inversion & Low Boundary Layer:** During clear winter nights, rapid radiative cooling of the ground surface cools the adjoining air faster than the overlying air, creating a temperature inversion layer. This acts as a lid trapping ground-level vehicular and industrial emissions within a shallow boundary layer ($< 300\,\text{m}$). Coupled with calm surface winds ($< 1.8\,\text{m/s}$), pollutants cannot disperse, escalating winter AQI by over 100%.

---

### Q10: Which stations in Bengaluru are the most polluted, and what are the underlying spatial drivers?
**Answer:**  
The most polluted stations identified by our analysis are:
1. **City Railway Station / Majestic (Mean AQI: 143.6):** High-density inter-modal transit junction dominated by thousands of idling diesel KSRTC/BMTC buses, auto-rickshaws, and congested traffic street canyons.
2. **Central Silk Board (Mean AQI: 137.5):** Chronic multi-level traffic bottleneck with heavy diesel freight transit and vehicular idling connecting South Bengaluru and the Outer Ring Road.
3. **Peenya Industrial Area (Mean AQI: 136.3) & Jigani (136.2):** Heavy industrial estates characterized by manufacturing, metal fabrication, diesel generator sets, and heavy commercial truck transit.

In contrast, **Hebbal / Veterinary College (78.3)**, **NIMHANS (89.2)**, and **Jayanagar 5th Block (90.4)** exhibit significantly lower AQI due to dense tree canopy cover, broad avenue ventilation, and absence of industrial activities.

---

### Q11: What does the $\text{PM}_{2.5} / \text{PM}_{10}$ ratio reveal about the source of air pollution?
**Answer:**  
The ratio of fine to coarse particulate matter ($\text{PM}_{2.5} / \text{PM}_{10}$) serves as an atmospheric tracer for pollution origin:
- A **high ratio ($> 0.60$)** indicates that pollution is predominantly driven by **combustion sources** (vehicular diesel/gasoline exhaust, secondary photochemical smog, industrial boilers).
- A **low ratio ($< 0.40$)** indicates that pollution is predominantly driven by **mechanical and crustal sources** (resuspended road dust, soil erosion, construction activities, and cement handling).  
In Bengaluru, the average ratio is approximately **$0.54$**, indicating a dual source burden where vehicular combustion emissions and pulverized road dust contribute roughly equally to the particulate load.

---

### Q12: What is the "Weekend Mobility Dividend" observed in the dataset?
**Answer:**  
The "Weekend Mobility Dividend" refers to the empirical observation that average AQI improves by approximately **$8.5\%$ to $11.2\%$** on Saturdays and Sundays compared to working weekdays.  
Because industrial output and background weather remain relatively constant over weekly cycles, this reduction directly isolates the impact of decreased private commuter vehicular transit, closed educational institutions, and reduced corporate fleet transit across the city.

---

## Section 4: Technical Architecture & Implementation

### Q13: How does Streamlit's `@st.cache_data` decorator work, and why is it critical in this application?
**Answer:**  
`@st.cache_data` is Streamlit’s recommended mechanism for caching computations that produce serializable data (such as Pandas DataFrames or NumPy arrays).  
By default, every time a user interacts with a Streamlit widget (e.g. adjusting a date range or selecting a station), Streamlit re-executes the entire script from top to bottom. Loading and cleaning 16,440 records on every rerun would cause noticeable UI lag. With `@st.cache_data`, Streamlit inspects function parameters and code signature; if unchanged, it returns the cached in-memory DataFrame in under 5 milliseconds, enabling an instantaneous, responsive user interface.

---

### Q14: Why did you use Plotly for the web dashboard and Matplotlib/Seaborn for the static script?
**Answer:**  
- **Plotly:** Engineered specifically for interactive web applications. It outputs client-side D3.js/WebGL charts that support rich hover tooltips (showing station name, exact dates, and AQI), interactive zooming, panning, and dynamic trace toggling directly in the user’s browser.
- **Matplotlib / Seaborn:** Industry-standard tools for producing high-resolution, static, publication-quality raster and vector figures (`.png` at 150 DPI). They are ideal for offline embedding into academic reports, presentations, and formal research manuscripts where interactivity is not required.

---

### Q15: How were unit tests structured using Pytest, and what critical behaviors did they verify?
**Answer:**  
We established 21 automated unit tests across two test suites (`tests/test_metrics.py` and `tests/test_preprocessing.py`):
1. **Mathematical Accuracy of CPCB Sub-Indices:** Verified piecewise linear breakpoints across different concentration intervals for $\text{PM}_{2.5}, \text{PM}_{10}, \text{CO}$, etc.
2. **CPCB Category Assignment:** Verified exact threshold classification (`Good` for 0–50, `Satisfactory` for 51–100, up to `Severe` for 401+).
3. **Data Cleansing Rules:** Verified that negative zero-drift values are converted to positive/imputed values, whitespace is stripped from station names, and $\text{PM}_{10} \ge 1.35 \times \text{PM}_{2.5}$ is strictly enforced.
4. **Boundary and Empty State Handling:** Verified that metrics functions (`city_average_aqi`, `total_observations`, `critical_exceedance_rate`) gracefully return `0.0` or empty frames rather than crashing when passed empty DataFrames or missing columns.

---

## Section 5: Policy Recommendations & Future Work

### Q16: If you were advising the Karnataka State Pollution Control Board (KSPCB), what top three data-backed interventions would you propose?
**Answer:**  
Based on our empirical findings:
1. **Declare Targeted Low Emission Zones (LEZ):** Implement daytime restrictions (07:00–21:00) on heavy diesel commercial freight trucks around chronic hotspots (Central Silk Board and Majestic).
2. **Accelerate Electric Feeder Integration along Outer Ring Road:** Kadabesanahalli and Whitefield experience elevated $\text{NO}_2$ and $\text{PM}_{2.5}$ due to peak-hour tech park vehicular transit. Expanding dedicated EV bus feeder corridors to Namma Metro stations can directly reduce vehicular idling.
3. **Deploy Mechanized Mist Sweepers on Arterial Corridors:** Because the $\text{PM}_{2.5}/\text{PM}_{10}$ ratio indicates significant coarse mineral dust, regular vacuum sweeping and mist water spraying along high-traffic corridors (Mysuru Road, Outer Ring Road) will mitigate dust resuspension.

---

### Q17: What are the primary limitations of the current study, and how can it be extended?
**Answer:**  
- **Current Limitations:**
  1. The 15 CAAQMS stations provide discrete point measurements rather than continuous spatial coverage across all 198 BBMP wards.
  2. Telemetry reflects daily aggregations; hourly diurnal rush-hour peaks (08:00–10:00 and 17:00–20:00) are smoothed out.
- **Future Scope:**
  1. Integrating automated REST APIs from OpenAQ and the CPCB National Air Quality Portal for live real-time ingestion.
  2. Implementing spatial Kriging / GIS Gaussian process regression to interpolate continuous air quality heatmaps across unmonitored zones.
  3. Developing deep learning sequence models (LSTM or Temporal Fusion Transformers) to forecast 24-hour and 48-hour air quality spikes during winter inversion events.
