"""
Visualization Module for Bengaluru Air Quality Index (AQI) Analytics.
Provides interactive Plotly charts with consistent CPCB environmental styling
and high visual appeal for the Streamlit dashboard and reports.
"""
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from config import AQI_CATEGORIES, NAAQS_LIMITS

# Consistent CPCB Environmental Palette
CPCB_COLORS = {
    "Good": "#2ecc71",
    "Satisfactory": "#27ae60",
    "Moderate": "#f1c40f",
    "Poor": "#e67e22",
    "Very Poor": "#e74c3c",
    "Severe": "#8e44ad",
}

COLORS = {
    "primary": "#1f77b4",
    "secondary": "#ff7f0e",
    "success": "#2ca02c",
    "danger": "#d62728",
    "warning": "#ffbb33",
    "info": "#17a2b8",
    "teal": "#009688",
    "palette": px.colors.qualitative.Set2,
}

CHART_TEMPLATE = "plotly_white"
CHART_HEIGHT = 450


def _apply_common_layout(fig, title: str = "", height: int = CHART_HEIGHT):
    """Apply consistent styling, margins, and typography across all charts."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, family="Segoe UI, Arial, sans-serif")),
        template=CHART_TEMPLATE,
        height=height,
        margin=dict(l=40, r=40, t=60, b=40),
        font=dict(family="Segoe UI, Arial, sans-serif", size=12),
        hoverlabel=dict(bgcolor="white", font_size=12),
    )
    return fig


def monthly_aqi_trend_chart(df: pd.DataFrame) -> go.Figure:
    """Line chart showing monthly average AQI trend with seasonal variations."""
    if df.empty or "year_month" not in df.columns or "aqi" not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="No data available", xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        return _apply_common_layout(fig, "Monthly AQI Trend")

    monthly = df.groupby("year_month").agg(
        avg_aqi=("aqi", "mean"),
        avg_pm25=("pm25", "mean") if "pm25" in df.columns else ("aqi", "mean"),
    ).reset_index().sort_values("year_month")

    fig = go.Figure()

    # AQI Line
    fig.add_trace(go.Scatter(
        x=monthly["year_month"],
        y=monthly["avg_aqi"],
        mode="lines+markers",
        name="Average AQI",
        line=dict(color="#2980b9", width=2.5),
        marker=dict(size=7),
        hovertemplate="<b>%{x}</b><br>Average AQI: %{y:.1f}<extra></extra>",
    ))

    # CPCB Clean Air Threshold (AQI 100) Reference Line
    fig.add_hline(
        y=100,
        line_dash="dash",
        line_color="#27ae60",
        annotation_text="CPCB Clean Air Limit (100)",
        annotation_position="bottom right",
    )

    fig = _apply_common_layout(fig, "Monthly Average Air Quality Index (AQI) Trend")
    fig.update_xaxes(title_text="Month", tickangle=-45)
    fig.update_yaxes(title_text="Air Quality Index (AQI)")
    return fig


def pollutant_concentration_chart(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart showing mean criteria pollutant concentrations."""
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No data available", xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        return _apply_common_layout(fig, "Criteria Pollutants")

    pollutants = {
        "pm25": ("PM2.5 (µg/m³)", NAAQS_LIMITS["pm25"]),
        "pm10": ("PM10 (µg/m³)", NAAQS_LIMITS["pm10"]),
        "no2": ("NO2 (µg/m³)", NAAQS_LIMITS["no2"]),
        "so2": ("SO2 (µg/m³)", NAAQS_LIMITS["so2"]),
        "o3": ("Ozone O3 (µg/m³)", NAAQS_LIMITS["o3"]),
        "co": ("CO (mg/m³ × 10)", NAAQS_LIMITS["co"] * 10),
    }

    names, values, colors = [], [], []
    for col, (label, limit) in pollutants.items():
        if col in df.columns and df[col].notna().any():
            val = df[col].mean()
            if col == "co":
                val = val * 10  # scale CO for visual comparability
            names.append(label)
            values.append(round(val, 1))
            colors.append("#e74c3c" if val > limit else "#27ae60")

    p_df = pd.DataFrame({"pollutant": names, "value": values, "color": colors}).sort_values("value", ascending=True)

    fig = go.Figure(go.Bar(
        x=p_df["value"],
        y=p_df["pollutant"],
        orientation="h",
        marker_color=p_df["color"],
        hovertemplate="<b>%{y}</b><br>Concentration: %{x:.1f}<extra></extra>",
    ))

    fig = _apply_common_layout(fig, "Criteria Pollutant Mean Concentrations (Green: Under Limit, Red: Elevated)")
    fig.update_xaxes(title_text="Mean Concentration")
    fig.update_yaxes(title_text="")
    return fig


