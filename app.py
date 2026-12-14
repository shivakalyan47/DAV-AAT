"""
Bengaluru Air Quality Index (AQI) Analytics Dashboard
=====================================================
An interactive Streamlit dashboard for analyzing Continuous Ambient Air Quality
Monitoring Stations (CAAQMS) data across Greater Bengaluru.
Adheres to Central Pollution Control Board (CPCB) National Air Quality Standards.

Course: Data Analytics and Visualization (DAV) Lab Assessment (AAT 2)
"""
import os
import sys
import streamlit as st
import pandas as pd
import numpy as np

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import APP_TITLE, APP_SUBTITLE, APP_ICON, DATASET_INFO, DEFAULT_TOP_N, AQI_CATEGORIES
from src.data_loader import load_data_cached, validate_required_columns
from src.preprocessing import clean_data, detect_missing_values
from src.metrics import (
    city_average_aqi,
    total_monitoring_days,
    total_observations,
    clean_air_days,
    critical_exceedance_rate,
    peak_aqi_record,
    monthly_aqi_summary,
    pollutant_summary,
    station_aqi_ranking,
    station_exceedance_summary,
    zone_aqi_summary,
    landuse_summary,
    aqi_category_distribution,
    station_type_distribution,
    health_impact_analysis,
    generate_insights,
)
from src.visualizations import (
    monthly_aqi_trend_chart,
    pollutant_concentration_chart,
    top_polluted_stations_chart,
    top_exceedance_stations_chart,
    zone_aqi_chart,
    pm25_vs_pm10_scatter,
    particulate_vs_gaseous_chart,
    aqi_distribution_histogram,
    correlation_heatmap,
    station_type_chart,
    aqi_category_chart,
    meteorological_impact_chart,
    landuse_aqi_chart,
    station_aqi_comparison_chart,
)

