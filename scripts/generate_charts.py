"""
Generate and save static analytical charts for reports and presentation.
Uses Matplotlib and Seaborn to produce publication-quality figures for Bengaluru AQI.
"""
import os
import sys
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import CHARTS_DIR
from src.data_loader import load_cleaned_data

# Set styling
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['figure.autolayout'] = True
plt.rcParams['figure.dpi'] = 150

df = load_cleaned_data()
os.makedirs(CHARTS_DIR, exist_ok=True)

# 1. Monthly AQI Trend
plt.figure(figsize=(12, 5))
monthly = df.groupby('year_month')['aqi'].mean().reset_index()
plt.plot(monthly['year_month'], monthly['aqi'], marker='o', color='#1f77b4', linewidth=2.2, markersize=5, label='Monthly Mean AQI')
plt.axhline(y=100, color='#2ca02c', linestyle='--', linewidth=1.5, label='CPCB Clean Air Limit (100)')
plt.title('Monthly Mean Air Quality Index (AQI) Trend in Bengaluru (2022 - 2024)', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Year-Month', fontsize=11)
plt.ylabel('Air Quality Index (AQI)', fontsize=11)
plt.xticks(rotation=45, ha='right')
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '01_monthly_aqi_trend.png'))
plt.close()

# 2. Criteria Pollutant Concentration Breakdown
plt.figure(figsize=(10, 5))
p_data = {
    'PM10': df['pm10'].mean(),
    'PM2.5': df['pm25'].mean(),
    'NO2': df['no2'].mean(),
    'O3': df['o3'].mean(),
    'SO2': df['so2'].mean(),
    'CO (x10)': df['co'].mean() * 10,
}
p_series = pd.Series(p_data).sort_values(ascending=True)
bars = plt.barh(p_series.index, p_series.values, color='#2ca02c')
plt.title('Criteria Pollutants Mean Concentrations in Bengaluru Ambient Air', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Concentration (µg/m³, CO in mg/m³ × 10)', fontsize=11)
plt.ylabel('Criteria Pollutant', fontsize=11)
for bar in bars:
    w = bar.get_width()
    plt.text(w + 1.0, bar.get_y() + bar.get_height()/2, f'{w:.1f}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '02_pollutant_concentration_breakdown.png'))
plt.close()

# 3. Top 10 Most Polluted Stations by AQI
plt.figure(figsize=(10, 6))
top_st = df.groupby('station')['aqi'].mean().reset_index().sort_values('aqi', ascending=False).head(10)
top_st = top_st.sort_values('aqi', ascending=True)
bars = plt.barh(top_st['station'], top_st['aqi'], color='#d62728')
plt.title('Top 10 Most Polluted Monitoring Stations in Bengaluru (Mean AQI)', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Average AQI', fontsize=11)
plt.ylabel('Monitoring Station', fontsize=11)
for bar in bars:
    w = bar.get_width()
    plt.text(w + 1.0, bar.get_y() + bar.get_height()/2, f'{w:.1f}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '03_top_polluted_stations.png'))
plt.close()

# 4. Top 10 Stations by Non-Attainment / Exceedance Days
plt.figure(figsize=(10, 6))
exceed_st = df[df['aqi'] > 100].groupby('station').size().reset_index(name='exceed_days')
exceed_st = exceed_st.sort_values('exceed_days', ascending=False).head(10).sort_values('exceed_days', ascending=True)
bars = plt.barh(exceed_st['station'], exceed_st['exceed_days'], color='#ff7f0e')
plt.title('Top 10 Monitoring Stations by Non-Attainment Days (AQI > 100)', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Total Non-Attainment Days', fontsize=11)
plt.ylabel('Monitoring Station', fontsize=11)
for bar in bars:
    w = bar.get_width()
    plt.text(w + 5, bar.get_y() + bar.get_height()/2, f'{w:,}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '04_top_stations_exceedance_days.png'))
plt.close()

# 5. Zone-wise AQI Distribution
plt.figure(figsize=(10, 5))
zone_rev = df.groupby('zone')['aqi'].mean().reset_index().sort_values('aqi', ascending=True)
bars = plt.barh(zone_rev['zone'], zone_rev['aqi'], color='#17becf')
plt.title('Zone-wise Mean AQI Distribution across Greater Bengaluru', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Average AQI', fontsize=11)
plt.ylabel('BBMP / Urban Zone', fontsize=11)
for bar in bars:
    w = bar.get_width()
    plt.text(w + 1.0, bar.get_y() + bar.get_height()/2, f'{w:.1f}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '05_zone_wise_aqi_distribution.png'))
plt.close()

# 6. PM2.5 vs PM10 Scatter Plot
plt.figure(figsize=(10, 6))
sample_scatter = df.sample(min(3000, len(df)), random_state=42)
sns.scatterplot(
    data=sample_scatter,
    x='pm10',
    y='pm25',
    hue='aqi_category',
    palette={'Good': '#2ca02c', 'Satisfactory': '#8fce00', 'Moderate': '#ffbb33', 'Poor': '#ff7f0e', 'Very Poor': '#d62728'},
    alpha=0.75,
    s=45,
)
plt.title('Particulate Dynamics: PM10 vs PM2.5 Concentrations across Bengaluru', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('PM10 Concentration (µg/m³)', fontsize=11)
plt.ylabel('PM2.5 Concentration (µg/m³)', fontsize=11)
plt.legend(title='CPCB AQI Category', bbox_to_anchor=(1.05, 1), loc='upper left')
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '06_pm25_vs_pm10_scatter.png'))
plt.close()

# 7. Particulate vs Gaseous Comparison by Zone
plt.figure(figsize=(11, 5))
comp = df.groupby('zone').agg({'pm25': 'mean', 'no2': 'mean'}).reset_index()
x = np.arange(len(comp))
width = 0.35
plt.bar(x - width/2, comp['pm25'], width, label='PM2.5 (Fine Particulate)', color='#e74c3c')
plt.bar(x + width/2, comp['no2'], width, label='NO2 (Vehicular Exhaust)', color='#3498db')
plt.xticks(x, comp['zone'], rotation=25, ha='right')
plt.title('Zone Comparison: Particulate Matter (PM2.5) vs Gaseous Pollutant (NO2)', fontsize=14, fontweight='bold', pad=15)
plt.ylabel('Concentration (µg/m³)', fontsize=11)
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '07_particulate_vs_gaseous_comparison.png'))
plt.close()

# 8. AQI Distribution Histogram
plt.figure(figsize=(10, 5))
sns.histplot(df['aqi'], bins=40, kde=True, color='#4c72b0')
plt.axvline(50, color='#2ca02c', linestyle=':', label='Good (0-50)')
plt.axvline(100, color='#8fce00', linestyle='--', label='Satisfactory (51-100)')
plt.axvline(200, color='#ffbb33', linestyle='-.', label='Moderate (101-200)')
plt.title('Air Quality Index (AQI) Frequency Distribution in Bengaluru', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Air Quality Index (AQI)', fontsize=11)
plt.ylabel('Frequency (Station-Days)', fontsize=11)
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '08_aqi_distribution_histogram.png'))
plt.close()

# 9. Correlation Heatmap
plt.figure(figsize=(8, 6))
num_cols = ['aqi', 'pm25', 'pm10', 'no2', 'so2', 'co', 'o3', 'temperature', 'relative_humidity', 'wind_speed']
corr = df[[c for c in num_cols if c in df.columns]].corr()
sns.heatmap(corr, annot=True, cmap='coolwarm', fmt='.2f', vmin=-1, vmax=1, linewidths=0.5)
plt.title('Correlation Matrix of Environmental & Meteorological Parameters', fontsize=14, fontweight='bold', pad=15)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '09_correlation_heatmap.png'))
plt.close()

# 10. Monitoring Station Classification Breakdown
plt.figure(figsize=(7, 7))
st_meta = df.drop_duplicates(subset=['station'])
type_counts = st_meta['station_type'].value_counts()
plt.pie(type_counts, labels=type_counts.index, autopct='%1.1f%%', startangle=140, colors=sns.color_palette('Set2'))
plt.title('Monitoring Station Land-Use Classification (15 CAAQMS)', fontsize=14, fontweight='bold', pad=15)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '10_station_type_distribution.png'))
plt.close()

# 11. AQI Category Breakdown
plt.figure(figsize=(7, 7))
cat_counts = df['aqi_category'].value_counts()
colors = {'Good': '#2ca02c', 'Satisfactory': '#8fce00', 'Moderate': '#f1c40f', 'Poor': '#e67e22', 'Very Poor': '#e74c3c', 'Severe': '#8e44ad'}
pie_colors = [colors.get(c, '#7f7f7f') for c in cat_counts.index]
plt.pie(cat_counts, labels=cat_counts.index, autopct='%1.1f%%', startangle=140, colors=pie_colors)
plt.title('CPCB Air Quality Category Compliance Breakdown (% Observations)', fontsize=14, fontweight='bold', pad=15)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '11_aqi_category_breakdown.png'))
plt.close()

print(f"Generated 11 static charts in {CHARTS_DIR}")