def top_polluted_stations_chart(df: pd.DataFrame, top_n: int = 10) -> go.Figure:
    """Horizontal bar chart of top N most polluted monitoring stations by mean AQI."""
    if df.empty or "station" not in df.columns or "aqi" not in df.columns:
        fig = go.Figure()
        return _apply_common_layout(fig, "Top Polluted Stations")

    top_st = df.groupby("station")["aqi"].mean().reset_index()
    top_st = top_st.sort_values("aqi", ascending=False).head(top_n)
    top_st = top_st.sort_values("aqi", ascending=True)

    fig = go.Figure(go.Bar(
        x=top_st["aqi"],
        y=top_st["station"],
        orientation="h",
        marker_color="#e67e22",
        hovertemplate="<b>%{y}</b><br>Average AQI: %{x:.1f}<extra></extra>",
    ))

    fig = _apply_common_layout(fig, f"Top {top_n} Most Polluted Monitoring Stations in Bengaluru")
    fig.update_xaxes(title_text="Average AQI")
    fig.update_yaxes(title_text="")
    return fig


def top_exceedance_stations_chart(df: pd.DataFrame, top_n: int = 10) -> go.Figure:
    """Bar chart for top stations with highest count of exceedance days (AQI > 100)."""
    if df.empty or "station" not in df.columns:
        fig = go.Figure()
        return _apply_common_layout(fig, "Exceedance Days by Station")

    exceed = df[df["aqi"] > 100].groupby("station").size().reset_index(name="exceedance_days")
    exceed = exceed.sort_values("exceedance_days", ascending=False).head(top_n)
    exceed = exceed.sort_values("exceedance_days", ascending=True)

    fig = go.Figure(go.Bar(
        x=exceed["exceedance_days"],
        y=exceed["station"],
        orientation="h",
        marker_color="#d35400",
        hovertemplate="<b>%{y}</b><br>Non-Attainment Days: %{x:,}<extra></extra>",
    ))

    fig = _apply_common_layout(fig, f"Top {top_n} Stations by Non-Attainment Days (AQI > 100)")
    fig.update_xaxes(title_text="Exceedance Days Count")
    fig.update_yaxes(title_text="")
    return fig


def zone_aqi_chart(df: pd.DataFrame) -> go.Figure:
    """Bar chart for zone-wise AQI comparison across Greater Bengaluru."""
    if df.empty or "zone" not in df.columns:
        fig = go.Figure()
        return _apply_common_layout(fig, "Zone-wise AQI Distribution")

    zone_data = df.groupby("zone")["aqi"].mean().reset_index().sort_values("aqi", ascending=True)

    fig = go.Figure(go.Bar(
        x=zone_data["aqi"],
        y=zone_data["zone"],
        orientation="h",
        marker_color="#16a085",
        hovertemplate="<b>%{y}</b><br>Zone Mean AQI: %{x:.1f}<extra></extra>",
    ))

    fig = _apply_common_layout(fig, "Zone-wise Mean AQI Distribution (Bengaluru)")
    fig.update_xaxes(title_text="Average AQI")
    fig.update_yaxes(title_text="")
    return fig