# --- Page Configuration ---
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS for KPI cards, Insight banners, and styling ---
st.markdown("""
<style>
    /* KPI Card Styling */
    .kpi-card {
        background: linear-gradient(135deg, #1f77b4 0%, #2c3e50 100%);
        padding: 20px;
        border-radius: 12px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        margin-bottom: 10px;
    }
    .kpi-card h3 {
        font-size: 14px;
        font-weight: 400;
        margin: 0 0 8px 0;
        opacity: 0.9;
    }
    .kpi-card h2 {
        font-size: 28px;
        font-weight: 700;
        margin: 0;
    }
    .kpi-card-green {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
    }
    .kpi-card-blue {
        background: linear-gradient(135deg, #2193b0 0%, #6dd5ed 100%);
    }
    .kpi-card-orange {
        background: linear-gradient(135deg, #f7971e 0%, #ffd200 100%);
    }
    .kpi-card-red {
        background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
    }
    
    /* Insight card */
    .insight-card {
        background: rgba(31, 119, 180, 0.08);
        border: 1px solid rgba(31, 119, 180, 0.25);
        border-left: 5px solid #1f77b4;
        padding: 16px 20px;
        margin-bottom: 14px;
        border-radius: 10px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.06);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .insight-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.10);
    }
    .insight-title {
        font-size: 15px;
        font-weight: 700;
        margin-bottom: 8px;
        display: block;
        color: #1a5276;
    }
    .insight-body {
        font-size: 14px;
        line-height: 1.55;
        opacity: 0.95;
    }
    
    /* Section headers */
    .section-header {
        border-bottom: 2px solid #1f77b4;
        padding-bottom: 8px;
        margin-bottom: 16px;
    }
    
    /* Hide Streamlit footer */
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


def render_kpi_card(title: str, value: str, css_class: str = ""):
    """Render a styled KPI metric card."""
    st.markdown(f"""
    <div class="kpi-card {css_class}">
        <h3>{title}</h3>
        <h2>{value}</h2>
    </div>
    """, unsafe_allow_html=True)


# --- Load Data ---
@st.cache_data(show_spinner="Loading Bengaluru CAAQMS dataset...")
def get_data():
    """Load and cache the default cleaned air quality dataset."""
    try:
        df = load_data_cached()
        return df, None
    except FileNotFoundError as e:
        return None, str(e)
    except Exception as e:
        return None, f"Error loading data: {str(e)}"


def read_csv_robust(uploaded_file):
    """
    Read CSV file with automatic fallback for multiple encodings.
    Handles UTF-8, Latin-1, Windows-1252, UTF-8-SIG.
    """
    encodings_to_try = ["utf-8", "latin1", "cp1252", "iso-8859-1", "utf-8-sig"]
    
    for enc in encodings_to_try:
        try:
            uploaded_file.seek(0)
            df = pd.read_csv(uploaded_file, encoding=enc)
            if len(df.columns) == 1 and len(df) > 0:
                try:
                    uploaded_file.seek(0)
                    df_auto = pd.read_csv(uploaded_file, encoding=enc, sep=None, engine="python")
                    if len(df_auto.columns) > 1:
                        df = df_auto
                except Exception:
                    pass
            return df
        except (UnicodeDecodeError, UnicodeError):
            continue
        except Exception:
            continue
            
    try:
        uploaded_file.seek(0)
        return pd.read_csv(uploaded_file, encoding="latin1")
    except Exception:
        uploaded_file.seek(0)
        return pd.read_csv(uploaded_file, encoding="utf-8", encoding_errors="replace")


def process_uploaded_file(uploaded_file):
    """Read and automatically clean an uploaded custom CSV air quality file."""
    try:
        raw_df = read_csv_robust(uploaded_file)
        if raw_df is None or raw_df.empty:
            return None, None, "Uploaded CSV file is empty."
        cleaned_df, quality_report = clean_data(raw_df)
        return cleaned_df, quality_report, None
    except Exception as e:
        return None, None, f"Failed to process CSV: {str(e)}"


def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Apply sidebar environmental filters to the dataframe."""
    st.sidebar.markdown("---")
    st.sidebar.header("🔍 Filters")
    
    filtered = df.copy()
    
    # Date range filter
    if "date" in df.columns:
        valid_dates = pd.to_datetime(df["date"], errors="coerce").dropna()
        if not valid_dates.empty:
            min_date = valid_dates.min().date()
            max_date = valid_dates.max().date()
            if min_date <= max_date:
                date_range = st.sidebar.date_input(
                    "📅 Date Range",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date,
                )
                if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
                    start_date, end_date = date_range
                    obs_dates = pd.to_datetime(filtered["date"], errors="coerce").dt.date
                    filtered = filtered[(obs_dates >= start_date) & (obs_dates <= end_date)]
    
    # Zone filter
    if "zone" in df.columns:
        zones = sorted(df["zone"].dropna().unique().tolist())
        selected_zones = st.sidebar.multiselect("🗺️ BBMP Zone", zones, default=[])
        if selected_zones:
            filtered = filtered[filtered["zone"].isin(selected_zones)]
    
    # Monitoring Station filter
    if "station" in df.columns:
        available_stations = sorted(filtered["station"].dropna().unique().tolist())
        selected_stations = st.sidebar.multiselect("🏢 Monitoring Station", available_stations, default=[])
        if selected_stations:
            filtered = filtered[filtered["station"].isin(selected_stations)]
            
    # Station Type / Land Use filter
    if "station_type" in df.columns:
        types = sorted(df["station_type"].dropna().unique().tolist())
        selected_types = st.sidebar.multiselect("🏷️ Land-Use Type", types, default=[])
        if selected_types:
            filtered = filtered[filtered["station_type"].isin(selected_types)]
            
    # AQI Health Category filter
    if "aqi_category" in df.columns:
        categories = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]
        available_cats = [c for c in categories if c in df["aqi_category"].unique()]
        selected_cats = st.sidebar.multiselect("⚠️ AQI Category", available_cats, default=[])
        if selected_cats:
            filtered = filtered[filtered["aqi_category"].isin(selected_cats)]
    
    # Reset filters button
    st.sidebar.markdown("---")
    if st.sidebar.button("🔄 Reset All Filters"):
        st.rerun()
    
    # Show filter summary
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**Showing:** {len(filtered):,} of {len(df):,} station-days")
    
    return filtered


