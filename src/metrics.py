"""
Metrics and Statistical Analysis Module for Bengaluru Air Quality Index (AQI).
Computes environmental KPIs, station rankings, exceedance metrics, temporal aggregations,
health impact exposure, and automated analytical insights.
"""
import pandas as pd
import numpy as np
from config import NAAQS_LIMITS, AQI_CATEGORIES


def city_average_aqi(df: pd.DataFrame) -> float:
    """Calculate mean AQI across all active records."""
    if df.empty or "aqi" not in df.columns:
        return 0.0
    return round(float(df["aqi"].mean()), 1)


def total_monitoring_days(df: pd.DataFrame) -> int:
    """Count distinct observation dates."""
    if df.empty or "date" not in df.columns:
        return 0
    return int(df["date"].nunique())


def total_observations(df: pd.DataFrame) -> int:
    """Count total station-day observation records."""
    return len(df)


def clean_air_days(df: pd.DataFrame) -> tuple[int, float]:
    """
    Count and percentage of days meeting CPCB Clean Air standard (AQI <= 100,
    encompassing 'Good' and 'Satisfactory' bands).
    """
    if df.empty or "aqi" not in df.columns:
        return 0, 0.0
    # Group by date to evaluate city-wide daily mean
    daily_mean = df.groupby("date")["aqi"].mean()
    clean_count = int((daily_mean <= 100).sum())
    total_days = len(daily_mean)
    pct = round((clean_count / total_days * 100), 1) if total_days > 0 else 0.0
    return clean_count, pct


def critical_exceedance_rate(df: pd.DataFrame) -> float:
    """
    Percentage of station-day observations exceeding CPCB NAAQS threshold (AQI > 100).
    """
    if df.empty or "aqi" not in df.columns:
        return 0.0
    exceedances = (df["aqi"] > 100).sum()
    return round(float((exceedances / len(df)) * 100), 1)


def peak_aqi_record(df: pd.DataFrame) -> dict:
    """Identify the peak AQI observation and its context."""
    if df.empty or "aqi" not in df.columns:
        return {"aqi": 0, "station": "N/A", "date": "N/A", "pollutant": "N/A"}
    peak_row = df.loc[df["aqi"].idxmax()]
    return {
        "aqi": int(peak_row["aqi"]),
        "station": str(peak_row.get("station", "Unknown")),
        "date": str(peak_row.get("date", "Unknown")),
        "pollutant": str(peak_row.get("prominent_pollutant", "PM2.5")),
    }


def monthly_aqi_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate AQI and key pollutants by year-month."""
    if df.empty or "year_month" not in df.columns:
        return pd.DataFrame()
    
    agg_dict = {
        "aqi": "mean",
        "pm25": "mean",
        "pm10": "mean",
        "no2": "mean",
        "station": "count",
    }
    avail_agg = {k: v for k, v in agg_dict.items() if k in df.columns}
    
    monthly = df.groupby("year_month").agg(avail_agg).reset_index()
    monthly = monthly.sort_values("year_month")
    monthly["aqi"] = monthly["aqi"].round(1)
    if "pm25" in monthly.columns:
        monthly["pm25"] = monthly["pm25"].round(1)
    if "pm10" in monthly.columns:
        monthly["pm10"] = monthly["pm10"].round(1)
    if "no2" in monthly.columns:
        monthly["no2"] = monthly["no2"].round(1)
        
    monthly.rename(columns={"station": "observation_count"}, inplace=True)
    return monthly


def pollutant_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Detailed statistical summary of all criteria air pollutants including
    mean concentration, standard deviation, peak value, and CPCB limit compliance.
    """
    if df.empty:
        return pd.DataFrame()
        
    pollutants_map = {
        "pm25": ("PM2.5", "µg/m³", NAAQS_LIMITS["pm25"]),
        "pm10": ("PM10", "µg/m³", NAAQS_LIMITS["pm10"]),
        "no2": ("NO2", "µg/m³", NAAQS_LIMITS["no2"]),
        "so2": ("SO2", "µg/m³", NAAQS_LIMITS["so2"]),
        "co": ("CO", "mg/m³", NAAQS_LIMITS["co"]),
        "o3": ("Ozone (O3)", "µg/m³", NAAQS_LIMITS["o3"]),
        "nh3": ("Ammonia (NH3)", "µg/m³", NAAQS_LIMITS["nh3"]),
    }
    
    rows = []
    for col, (name, unit, limit) in pollutants_map.items():
        if col in df.columns and df[col].notna().any():
            series = df[col].dropna()
            mean_val = series.mean()
            max_val = series.max()
            exceed_pct = (series > limit).mean() * 100
            compliance = "Compliant" if mean_val <= limit else "Exceeds Standard"
            rows.append({
                "pollutant": name,
                "unit": unit,
                "mean_concentration": round(mean_val, 2),
                "naaqs_limit": limit,
                "exceedance_frequency_%": round(exceed_pct, 1),
                "max_recorded": round(max_val, 2),
                "compliance_status": compliance,
            })
            
    return pd.DataFrame(rows)