def pm25_vs_pm10_scatter(df: pd.DataFrame) -> go.Figure:
    """Scatter plot of PM2.5 vs PM10 concentrations color-coded by AQI category."""
    if df.empty or "pm25" not in df.columns or "pm10" not in df.columns:
        fig = go.Figure()
        return _apply_common_layout(fig, "PM2.5 vs PM10 Dynamics")

    # Sample if large for smooth browser rendering
    plot_df = df.sample(min(2500, len(df)), random_state=42) if len(df) > 2500 else df.copy()

    fig = px.scatter(
        plot_df,
        x="pm10",
        y="pm25",
        color="aqi_category" if "aqi_category" in plot_df.columns else None,
        color_discrete_map=CPCB_COLORS,
        hover_data=["station", "date", "aqi"],
        opacity=0.75,
        labels={"pm10": "PM10 Concentration (µg/m³)", "pm25": "PM2.5 Concentration (µg/m³)", "aqi_category": "CPCB Category"},
        title="Particulate Matter Dynamics: PM2.5 vs PM10 Concentration",
    )

    fig = _apply_common_layout(fig, "Particulate Matter Dynamics: PM2.5 vs PM10 Concentration")
    return fig


def particulate_vs_gaseous_chart(df: pd.DataFrame) -> go.Figure:
    """Grouped bar chart comparing Particulate (PM2.5) vs Gaseous (NO2) across zones."""
    if df.empty or "zone" not in df.columns or "pm25" not in df.columns or "no2" not in df.columns:
        fig = go.Figure()
        return _apply_common_layout(fig, "Particulate vs Gaseous Pollutants")

    comp = df.groupby("zone").agg({"pm25": "mean", "no2": "mean"}).reset_index()

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=comp["zone"],
        y=comp["pm25"],
        name="PM2.5 (Fine Particles)",
        marker_color="#e74c3c",
    ))
    fig.add_trace(go.Bar(
        x=comp["zone"],
        y=comp["no2"],
        name="NO2 (Vehicular Exhaust)",
        marker_color="#3498db",
    ))

    fig = _apply_common_layout(fig, "Zone Comparison: Particulate Matter (PM2.5) vs Gaseous (NO2)")
    fig.update_layout(barmode="group")
    fig.update_xaxes(title_text="Zone", tickangle=-30)
    fig.update_yaxes(title_text="Concentration (µg/m³)")
    return fig


def aqi_distribution_histogram(df: pd.DataFrame) -> go.Figure:
    """Histogram of AQI values with CPCB category threshold bands."""
    if df.empty or "aqi" not in df.columns:
        fig = go.Figure()
        return _apply_common_layout(fig, "AQI Distribution")

    fig = px.histogram(
        df,
        x="aqi",
        nbins=40,
        marginal="box",
        color_discrete_sequence=["#34495e"],
        title="Air Quality Index (AQI) Value Frequency Distribution",
    )

    # Add vertical lines for CPCB Category breakpoints
    for cat, meta in AQI_CATEGORIES.items():
        if meta["max"] < 500:
            fig.add_vline(
                x=meta["max"],
                line_dash="dot",
                line_color=meta["color"],
                annotation_text=cat,
                annotation_position="top left",
            )

    fig = _apply_common_layout(fig, "Air Quality Index (AQI) Value Frequency Distribution")
    fig.update_xaxes(title_text="Air Quality Index (AQI)")
    fig.update_yaxes(title_text="Frequency Count")
    return fig


def correlation_heatmap(df: pd.DataFrame) -> go.Figure:
    """Correlation heatmap of environmental and meteorological parameters."""
    cols = ["aqi", "pm25", "pm10", "no2", "so2", "co", "o3", "temperature", "relative_humidity", "wind_speed"]
    num_cols = [c for c in cols if c in df.columns]

    if len(num_cols) < 2:
        fig = go.Figure()
        return _apply_common_layout(fig, "Numeric Correlations")

    corr = df[num_cols].corr().round(2)

    fig = go.Figure(go.Heatmap(
        z=corr.values,
        x=corr.columns,
        y=corr.index,
        colorscale="RdBu_r",
        zmin=-1,
        zmax=1,
        text=corr.values,
        texttemplate="%{text:.2f}",
        hoverongaps=False,
    ))

    fig = _apply_common_layout(fig, "Correlation Matrix: Pollutants & Meteorological Factors")
    return fig