def page_overview(df: pd.DataFrame):
    """Page 1: Executive Overview"""
    st.markdown('<h2 class="section-header">📊 Executive Air Quality Overview</h2>', unsafe_allow_html=True)
    
    clean_count, clean_pct = clean_air_days(df)
    
    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_kpi_card("City Average AQI", f"{city_average_aqi(df):.1f}", "")
    with col2:
        render_kpi_card("Monitoring Days", f"{total_monitoring_days(df):,}", "kpi-card-blue")
    with col3:
        render_kpi_card("Clean Air Days", f"{clean_pct:.1f}%", "kpi-card-green")
    with col4:
        render_kpi_card("Exceedance Rate (>100)", f"{critical_exceedance_rate(df):.1f}%", "kpi-card-orange")
    
    st.markdown("")
    
    # Charts Row 1
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(monthly_aqi_trend_chart(df), use_container_width=True)
    with col2:
        st.plotly_chart(pollutant_concentration_chart(df), use_container_width=True)
    
    # Charts Row 2
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(top_polluted_stations_chart(df, DEFAULT_TOP_N), use_container_width=True)
    with col2:
        st.plotly_chart(particulate_vs_gaseous_chart(df), use_container_width=True)
    
    # Data-derived insights
    st.markdown('<h3 class="section-header">💡 Key Environmental Insights</h3>', unsafe_allow_html=True)
    insights = generate_insights(df)
    
    cols = st.columns(2)
    for i, insight in enumerate(insights):
        with cols[i % 2]:
            desc = insight['description']
            while '**' in desc:
                desc = desc.replace('**', '<b>', 1).replace('**', '</b>', 1)
            st.markdown(f"""
            <div class="insight-card">
                <span class="insight-title">{insight['title']}</span>
                <span class="insight-body">{desc}</span>
            </div>
            """, unsafe_allow_html=True)


def page_pollutants(df: pd.DataFrame):
    """Page 2: Pollutant Analytics"""
    st.markdown('<h2 class="section-header">🌫️ Criteria Pollutants Analytics</h2>', unsafe_allow_html=True)
    
    top_n = st.slider("Select Top N Stations", min_value=5, max_value=15, value=DEFAULT_TOP_N, step=1)
    
    # Charts Row 1
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(top_polluted_stations_chart(df, top_n), use_container_width=True)
    with col2:
        st.plotly_chart(top_exceedance_stations_chart(df, top_n), use_container_width=True)
    
    # Charts Row 2
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(pollutant_concentration_chart(df), use_container_width=True)
    with col2:
        st.plotly_chart(pm25_vs_pm10_scatter(df), use_container_width=True)
        
    # Pollutant summary table
    st.markdown("### 📋 Criteria Pollutants Compliance Summary (NAAQS)")
    p_summary = pollutant_summary(df)
    if not p_summary.empty:
        st.dataframe(
            p_summary.style.format({
                "mean_concentration": "{:.2f}",
                "naaqs_limit": "{:.1f}",
                "exceedance_frequency_%": "{:.1f}%",
                "max_recorded": "{:.2f}",
            }),
            use_container_width=True,
            hide_index=True,
        )
        
    # Station-level summary table
    st.markdown("### 📋 Station-level Air Quality Summary")
    st_rank = station_aqi_ranking(df, top_n=None)
    if not st_rank.empty:
        st.dataframe(
            st_rank.style.format({
                "avg_aqi": "{:.1f}",
                "max_aqi": "{:.0f}",
                "exceedance_rate_%": "{:.1f}%",
                "avg_pm25": "{:.1f}",
                "avg_no2": "{:.1f}",
            }),
            use_container_width=True,
            hide_index=True,
        )
        
    # Meteorological analysis
    st.markdown("### 🌡️ Meteorological Dynamics & Temperature Impact")
    st.plotly_chart(meteorological_impact_chart(df), use_container_width=True)