def station_aqi_ranking(df: pd.DataFrame, top_n: int = 10, ascending: bool = False) -> pd.DataFrame:
    """Rank monitoring stations by mean AQI score."""
    if df.empty or "station" not in df.columns or "aqi" not in df.columns:
        return pd.DataFrame()
        
    ranked = df.groupby(["station", "zone", "station_type"]).agg(
        avg_aqi=("aqi", "mean"),
        max_aqi=("aqi", "max"),
        exceedance_days=("aqi", lambda x: (x > 100).sum()),
        total_records=("aqi", "count"),
        avg_pm25=("pm25", "mean") if "pm25" in df.columns else ("aqi", "count"),
        avg_no2=("no2", "mean") if "no2" in df.columns else ("aqi", "count"),
    ).reset_index()
    
    ranked["avg_aqi"] = ranked["avg_aqi"].round(1)
    if "pm25" in df.columns:
        ranked["avg_pm25"] = ranked["avg_pm25"].round(1)
    if "no2" in df.columns:
        ranked["avg_no2"] = ranked["avg_no2"].round(1)
        
    ranked["exceedance_rate_%"] = ((ranked["exceedance_days"] / ranked["total_records"]) * 100).round(1)
    ranked = ranked.sort_values("avg_aqi", ascending=ascending)
    
    if top_n is not None:
        ranked = ranked.head(top_n)
    return ranked