def station_type_chart(df: pd.DataFrame) -> go.Figure:
    """Donut chart showing monitoring station land-use classification breakdown."""
    if df.empty or "station_type" not in df.columns:
        fig = go.Figure()
        return _apply_common_layout(fig, "Station Classification")

    st_df = df.drop_duplicates(subset=["station"])
    counts = st_df["station_type"].value_counts()

    fig = go.Figure(go.Pie(
        labels=counts.index,
        values=counts.values,
        hole=0.45,
        marker=dict(colors=px.colors.qualitative.Safe),
        hovertemplate="<b>%{label}</b><br>Stations: %{value}<br>Share: %{percent}<extra></extra>",
    ))

    fig = _apply_common_layout(fig, "Monitoring Station Land-Use Classification")
    return fig


def aqi_category_chart(df: pd.DataFrame) -> go.Figure:
    """Donut chart showing CPCB AQI health classification breakdown."""
    if df.empty or "aqi_category" not in df.columns:
        fig = go.Figure()
        return _apply_common_layout(fig, "AQI Health Category Breakdown")

    counts = df["aqi_category"].value_counts()
    colors = [CPCB_COLORS.get(cat, "#7f7f7f") for cat in counts.index]

    fig = go.Figure(go.Pie(
        labels=counts.index,
        values=counts.values,
        hole=0.45,
        marker=dict(colors=colors),
        hovertemplate="<b>%{label}</b><br>Observations: %{value:,}<br>Share: %{percent}<extra></extra>",
    ))

    fig = _apply_common_layout(fig, "CPCB Air Quality Category Breakdown (% Days)")
    return fig


def meteorological_impact_chart(df: pd.DataFrame) -> go.Figure:
    """Scatter / trend of Temperature and Relative Humidity impact on AQI."""
    if df.empty or "temperature" not in df.columns or "aqi" not in df.columns:
        fig = go.Figure()
        return _apply_common_layout(fig, "Meteorological Dynamics")

    sample_df = df.sample(min(2000, len(df)), random_state=42) if len(df) > 2000 else df.copy()

    fig = px.scatter(
        sample_df,
        x="temperature",
        y="aqi",
        color="season" if "season" in sample_df.columns else None,
        hover_data=["station", "relative_humidity"],
        opacity=0.7,
        labels={"temperature": "Ambient Temperature (°C)", "aqi": "AQI", "season": "Season"},
        title="Meteorological Dynamics: Ambient Temperature vs. AQI",
    )

    fig = _apply_common_layout(fig, "Meteorological Dynamics: Ambient Temperature vs. AQI")
    return fig


def landuse_aqi_chart(df: pd.DataFrame) -> go.Figure:
    """Bar chart comparing mean AQI across station land-use environments."""
    if df.empty or "station_type" not in df.columns:
        fig = go.Figure()
        return _apply_common_layout(fig, "Land-Use Environment AQI")

    lu_data = df.groupby("station_type")["aqi"].mean().reset_index().sort_values("aqi", ascending=True)

    fig = go.Figure(go.Bar(
        x=lu_data["aqi"],
        y=lu_data["station_type"],
        orientation="h",
        marker_color="#8e44ad",
        hovertemplate="<b>%{y}</b><br>Mean AQI: %{x:.1f}<extra></extra>",
    ))

    fig = _apply_common_layout(fig, "Mean AQI by Urban Land-Use Environment")
    fig.update_xaxes(title_text="Average AQI")
    fig.update_yaxes(title_text="")
    return fig


def station_aqi_comparison_chart(df: pd.DataFrame, top_n: int = 15) -> go.Figure:
    """Horizontal bar chart comparing all active monitoring stations."""
    return top_polluted_stations_chart(df, top_n=top_n)