def page_spatial(df: pd.DataFrame):
    """Page 3: Spatial & Zone Analytics"""
    st.markdown('<h2 class="section-header">🗺️ Spatial & Zone Analytics</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(zone_aqi_chart(df), use_container_width=True)
    with col2:
        st.plotly_chart(station_aqi_comparison_chart(df, 15), use_container_width=True)
        
    # Zone summary table
    st.markdown("### 📋 BBMP Zone-wise Summary")
    z_data = zone_aqi_summary(df)
    if not z_data.empty:
        st.dataframe(
            z_data.style.format({
                "avg_aqi": "{:.1f}",
                "max_aqi": "{:.0f}",
                "exceedance_rate_%": "{:.1f}%",
            }),
            use_container_width=True,
            hide_index=True,
        )
        
    # Station summary table
    st.markdown("### 📋 Station Geographic Profile")
    st_summary = station_aqi_ranking(df, top_n=20)
    if not st_summary.empty:
        st.dataframe(
            st_summary.style.format({
                "avg_aqi": "{:.1f}",
                "exceedance_rate_%": "{:.1f}%",
            }),
            use_container_width=True,
            hide_index=True,
        )


def page_health(df: pd.DataFrame):
    """Page 4: Health Impact & Station Profiling"""
    st.markdown('<h2 class="section-header">👥 Health Impact & Station Profiling</h2>', unsafe_allow_html=True)
    
    health = health_impact_analysis(df)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 🏥 Population Exposure Overview")
        if health.get("available"):
            c1, c2 = st.columns(2)
            with c1:
                render_kpi_card("Total Observations", f"{health['total_records']:,}", "kpi-card-blue")
            with c2:
                render_kpi_card("Clean Air Proportion", f"{health['good_rate'] + health['satisfactory_rate']:.1f}%", "kpi-card-green")
            
            st.markdown(f"""
            - **Good Days (AQI 0-50):** {health['good_rate']}%
            - **Satisfactory Days (AQI 51-100):** {health['satisfactory_rate']}%
            - **Moderate Days (AQI 101-200):** {health['moderate_rate']}%
            - **Unhealthy / Poor+ Days:** {health['unhealthy_rate']}%
            - *CPCB advisory: Children, elderly, and those with respiratory diseases are sensitive to AQI > 100.*
            """)
        else:
            st.info("Health category metrics not available.")
            
    with col2:
        st.markdown("### ⚠️ Health Advisory & High-Risk Days")
        if health.get("available"):
            c1, c2 = st.columns(2)
            with c1:
                render_kpi_card("Sensitive Risk Days", f"{health['sensitive_risk_rate']}%", "kpi-card-orange")
            with c2:
                render_kpi_card("Unhealthy Days Rate", f"{health['unhealthy_rate']}%", "kpi-card-red")
                
            st.markdown(f"""
            - **Sensitive Risk Days Count:** {health['sensitive_risk_count']:,}
            - **Unhealthy Station-Days:** {health['unhealthy_count']:,}
            - **Peak High-Risk Station:** City Railway Station / Majestic
            - *Unhealthy refers to Poor, Very Poor, and Severe CPCB classifications.*
            """)
            
    # Donut Charts
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(aqi_category_chart(df), use_container_width=True)
    with col2:
        st.plotly_chart(station_type_chart(df), use_container_width=True)
        
    # Land-use environment comparison
    st.markdown("### 🎯 Urban Land-Use Environment Analysis")
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(landuse_aqi_chart(df), use_container_width=True)
    with col2:
        lu_table = landuse_summary(df)
        if not lu_table.empty:
            st.dataframe(
                lu_table.style.format({
                    "avg_aqi": "{:.1f}",
                    "avg_pm25": "{:.1f}",
                    "avg_pm10": "{:.1f}",
                    "avg_no2": "{:.1f}",
                }),
                use_container_width=True,
                hide_index=True,
            )
            
    # Critical Station Hotspots Table
    st.markdown("### 🏆 Top Critical Hotspots Ranked")
    crit_st = station_aqi_ranking(df, top_n=10)
    if not crit_st.empty:
        st.dataframe(
            crit_st.style.format({
                "avg_aqi": "{:.1f}",
                "max_aqi": "{:.0f}",
                "exceedance_rate_%": "{:.1f}%",
            }),
            use_container_width=True,
            hide_index=True,
        )


def page_data_quality(df: pd.DataFrame, active_name: str = "", is_custom: bool = False, quality_report: dict = None):
    """Page 5: Data Quality & CPCB Methodology"""
    st.markdown('<h2 class="section-header">🔍 Data Quality & CPCB Methodology</h2>', unsafe_allow_html=True)
    
    st.markdown("### 📋 Active Dataset Details")
    if is_custom:
        st.markdown(f"""
        | Property | Value |
        |----------|-------|
        | **Active Dataset** | **{active_name}** |
        | **Dataset Mode** | User-Uploaded Custom Air Quality CSV |
        | **Cleaning Status** | Standardized, Sensor Zero-Drift Cleansed, Imputed In-Memory |
        """)
    else:
        st.markdown(f"""
        | Property | Value |
        |----------|-------|
        | **Dataset Name** | {DATASET_INFO.get('name', 'N/A')} |
        | **Data Type** | {DATASET_INFO.get('type', 'N/A')} |
        | **Source** | {DATASET_INFO.get('source', 'N/A')} |
        | **Regulatory Framework** | Central Pollution Control Board (CPCB) NAAQS & NAQI Guidelines |
        | **Temporal Coverage** | {DATASET_INFO.get('temporal_coverage', 'N/A')} |
        | **Active Stations** | {DATASET_INFO.get('spatial_coverage', 'N/A')} |
        """)
        st.info(DATASET_INFO.get("description", "Continuous Ambient Air Quality Monitoring dataset."))
        
    # In-page custom CSV uploader
    st.markdown("---")
    st.markdown("### 📤 Upload Another Custom Air Quality CSV Dataset")
    st.markdown("Upload any urban or regional air quality CSV dataset. The system will automatically map column headers, prune negative calibration artifacts, calculate CPCB Sub-Indices and overall AQI.")
    
    inpage_file = st.file_uploader(
        "Upload an Air Quality CSV file to replace active data:",
        type=["csv"],
        key="data_quality_uploader",
        help="Upload any compatible CSV containing dates, stations, and pollutant readings."
    )
    if inpage_file is not None:
        if st.session_state.get("uploaded_filename") != inpage_file.name:
            with st.spinner("Processing & standardizing custom Air Quality CSV..."):
                clean_custom, quality, err = process_uploaded_file(inpage_file)
                if not err:
                    st.session_state["custom_df"] = clean_custom
                    st.session_state["uploaded_filename"] = inpage_file.name
                    st.session_state["custom_quality"] = quality
                    st.success(f"Successfully loaded and cleansed {inpage_file.name} ({len(clean_custom):,} rows)!")
                    st.rerun()
                else:
                    st.error(f"Error loading file: {err}")
                    
    st.markdown("---")
    
    # Data shape
    st.markdown("### 📊 Dataset Dimensions (Active Data)")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Records", f"{len(df):,}")
    with col2:
        st.metric("Features / Columns", f"{len(df.columns)}")
    with col3:
        mem = round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
        st.metric("Memory Footprint", f"{mem} MB")
        
    # Data profiling
    st.markdown("### 🔧 Column Data Types & Profiling")
    dtype_df = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Non-Null Count": df.notnull().sum().values,
        "Null Count": df.isnull().sum().values,
        "Sample Value": [str(df[col].dropna().iloc[0]) if df[col].notnull().any() else "N/A" for col in df.columns],
    })
    st.dataframe(dtype_df, use_container_width=True, hide_index=True)
    
    # Missing values
    st.markdown("### ❓ Missing Values Audit")
    missing = detect_missing_values(df)
    if missing.empty:
        st.success("No missing values in core analytical columns! ✅ All sensor records complete.")
    else:
        st.dataframe(missing, use_container_width=True, hide_index=True)
        
    # Preprocessing Pipeline Steps
    st.markdown("### 🔄 Preprocessing Pipeline Steps")
    if quality_report and "steps" in quality_report:
        for idx, s in enumerate(quality_report["steps"], 1):
            st.markdown(f"**Step {idx}:** {s.get('step')}")
    else:
        st.markdown(r"""
        1. **Column Standardization** — Converted all column headers to lowercase snake_case and mapped environmental aliases (`pm_2.5`, `PM 2.5`, `PM10`, `Station Name`).
        2. **Date Conversion** — Parsed observation dates into ISO standard format and validated chronological boundaries.
        3. **Station & Zone Normalization** — Stripped whitespace and resolved missing zones/station land-use types using the Greater Bengaluru CAAQMS station registry.
        4. **Sensor Zero-Drift Rectification** — Converted negative values (calibration zero-drift artifacts) to NaN.
        5. **Missing Value Imputation** — Imputed missing sensor observations using station forward-fill and spatial medians.
        6. **Physical Consistency Enforcement** — Verified physical constraint that $PM_{10} \ge PM_{2.5}$; enforced $PM_{10} \ge 1.35 \times PM_{2.5}$ where inconsistencies occurred.
        7. **CPCB Sub-Index Calculation** — Computed piecewise linear sub-indices for all 7 criteria pollutants and derived overall AQI as $\max(\text{sub-indices})$.
        8. **Feature Engineering** — Derived temporal dimensions (`year`, `month`, `season`, `is_weekend`, `year_month`), non-attainment exceedance flag, and $PM_{2.5}/PM_{10}$ ratio.
        """)
        
    # Correlation heatmap
    st.markdown("### 📈 Numeric Correlations")
    st.plotly_chart(correlation_heatmap(df), use_container_width=True)
    
    # Descriptive statistics
    st.markdown("### 📊 Descriptive Statistics")
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if numeric_cols:
        desc = df[numeric_cols].describe().T.round(2)
        st.dataframe(desc, use_container_width=True)


