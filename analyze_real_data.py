"""
Real Data Analysis Script for Medical Prioritization System
Processes BE9 (environmental) and BM9 (medical) datasets
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')
from datetime import datetime
import os

print("="*80)
print("MEDICAL PRIORITIZATION SYSTEM - REAL DATA ANALYSIS")
print("="*80)

# Load the datasets
print("\n[1/6] Loading datasets...")
medical_df = pd.read_csv('Data/BM9Cleaned.csv')
environmental_df = pd.read_csv('Data/BE9Cleaned.csv')

print(f"✓ Medical dataset: {len(medical_df)} patients")
print(f"✓ Environmental dataset: {len(environmental_df)} location records")

# Data exploration
print("\n[2/6] Exploring data quality...")
print("\nMedical Data - Missing Values:")
medical_missing = medical_df.isnull().sum()
print(medical_missing[medical_missing > 0])

print("\nMedical Data - 'unknown' values in injury_severity_score:")
unknown_count = (medical_df['injury_severity_score'] == 'unknown').sum()
print(f"Count: {unknown_count}")

print("\nEnvironmental Data - Missing Values:")
env_missing = environmental_df.isnull().sum()
print(env_missing[env_missing > 0] if env_missing.sum() > 0 else "None")

# Clean and prepare data
print("\n[3/6] Cleaning and preparing data...")

# Handle 'unknown' in injury_severity_score
medical_df['injury_severity_score'] = pd.to_numeric(
    medical_df['injury_severity_score'], 
    errors='coerce'
)

# Impute missing injury_severity_score based on bleeding_level
def impute_injury_severity(row):
    if pd.isna(row['injury_severity_score']):
        # Use bleeding level as proxy (normalize to 0-1 range)
        return row['bleeding_level'] / 10.0
    return row['injury_severity_score']

medical_df['injury_severity_score'] = medical_df.apply(impute_injury_severity, axis=1)

# Convert boolean columns
medical_df['fever_flag'] = medical_df['fever_flag'].astype(str).str.lower() == 'true'
medical_df['infection_risk_flag'] = medical_df['infection_risk_flag'].astype(str).str.lower() == 'true'
medical_df['treatment_given_flag'] = medical_df['treatment_given_flag'].astype(str).str.lower() == 'true'

environmental_df['accessibility_blocked_flag'] = environmental_df['accessibility_blocked_flag'].astype(str).str.lower() == 'true'
environmental_df['power_availability_flag'] = environmental_df['power_availability_flag'].astype(str).str.lower() == 'true'

print("✓ Data cleaning completed")

# Feature Engineering
print("\n[4/6] Engineering features...")

# Medical Features
medical_df['urgency_score'] = (
    medical_df['injury_severity_score'] * 0.4 +
    (1 - medical_df['vitals_stability_score']) * 0.3 +
    (medical_df['bleeding_level'] / 10.0) * 0.2 +
    medical_df['infection_risk_flag'].astype(int) * 0.1
)

medical_df['critical_flag'] = (
    (medical_df['injury_severity_score'] > 0.7) |
    (medical_df['bleeding_level'] > 7) |
    (medical_df['consciousness_level'] < 4) |
    (medical_df['vitals_stability_score'] < 0.3)
).astype(int)

# Age vulnerability (U-shaped curve)
medical_df['age_vulnerability'] = np.where(
    (medical_df['age_years'] < 18) | (medical_df['age_years'] > 60),
    1.0,
    np.where((medical_df['age_years'] < 25) | (medical_df['age_years'] > 50), 0.5, 0.0)
)

# Combine infection risk factors
medical_df['infection_risk_composite'] = (
    medical_df['infection_risk_flag'].astype(int) * 0.4 +
    medical_df['fever_flag'].astype(int) * 0.3 +
    medical_df['disease_symptom_score'] * 0.3
)

print("✓ Feature engineering completed")

# Merge datasets - MANY-TO-ONE (Many patients to One camp)
print("\n[5/6] Merging medical and environmental data...")
print("   Join type: MANY-TO-ONE (Many patients → One camp)")
print(f"   MANY side (BM9Cleaned): {len(medical_df)} patients")

# IMPORTANT: BE9Cleaned contains time-series environmental data for same camp
# We need to aggregate to ONE row per camp for proper MANY-TO-ONE join
print(f"   ONE side (BE9Cleaned - raw): {len(environmental_df)} time-series records")

# Aggregate environmental data to get ONE record per camp
environmental_agg = environmental_df.groupby('camp_id').agg({
    'communication_delay_minutes': 'mean',
    'disease_risk_score': 'mean',
    'distance_to_medical_point_km': 'mean',
    'evacuation_time_minutes': 'mean',
    'humidity_pct': 'mean',
    'medical_supply_units': 'mean',
    'staff_available_count': 'mean',
    'supply_condition_score': 'mean',
    'terrain_medical_access': 'mean',
    'terrain_type': lambda x: x.mode()[0] if len(x.mode()) > 0 else x.iloc[0],  # Most common terrain
    'wind_speed_kmph': 'mean',
    'rain_probability': 'mean',
    'accessibility_blocked_flag': lambda x: x.any(),  # True if blocked at any time
    'power_availability_flag': lambda x: x.any()  # True if power available at any time
}).reset_index()

print(f"   ONE side (aggregated): {len(environmental_agg)} unique camps")

# Calculate additional environmental features on aggregated data
environmental_agg['terrain_difficulty'] = environmental_agg['terrain_type'].map({
    'rocky': 0.8,
    'swamp': 0.9,
    'forest': 0.6,
    'beach': 0.4
}).fillna(0.5)

environmental_agg['response_capability'] = (
    (1 - environmental_agg['accessibility_blocked_flag'].astype(int)) * 0.3 +
    environmental_agg['terrain_medical_access'] * 0.3 +
    (1 - environmental_agg['communication_delay_minutes'] / 30.0).clip(0, 1) * 0.2 +
    environmental_agg['power_availability_flag'].astype(int) * 0.2
)

environmental_agg['resource_stress'] = (
    (1 - environmental_agg['supply_condition_score']) * 0.4 +
    (1 - environmental_agg['medical_supply_units'] / 50.0).clip(0, 1) * 0.3 +
    (1 - environmental_agg['staff_available_count'] / 5.0).clip(0, 1) * 0.3
)

environmental_agg['weather_severity'] = (
    environmental_agg['rain_probability'] * 0.4 +
    (environmental_agg['humidity_pct'] / 100.0) * 0.3 +
    (environmental_agg['wind_speed_kmph'] / 40.0).clip(0, 1) * 0.3
)

# Now perform MANY-TO-ONE join
merged_df = medical_df.merge(
    environmental_agg, 
    on='camp_id', 
    how='left',  # Preserve ALL patient records
    validate='many_to_one'  # Enforce MANY-TO-ONE relationship
)

print(f"✓ Merged dataset: {len(merged_df)} records")
print(f"✓ Row count preserved: {len(merged_df)} == {len(medical_df)} ✓")

# Verify join correctness
if len(merged_df) != len(medical_df):
    print("⚠️  WARNING: Row count changed! This should not happen with many-to-one join.")
else:
    print("✓ Join validation passed: Each patient has their camp's environmental data")

# Calculate total risk score
merged_df['total_risk_score'] = (
    merged_df['urgency_score'] * 0.5 +
    (1 - merged_df['response_capability']) * 0.25 +
    merged_df['resource_stress'] * 0.25
)

# Assign priority levels
def assign_priority(risk_score):
    if risk_score >= 0.7:
        return 'CRITICAL'
    elif risk_score >= 0.5:
        return 'URGENT'
    elif risk_score >= 0.3:
        return 'MODERATE'
    else:
        return 'STABLE'

merged_df['predicted_priority'] = merged_df['total_risk_score'].apply(assign_priority)

print("\n[6/6] Generating analysis results...")

# Summary Statistics
print("\n" + "="*80)
print("PRIORITY DISTRIBUTION")
print("="*80)
priority_dist = merged_df['predicted_priority'].value_counts().sort_index()
for priority, count in priority_dist.items():
    percentage = (count / len(merged_df)) * 100
    print(f"{priority:12} : {count:3} patients ({percentage:5.1f}%)")

# Critical patients
print("\n" + "="*80)
print("TOP 10 CRITICAL PATIENTS")
print("="*80)
critical_patients = merged_df.nlargest(10, 'total_risk_score')[
    ['patient_id', 'injury_type', 'injury_severity_score', 'consciousness_level', 
     'bleeding_level', 'vitals_stability_score', 'urgency_score', 'total_risk_score', 'predicted_priority']
]
print(critical_patients.to_string(index=False))

# Risk Factor Analysis
print("\n" + "="*80)
print("KEY RISK FACTORS")
print("="*80)
print(f"\nPatients with high injury severity (>0.7): {(merged_df['injury_severity_score'] > 0.7).sum()}")
print(f"Patients with severe bleeding (>7): {(merged_df['bleeding_level'] > 7).sum()}")
print(f"Patients with low consciousness (<4): {(merged_df['consciousness_level'] < 4).sum()}")
print(f"Patients with unstable vitals (<0.3): {(merged_df['vitals_stability_score'] < 0.3).sum()}")
print(f"Patients with infection risk: {merged_df['infection_risk_flag'].sum()}")
print(f"Patients with fever: {merged_df['fever_flag'].sum()}")
print(f"Immobile patients: {(merged_df['mobility_status'] == 'immobile').sum()}")

# Terrain Impact
print("\n" + "="*80)
print("TERRAIN IMPACT ON EVACUATION")
print("="*80)
terrain_analysis = merged_df.groupby('terrain_type').agg({
    'evacuation_time_minutes': 'mean',
    'terrain_medical_access': 'mean',
    'total_risk_score': 'mean',
    'patient_id': 'count'
}).round(2)
terrain_analysis.columns = ['Avg_Evac_Time', 'Medical_Access', 'Avg_Risk_Score', 'Patient_Count']
print(terrain_analysis)

# Resource Analysis
print("\n" + "="*80)
print("RESOURCE AVAILABILITY")
print("="*80)
print(f"Average medical supplies: {environmental_df['medical_supply_units'].mean():.1f} units")
print(f"Average staff available: {environmental_df['staff_available_count'].mean():.1f}")
print(f"Average supply condition score: {environmental_df['supply_condition_score'].mean():.2f}")
print(f"Locations with blocked access: {environmental_df['accessibility_blocked_flag'].sum()}")
print(f"Locations with power: {environmental_df['power_availability_flag'].sum()}")

# Export results
print("\n" + "="*80)
print("EXPORTING RESULTS")
print("="*80)

# Create output directory
os.makedirs('outputs', exist_ok=True)

# Export prioritized patient list
output_file = 'outputs/prioritized_patients.csv'
merged_df_sorted = merged_df.sort_values('total_risk_score', ascending=False)
export_columns = [
    'patient_id', 'camp_id', 'predicted_priority', 'total_risk_score',
    'injury_type', 'injury_severity_score', 'bleeding_level', 'consciousness_level',
    'vitals_stability_score', 'mobility_status', 'age_years', 'gender',
    'urgency_score', 'infection_risk_composite', 'age_vulnerability',
    'evacuation_time_minutes', 'terrain_type', 'response_capability',
    'resource_stress', 'medical_supply_units', 'staff_available_count'
]
merged_df_sorted[export_columns].to_csv(output_file, index=False)
print(f"✓ Prioritized patients: {output_file}")

# Export critical patients only
critical_file = 'outputs/critical_patients_report.csv'
critical_df = merged_df_sorted[merged_df_sorted['predicted_priority'] == 'CRITICAL']
critical_df[export_columns].to_csv(critical_file, index=False)
print(f"✓ Critical patients report: {critical_file}")

# Export summary statistics
summary_file = 'outputs/analysis_summary.txt'
with open(summary_file, 'w') as f:
    f.write("MEDICAL PRIORITIZATION ANALYSIS SUMMARY\n")
    f.write("=" * 80 + "\n\n")
    f.write(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    f.write(f"Total Patients: {len(merged_df)}\n\n")
    
    f.write("PRIORITY DISTRIBUTION:\n")
    for priority, count in priority_dist.items():
        percentage = (count / len(merged_df)) * 100
        f.write(f"  {priority:12} : {count:3} ({percentage:5.1f}%)\n")
    
    f.write("\n" + "="*80 + "\n")
    f.write("CRITICAL INSIGHTS:\n")
    f.write(f"  • Highest risk score: {merged_df['total_risk_score'].max():.3f}\n")
    f.write(f"  • Average risk score: {merged_df['total_risk_score'].mean():.3f}\n")
    f.write(f"  • Patients needing immediate attention: {(merged_df['predicted_priority'] == 'CRITICAL').sum()}\n")
    f.write(f"  • Patients with infection risk: {merged_df['infection_risk_flag'].sum()}\n")
    f.write(f"  • Immobile patients: {(merged_df['mobility_status'] == 'immobile').sum()}\n")
    
print(f"✓ Summary report: {summary_file}")

print("\n" + "="*80)
print("ANALYSIS COMPLETE!")
print("="*80)
print("\nKey outputs generated:")
print("  1. outputs/prioritized_patients.csv - All patients ranked by risk")
print("  2. outputs/critical_patients_report.csv - Critical patients only")
print("  3. outputs/analysis_summary.txt - Summary statistics")
print("\nRecommendations:")
print("  • Focus immediate resources on CRITICAL priority patients")
print(f"  • {(merged_df['predicted_priority'] == 'CRITICAL').sum()} patients require urgent intervention")
print(f"  • Consider terrain challenges: {(environmental_df['terrain_type'] == 'swamp').sum()} swamp locations have longest evacuation times")
print(f"  • Resource allocation needed: {(environmental_df['medical_supply_units'] < 20).sum()} locations with low supplies")
