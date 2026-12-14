"""
Calculate and display comprehensive summary metrics for Bengaluru AQI.
Prints formatted executive summary table and key environmental indicators.
"""
import os
import sys

# Ensure UTF-8 output
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.data_loader import load_cleaned_data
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
    aqi_category_distribution,
)


def main():
    df = load_cleaned_data()
    clean_count, clean_pct = clean_air_days(df)
    peak = peak_aqi_record(df)

    print("\n" + "=" * 65)
    print("      BENGALURU AIR QUALITY INDEX (AQI) EXECUTIVE SUMMARY")
    print("=" * 65)
    print(f"Total Observation Records       : {total_observations(df):,}")
    print(f"Distinct Monitoring Days       : {total_monitoring_days(df):,} days")
    print(f"City-wide Average AQI           : {city_average_aqi(df):.1f}")
    print(f"Clean Air Days (AQI <= 100)     : {clean_count:,} ({clean_pct:.1f}%)")
    print(f"Critical Exceedance Rate        : {critical_exceedance_rate(df):.1f}%")
    print(f"Peak Recorded AQI               : {peak['aqi']} at {peak['station']} ({peak['date']})")
    print("=" * 65)

    print("\n--- TOP 5 MOST POLLUTED MONITORING STATIONS ---")
    top_st = station_aqi_ranking(df, top_n=5)
    for _, row in top_st.iterrows():
        print(f"  • {row['station']:<35} | Avg AQI: {row['avg_aqi']:>5.1f} | Exceedance: {row['exceedance_rate_%']:>5.1f}%")

    print("\n--- ZONE-WISE AIR QUALITY SUMMARY ---")
    zones = zone_aqi_summary(df)
    for _, row in zones.iterrows():
        print(f"  • {row['zone']:<25} | Mean AQI: {row['avg_aqi']:>5.1f} | Stations: {row['station_count']}")

    print("\n--- CPCB AQI CATEGORY BREAKDOWN ---")
    cats = aqi_category_distribution(df)
    for _, row in cats.iterrows():
        print(f"  • {row['category']:<16} : {row['count']:>6,} records ({row['share_%']:>5.1f}%)")

    print("\n--- CRITERIA POLLUTANTS STATUS (NAAQS) ---")
    pol = pollutant_summary(df)
    for _, row in pol.iterrows():
        print(f"  • {row['pollutant']:<15} : Mean {row['mean_concentration']:>6.2f} {row['unit']:<8} (Limit: {row['naaqs_limit']}) -> {row['compliance_status']}")
    print("=" * 65 + "\n")


if __name__ == "__main__":
    main()