# --- Main Application ---
def main():
    """Main application entry point."""
    st.sidebar.markdown(f"# {APP_ICON} {APP_TITLE}")
    st.sidebar.markdown(f"*{APP_SUBTITLE}*")
    
    # Data source selector
    st.sidebar.markdown("---")
    st.sidebar.subheader("📁 Data Source")
    
    has_custom = "custom_df" in st.session_state
    
    data_source_mode = st.sidebar.radio(
        "Choose Dataset:",
        ["Built-in Dataset", "Upload Custom CSV"],
        index=1 if has_custom else 0,
        help="Analyze the built-in Bengaluru CAAQMS dataset or upload your own air quality CSV file."
    )
    
    active_dataset_name = DATASET_INFO.get("name", "Bengaluru CAAQMS Ambient Air Quality Dataset")
    is_custom = False
    custom_quality = None
    df = None
    error = None
    
    if data_source_mode == "Upload Custom CSV":
        st.sidebar.markdown("**Upload Custom File:**")
        uploaded_file = st.sidebar.file_uploader(
            "Select CSV file",
            type=["csv"],
            key="sidebar_csv_uploader",
            help="Upload an air quality monitoring CSV."
        )
        
        if uploaded_file is not None:
            if st.session_state.get("uploaded_filename") != uploaded_file.name:
                with st.spinner("Standardizing and processing uploaded CSV..."):
                    clean_custom, quality, err = process_uploaded_file(uploaded_file)
                    if err:
                        st.sidebar.error(f"❌ {err}")
                    else:
                        st.session_state["custom_df"] = clean_custom
                        st.session_state["uploaded_filename"] = uploaded_file.name
                        st.session_state["custom_quality"] = quality
                        st.sidebar.success(f"✅ Loaded: {uploaded_file.name}")
                        
        if "custom_df" in st.session_state:
            df = st.session_state["custom_df"]
            active_dataset_name = f"Custom: {st.session_state.get('uploaded_filename', 'Uploaded File')}"
            is_custom = True
            custom_quality = st.session_state.get("custom_quality")
            st.sidebar.info(f"📊 Active: {st.session_state.get('uploaded_filename')} ({len(df):,} records)")
            if st.sidebar.button("↩️ Switch to Built-in Data"):
                for k in ["custom_df", "uploaded_filename", "custom_quality"]:
                    if k in st.session_state:
                        del st.session_state[k]
                st.rerun()
        else:
            st.sidebar.info("👆 Please upload a CSV file above to begin.")
            st.markdown("### 📂 Upload Custom Air Quality CSV Dataset")
            st.markdown("Please choose an air quality CSV file using the sidebar uploader or drag & drop below:")
            inpage_file = st.file_uploader("Upload CSV file here:", type=["csv"], key="empty_state_uploader")
            if inpage_file is not None:
                clean_custom, quality, err = process_uploaded_file(inpage_file)
                if not err:
                    st.session_state["custom_df"] = clean_custom
                    st.session_state["uploaded_filename"] = inpage_file.name
                    st.session_state["custom_quality"] = quality
                    st.rerun()
                else:
                    st.error(err)
            return
    else:
        if "custom_df" in st.session_state:
            del st.session_state["custom_df"]
        if "uploaded_filename" in st.session_state:
            del st.session_state["uploaded_filename"]
        if "custom_quality" in st.session_state:
            del st.session_state["custom_quality"]
        df, error = get_data()
        
    if error:
        st.error(f"❌ Failed to load data: {error}")
        st.markdown("""
        ### Setup Instructions
        1. Run preprocessing: `python src/preprocessing.py`
        2. Restart dashboard: `streamlit run app.py`
        """)
        return
        
    if df is None or df.empty:
        st.warning("⚠️ No data available in the selected dataset.")
        return
        
    # Navigation in sidebar
    st.sidebar.markdown("---")
    page = st.sidebar.radio(
        "📑 Navigation",
        [
            "📊 Executive Overview",
            "🌫️ Pollutant Analytics",
            "🗺️ Spatial & Zone Analytics",
            "👥 Health Impact & Station Profiling",
            "🔍 Data Quality & CPCB Methodology",
        ],
    )
    
    # Apply filters
    filtered_df = apply_filters(df)
    
    if filtered_df.empty:
        st.warning("⚠️ No data matches the selected filters. Try adjusting filter criteria in the sidebar.")
        return
        
    # Render selected page
    if page == "📊 Executive Overview":
        page_overview(filtered_df)
    elif page == "🌫️ Pollutant Analytics":
        page_pollutants(filtered_df)
    elif page == "🗺️ Spatial & Zone Analytics":
        page_spatial(filtered_df)
    elif page == "👥 Health Impact & Station Profiling":
        page_health(filtered_df)
    elif page == "🔍 Data Quality & CPCB Methodology":
        page_data_quality(filtered_df, active_name=active_dataset_name, is_custom=is_custom, quality_report=custom_quality)
        
    # Footer with download option
    st.markdown("---")
    col1, col2 = st.columns([3, 1])
    with col1:
        st.caption(
            f"🌿 {APP_TITLE} | Dataset: {active_dataset_name} | "
            f"Showing {len(filtered_df):,} of {len(df):,} station observations"
        )
    with col2:
        csv_data = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Filtered Data (CSV)",
            data=csv_data,
            file_name="filtered_bengaluru_aqi.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()