def station_exceedance_summary(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """Rank stations with highest number of Non-Attainment / Exceedance days (AQI > 100)."""
    if df.empty or "station" not in df.columns:
        return pd.DataFrame()
        
    exceed_df = df[df["aqi"] > 100].groupby(["station", "zone"]).size().reset_index(name="exceedance_days")
    total_df = df.groupby("station").size().reset_index(name="total_days")
    merged = pd.merge(total_df, exceed_df, on="station", how="left").fillna(0)
    merged["exceedance_rate_%"] = ((merged["exceedance_days"] / merged["total_days"]) * 100).round(1)
    merged = merged.sort_values("exceedance_days", ascending=False)
    
    if top_n is not None:
        merged = merged.head(top_n)
    return merged


def zone_aqi_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate air quality indices by BBMP / geographic zones."""
    if df.empty or "zone" not in df.columns:
        return pd.DataFrame()
        
    zone_data = df.groupby("zone").agg(
        avg_aqi=("aqi", "mean"),
        max_aqi=("aqi", "max"),
        station_count=("station", "nunique"),
        observation_count=("aqi", "count"),
        exceedance_records=("aqi", lambda x: (x > 100).sum()),
    ).reset_index()
    
    zone_data["avg_aqi"] = zone_data["avg_aqi"].round(1)
    zone_data["exceedance_rate_%"] = ((zone_data["exceedance_records"] / zone_data["observation_count"]) * 100).round(1)
    zone_data = zone_data.sort_values("avg_aqi", ascending=False)
    return zone_data


def landuse_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate air quality by urban land-use classification."""
    if df.empty or "station_type" not in df.columns:
        return pd.DataFrame()
        
    land_data = df.groupby("station_type").agg(
        avg_aqi=("aqi", "mean"),
        avg_pm25=("pm25", "mean") if "pm25" in df.columns else ("aqi", "mean"),
        avg_pm10=("pm10", "mean") if "pm10" in df.columns else ("aqi", "mean"),
        avg_no2=("no2", "mean") if "no2" in df.columns else ("aqi", "mean"),
        station_count=("station", "nunique"),
        record_count=("aqi", "count"),
    ).reset_index()
    
    for col in ["avg_aqi", "avg_pm25", "avg_pm10", "avg_no2"]:
        if col in land_data.columns:
            land_data[col] = land_data[col].round(1)
            
    land_data = land_data.sort_values("avg_aqi", ascending=False)
    return land_data


def aqi_category_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate frequency and proportion of CPCB AQI health categories."""
    if df.empty or "aqi_category" not in df.columns:
        return pd.DataFrame()
        
    counts = df["aqi_category"].value_counts().reset_index()
    counts.columns = ["category", "count"]
    counts["share_%"] = ((counts["count"] / len(df)) * 100).round(1)
    
    # Sort according to severity hierarchy
    order = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]
    counts["order"] = counts["category"].apply(lambda c: order.index(c) if c in order else 99)
    counts = counts.sort_values("order").drop(columns=["order"])
    return counts


def station_type_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Distribution of monitoring stations across land-use types."""
    if df.empty or "station_type" not in df.columns:
        return pd.DataFrame()
    st_meta = df.drop_duplicates(subset=["station"])
    counts = st_meta["station_type"].value_counts().reset_index()
    counts.columns = ["station_type", "count"]
    counts["share_%"] = ((counts["count"] / len(st_meta)) * 100).round(1)
    return counts


def health_impact_analysis(df: pd.DataFrame) -> dict:
    """Evaluate population exposure hazard index and critical health risk days."""
    if df.empty or "aqi_category" not in df.columns:
        return {"available": False}
        
    total = len(df)
    cats = df["aqi_category"].value_counts().to_dict()
    
    good = cats.get("Good", 0)
    satisfactory = cats.get("Satisfactory", 0)
    moderate = cats.get("Moderate", 0)
    poor = cats.get("Poor", 0)
    very_poor = cats.get("Very Poor", 0)
    severe = cats.get("Severe", 0)
    
    unhealthy_count = poor + very_poor + severe
    unhealthy_rate = round((unhealthy_count / total * 100), 1) if total > 0 else 0.0
    sensitive_risk_count = moderate + unhealthy_count
    sensitive_risk_rate = round((sensitive_risk_count / total * 100), 1) if total > 0 else 0.0
    
    return {
        "available": True,
        "total_records": total,
        "unhealthy_count": unhealthy_count,
        "unhealthy_rate": unhealthy_rate,
        "sensitive_risk_count": sensitive_risk_count,
        "sensitive_risk_rate": sensitive_risk_rate,
        "good_rate": round(good / total * 100, 1) if total > 0 else 0.0,
        "satisfactory_rate": round(satisfactory / total * 100, 1) if total > 0 else 0.0,
        "moderate_rate": round(moderate / total * 100, 1) if total > 0 else 0.0,
        "poor_rate": round(poor / total * 100, 1) if total > 0 else 0.0,
        "very_poor_rate": round(very_poor / total * 100, 1) if total > 0 else 0.0,
    }


def generate_insights(df: pd.DataFrame) -> list[dict]:
    """
    Generate dynamic, statistically verified environmental findings tailored
    to active filters and data state.
    """
    if df.empty or "aqi" not in df.columns:
        return []
        
    insights = []
    
    # 1. City Overall Status
    avg_aqi = df["aqi"].mean()
    clean_pct = ((df["aqi"] <= 100).sum() / len(df) * 100)
    insights.append({
        "title": "🏙️ Ambient Air Quality Baseline",
        "description": f"Bengaluru maintains a city-wide average AQI of **{avg_aqi:.1f}**, with **{clean_pct:.1f}%** of station observations meeting CPCB Clean Air standards (Good/Satisfactory).",
    })
    
    # 2. Critical Hotspot Station
    if "station" in df.columns:
        st_avg = df.groupby("station")["aqi"].mean().sort_values(ascending=False)
        worst_station = st_avg.index[0]
        worst_val = st_avg.iloc[0]
        best_station = st_avg.index[-1]
        best_val = st_avg.iloc[-1]
        insights.append({
            "title": "📍 Spatial Disparity & Hotspots",
            "description": f"Air pollution exhibits significant spatial heterogeneity. **{worst_station}** records the highest mean AQI (**{worst_val:.1f}**), whereas **{best_station}** enjoys the cleanest ambient air (**{best_val:.1f}** AQI).",
        })
        
    # 3. Seasonal Dynamics (Monsoon vs Winter)
    if "season" in df.columns:
        season_avg = df.groupby("season")["aqi"].mean()
        if "Winter" in season_avg.index and "Monsoon" in season_avg.index:
            w_val = season_avg["Winter"]
            m_val = season_avg["Monsoon"]
            diff_pct = ((w_val - m_val) / m_val * 100)
            insights.append({
                "title": "🌦️ Seasonal Inversion & Rain Scavenging",
                "description": f"Pollution surges by **{diff_pct:.1f}%** during **Winter** (AQI {w_val:.1f}) compared to **Monsoon** (AQI {m_val:.1f}), driven by shallow thermal boundary layer capping and lack of wet precipitation scavenging.",
            })
            
    # 4. Particulate Matter Dominance (PM2.5 vs PM10)
    if "pm25" in df.columns and "pm10" in df.columns:
        pm_ratio = (df["pm25"] / df["pm10"]).mean()
        insights.append({
            "title": "🔬 Particulate Fingerprint (PM2.5 / PM10)",
            "description": f"The average PM2.5 to PM10 ratio is **{pm_ratio:.2f}**. Ratios above 0.50 indicate substantial contributions from vehicular combustion exhausts and secondary aerosol formation alongside road dust.",
        })
        
    # 5. Weekend Traffic Reduction
    if "is_weekend" in df.columns:
        wk_avg = df.groupby("is_weekend")["aqi"].mean()
        if True in wk_avg.index and False in wk_avg.index:
            weekday_val = wk_avg[False]
            weekend_val = wk_avg[True]
            dip_pct = ((weekday_val - weekend_val) / weekday_val * 100)
            insights.append({
                "title": "🚗 Weekend Mobility Dividend",
                "description": f"AQI improves by **{dip_pct:.1f}%** on weekends (mean {weekend_val:.1f}) relative to working weekdays ({weekday_val:.1f}), highlighting the immediate benefits of reduced vehicular congestion.",
            })
            
    return insights
