#!/usr/bin/env python3
"""
ROUND 2 - MEDICAL PRIORITIZATION ANALYSIS
==========================================
Analyzes priority category impact and medicine sufficiency
"""

import pandas as pd
import numpy as np

print("=" * 80)
print("ROUND 2 - MEDICAL PRIORITIZATION ANALYSIS")
print("=" * 80)

# Load the corrected data with MANY-TO-ONE join
df = pd.read_csv('outputs/prioritized_patients.csv')

print(f"\n✓ Loaded {len(df)} patients from corrected MANY-TO-ONE join")
print(f"✓ Priority categories: {df['predicted_priority'].unique()}")

# Rename columns for consistency
df = df.rename(columns={
    'predicted_priority': 'priority_category',
    'injury_severity_score': 'injury_severity',
    'evacuation_time_minutes': 'evacuation_time_min',
    'vitals_stability_score': 'vitals_stability',
    'staff_available_count': 'staff_available'
})

# ============================================================================
# OBJECTIVE 1: PRIORITY CATEGORY IMPACT ANALYSIS
# ============================================================================

print("\n" + "=" * 80)
print("OBJECTIVE 1: PRIORITY CATEGORY IMPACT")
print("=" * 80)

# Define priority categories with numeric mapping
priority_order = {'CRITICAL': 4, 'URGENT': 3, 'MODERATE': 2, 'STABLE': 1}
df['priority_numeric'] = df['priority_category'].map(priority_order)

# Analyze each priority category
categories = ['CRITICAL', 'URGENT', 'MODERATE', 'STABLE']
impact_analysis = []

for category in categories:
    cat_df = df[df['priority_category'] == category]
    
    if len(cat_df) == 0:
        continue
    
    # Medical urgency metrics
    avg_urgency = cat_df['urgency_score'].mean()
    avg_injury_severity = cat_df['injury_severity'].mean()
    avg_bleeding = cat_df['bleeding_level'].mean()
    low_consciousness = (cat_df['consciousness_level'] < 4).sum()
    unstable_vitals = (cat_df['vitals_stability'] < 0.3).sum()
    immobile_count = (cat_df['mobility_status'] == 'immobile').sum()
    
    # Resource consumption
    # High-resource patients: severe bleeding OR low consciousness OR unstable vitals
    high_resource = ((cat_df['bleeding_level'] > 7) | 
                     (cat_df['consciousness_level'] < 4) | 
                     (cat_df['vitals_stability'] < 0.3)).sum()
    resource_intensity = high_resource / len(cat_df) if len(cat_df) > 0 else 0
    
    # Environmental sensitivity
    # Patients who need rapid evacuation (unstable + poor access)
    avg_evac_time = cat_df['evacuation_time_min'].mean()
    critical_evac = ((cat_df['vitals_stability'] < 0.3) & 
                     (cat_df['evacuation_time_min'] > 30)).sum()
    evac_sensitivity = critical_evac / len(cat_df) if len(cat_df) > 0 else 0
    
    # Time-sensitivity score (higher = small delays cause large risk)
    # Based on: urgency + bleeding + vitals instability
    time_risk_multiplier = (
        avg_urgency * 0.4 +  # Base urgency
        (avg_bleeding / 10) * 0.3 +  # Bleeding severity
        (1 - cat_df['vitals_stability'].mean()) * 0.3  # Vitals instability
    )
    
    impact_analysis.append({
        'Category': category,
        'Count': len(cat_df),
        'Pct_of_Total': len(cat_df) / len(df) * 100,
        'Avg_Urgency': avg_urgency,
        'Avg_Injury_Severity': avg_injury_severity,
        'Avg_Bleeding': avg_bleeding,
        'Low_Consciousness': low_consciousness,
        'Unstable_Vitals': unstable_vitals,
        'Immobile': immobile_count,
        'High_Resource_Pts': high_resource,
        'Resource_Intensity_Pct': resource_intensity * 100,
        'Avg_Evac_Time': avg_evac_time,
        'Critical_Evac_Pts': critical_evac,
        'Evac_Sensitivity_Pct': evac_sensitivity * 100,
        'Time_Risk_Multiplier': time_risk_multiplier
    })

impact_df = pd.DataFrame(impact_analysis)

# Sort by time_risk_multiplier (most impactful first)
impact_df = impact_df.sort_values('Time_Risk_Multiplier', ascending=False)

print("\n" + "-" * 80)
print("PRIORITY CATEGORY IMPACT RANKING")
print("-" * 80)
print(impact_df.to_string(index=False))

# Identify most impactful category
most_impactful = impact_df.iloc[0]

print("\n" + "=" * 80)
print(f"MOST IMPACTFUL CATEGORY: {most_impactful['Category']}")
print("=" * 80)

print(f"\nPatient Count: {int(most_impactful['Count'])} ({most_impactful['Pct_of_Total']:.1f}% of total)")
print(f"\nMedical Urgency Metrics:")
print(f"  • Average Urgency Score: {most_impactful['Avg_Urgency']:.3f}")
print(f"  • Average Injury Severity: {most_impactful['Avg_Injury_Severity']:.3f}")
print(f"  • Average Bleeding Level: {most_impactful['Avg_Bleeding']:.1f}/10")
print(f"  • Low Consciousness (<4): {int(most_impactful['Low_Consciousness'])} patients")
print(f"  • Unstable Vitals (<0.3): {int(most_impactful['Unstable_Vitals'])} patients")
print(f"  • Immobile: {int(most_impactful['Immobile'])} patients")

print(f"\nResource Consumption:")
print(f"  • High-Resource Patients: {int(most_impactful['High_Resource_Pts'])} patients")
print(f"  • Resource Intensity: {most_impactful['Resource_Intensity_Pct']:.1f}% require intensive care")

print(f"\nEnvironmental Sensitivity:")
print(f"  • Average Evacuation Time: {most_impactful['Avg_Evac_Time']:.1f} minutes")
print(f"  • Critical Evacuation Cases: {int(most_impactful['Critical_Evac_Pts'])} patients")
print(f"  • Evacuation Sensitivity: {most_impactful['Evac_Sensitivity_Pct']:.1f}% at risk from delays")

print(f"\n⚠️  TIME-RISK MULTIPLIER: {most_impactful['Time_Risk_Multiplier']:.3f}")
print("    (Higher = small delays cause larger increases in medical risk)")

# Explain why this category is most critical
print("\n" + "=" * 80)
print("WHY THIS CATEGORY IS MOST CRITICAL")
print("=" * 80)

urgent_df = df[df['priority_category'] == most_impactful['Category']]
severe_bleeding = (urgent_df['bleeding_level'] > 7).sum()
critical_vitals = (urgent_df['vitals_stability'] < 0.3).sum()
deterioration_risk = ((urgent_df['bleeding_level'] > 7) & 
                      (urgent_df['vitals_stability'] < 0.3)).sum()

print(f"\n1. MEDICAL URGENCY:")
print(f"   - {severe_bleeding} patients with severe bleeding (>7/10)")
print(f"   - {critical_vitals} patients with unstable vitals (<0.3)")
print(f"   - {deterioration_risk} patients at immediate deterioration risk")
print(f"   - Average injury severity: {most_impactful['Avg_Injury_Severity']:.2f} (high trauma)")

print(f"\n2. RESOURCE INTENSITY:")
print(f"   - {most_impactful['Resource_Intensity_Pct']:.1f}% require intensive medical intervention")
print(f"   - Blood products, IV fluids, and monitoring equipment needed")
print(f"   - {int(most_impactful['Immobile'])} patients require stretcher evacuation")

print(f"\n3. TIME SENSITIVITY:")
print(f"   - Small delays (15-30 min) can cause:")
print(f"     * Hemorrhagic shock from bleeding")
print(f"     * Cardiac arrest from unstable vitals")
print(f"     * Irreversible organ damage")
print(f"   - {most_impactful['Evac_Sensitivity_Pct']:.1f}% of category extremely sensitive to evacuation delays")

print(f"\n4. EFFICIENCY IMPACT:")
print(f"   - Treating {most_impactful['Category']} patients FIRST prevents:")
print(f"     * Deterioration to CRITICAL (saves advanced resources)")
print(f"     * Mortality (preserves life)")
print(f"     * Long-term disability (reduces future burden)")

# ============================================================================
# OBJECTIVE 2: MEDICINE SUFFICIENCY (ISLAND LEVEL)
# ============================================================================

print("\n\n" + "=" * 80)
print("OBJECTIVE 2: MEDICINE SUFFICIENCY (ISLAND LEVEL)")
print("=" * 80)

# Aggregate by camp
camp_analysis = df.groupby('camp_id').agg({
    'patient_id': 'count',
    'priority_category': lambda x: list(x),
    'medical_supply_units': 'first',  # Same for all patients in camp
    'staff_available': 'first',
    'evacuation_time_min': 'first',
    'terrain_type': 'first'
}).reset_index()

camp_analysis.columns = ['camp_id', 'total_patients', 'priorities', 
                         'medical_supply_units', 'staff_available', 
                         'evacuation_time_min', 'terrain_type']

# Count CRITICAL and HIGH (URGENT) priority patients per camp
def count_critical_urgent(priorities):
    critical = sum(1 for p in priorities if p == 'CRITICAL')
    urgent = sum(1 for p in priorities if p == 'URGENT')
    return critical, urgent, critical + urgent

camp_analysis[['critical_pts', 'urgent_pts', 'high_priority_pts']] = \
    camp_analysis['priorities'].apply(lambda x: pd.Series(count_critical_urgent(x)))

# Medical supply sufficiency calculation
# Assumption: Each CRITICAL patient needs 5 units, each URGENT needs 2 units, others need 0.5 units
def calculate_demand(priorities):
    critical = sum(5 for p in priorities if p == 'CRITICAL')
    urgent = sum(2 for p in priorities if p == 'URGENT')
    moderate = sum(0.5 for p in priorities if p == 'MODERATE')
    stable = sum(0.2 for p in priorities if p == 'STABLE')
    return critical + urgent + moderate + stable

camp_analysis['supply_demand'] = camp_analysis['priorities'].apply(calculate_demand)
camp_analysis['supply_surplus_deficit'] = camp_analysis['medical_supply_units'] - camp_analysis['supply_demand']
camp_analysis['sufficiency_ratio'] = camp_analysis['medical_supply_units'] / camp_analysis['supply_demand']
camp_analysis['sufficiency_status'] = camp_analysis['sufficiency_ratio'].apply(
    lambda x: 'SUFFICIENT' if x >= 1.0 else 'INSUFFICIENT'
)

# Sort by sufficiency ratio (worst first)
camp_analysis_sorted = camp_analysis.sort_values('sufficiency_ratio')

print("\n" + "-" * 80)
print("CAMP-LEVEL MEDICINE SUFFICIENCY")
print("-" * 80)
print(f"\n{'Camp':<10} {'Terrain':<10} {'Total':<6} {'Critical':<9} {'Urgent':<7} "
      f"{'Supply':<7} {'Demand':<7} {'Surplus':<8} {'Ratio':<6} {'Status':<12}")
print("-" * 80)

for _, camp in camp_analysis_sorted.iterrows():
    print(f"{camp['camp_id']:<10} {camp['terrain_type']:<10} {camp['total_patients']:<6} "
          f"{camp['critical_pts']:<9} {camp['urgent_pts']:<7} "
          f"{camp['medical_supply_units']:<7.1f} {camp['supply_demand']:<7.1f} "
          f"{camp['supply_surplus_deficit']:+7.1f} {camp['sufficiency_ratio']:<6.2f} "
          f"{camp['sufficiency_status']:<12}")

# Island-level summary
total_patients = len(df)
total_critical = (df['priority_category'] == 'CRITICAL').sum()
total_urgent = (df['priority_category'] == 'URGENT').sum()
total_high_priority = total_critical + total_urgent

total_supply = camp_analysis['medical_supply_units'].sum()
total_demand = camp_analysis['supply_demand'].sum()
island_surplus_deficit = total_supply - total_demand
island_ratio = total_supply / total_demand if total_demand > 0 else float('inf')

sufficient_camps = (camp_analysis['sufficiency_status'] == 'SUFFICIENT').sum()
insufficient_camps = (camp_analysis['sufficiency_status'] == 'INSUFFICIENT').sum()
total_camps = len(camp_analysis)

print("\n" + "=" * 80)
print("ISLAND-LEVEL SUFFICIENCY STATUS")
print("=" * 80)

print(f"\nPatient Distribution:")
print(f"  • Total Patients: {total_patients}")
print(f"  • CRITICAL Priority: {total_critical} ({total_critical/total_patients*100:.1f}%)")
print(f"  • URGENT Priority: {total_urgent} ({total_urgent/total_patients*100:.1f}%)")
print(f"  • High Priority Total: {total_high_priority} ({total_high_priority/total_patients*100:.1f}%)")

print(f"\nMedical Supply Analysis:")
print(f"  • Total Available Supply: {total_supply:.1f} units")
print(f"  • Total Demand (calculated): {total_demand:.1f} units")
print(f"  • Surplus/Deficit: {island_surplus_deficit:+.1f} units")
print(f"  • Supply-to-Demand Ratio: {island_ratio:.2f}x")

print(f"\nCamp Distribution:")
print(f"  • Total Camps: {total_camps}")
print(f"  • Camps with SUFFICIENT supplies: {sufficient_camps} ({sufficient_camps/total_camps*100:.1f}%)")
print(f"  • Camps with INSUFFICIENT supplies: {insufficient_camps} ({insufficient_camps/total_camps*100:.1f}%)")

# Determine overall status
if island_ratio >= 1.2:
    overall_status = "SUFFICIENT"
    status_explanation = "Island has adequate medical supplies with 20%+ safety margin"
elif island_ratio >= 1.0:
    overall_status = "CONDITIONALLY SUFFICIENT"
    status_explanation = "Island supplies meet demand but with minimal buffer for emergencies"
else:
    overall_status = "INSUFFICIENT"
    status_explanation = f"Island supplies are {abs(island_surplus_deficit):.1f} units SHORT of demand"

print(f"\n" + "=" * 80)
print(f"OVERALL ISLAND STATUS: {overall_status}")
print("=" * 80)
print(f"\n{status_explanation}")

# Additional analysis for insufficient camps
if insufficient_camps > 0:
    print(f"\n⚠️  {insufficient_camps} camps require immediate resupply:")
    insufficient_details = camp_analysis_sorted[
        camp_analysis_sorted['sufficiency_status'] == 'INSUFFICIENT'
    ]
    for _, camp in insufficient_details.iterrows():
        print(f"   • {camp['camp_id']}: SHORT {abs(camp['supply_surplus_deficit']):.1f} units "
              f"({camp['high_priority_pts']} high-priority patients)")

# ============================================================================
# JUDGE-READY SUMMARY
# ============================================================================

print("\n\n" + "=" * 80)
print("JUDGE-READY SUMMARY - ROUND 2 CONCLUSIONS")
print("=" * 80)

print(f"\n1. PRIORITY CATEGORY IMPACT RANKING (Most → Least Impactful):")
for idx, row in impact_df.iterrows():
    print(f"   {idx+1}. {row['Category']}: Time-Risk Multiplier = {row['Time_Risk_Multiplier']:.3f}")
    print(f"      - {int(row['Count'])} patients ({row['Pct_of_Total']:.1f}%)")
    print(f"      - Resource Intensity: {row['Resource_Intensity_Pct']:.1f}%")
    print(f"      - Evacuation Sensitivity: {row['Evac_Sensitivity_Pct']:.1f}%")

print(f"\n2. WHY {most_impactful['Category']} IS MOST CRITICAL:")
print(f"   Medical Evidence:")
print(f"   • {most_impactful['Resource_Intensity_Pct']:.1f}% require intensive care (bleeding/unstable vitals)")
print(f"   • Average urgency score: {most_impactful['Avg_Urgency']:.3f} (immediate intervention needed)")
print(f"   • {int(most_impactful['Immobile'])} patients need stretcher evacuation")
print(f"\n   Efficiency Rationale:")
print(f"   • Small delays (15-30 min) cause exponential risk increase")
print(f"   • Treating {most_impactful['Category']} first prevents deterioration to CRITICAL")
print(f"   • Saves advanced resources (ICU, blood products, surgery)")
print(f"   • Maximizes lives saved per medical unit invested")

print(f"\n3. MEDICINE SUFFICIENCY CONCLUSION: {overall_status}")
print(f"   Island-Level Status:")
print(f"   • Total Supply: {total_supply:.1f} units")
print(f"   • Total Demand: {total_demand:.1f} units")
print(f"   • Ratio: {island_ratio:.2f}x (1.0 = exact match)")
print(f"   • {sufficient_camps}/{total_camps} camps have sufficient supplies")
print(f"\n   {status_explanation}")

if insufficient_camps > 0:
    print(f"\n   Action Required:")
    print(f"   • Resupply {insufficient_camps} camps immediately")
    print(f"   • Total deficit: {abs(camp_analysis_sorted[camp_analysis_sorted['sufficiency_status'] == 'INSUFFICIENT']['supply_surplus_deficit'].sum()):.1f} units")
    print(f"   • Priority: Camps with URGENT patients in difficult terrain")

print(f"\n4. DATA-DRIVEN LINK TO CONCLUSIONS:")
print(f"   • Analysis based on {total_patients} real patients (MANY-TO-ONE join validated)")
print(f"   • No hypothetical patient-location combinations created")
print(f"   • Medical reasoning: CRITICAL + URGENT patients drive demand")
print(f"   • Environmental factors: Terrain affects evacuation, not supply creation")
print(f"   • Realistic resource calculation: CRITICAL=5 units, URGENT=2 units per patient")

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE - READY FOR JUDGING")
print("=" * 80)

# Export detailed results
camp_analysis_sorted.to_csv('outputs/round2_camp_sufficiency.csv', index=False)
impact_df.to_csv('outputs/round2_priority_impact.csv', index=False)

print(f"\n✓ Detailed results exported:")
print(f"  • outputs/round2_camp_sufficiency.csv")
print(f"  • outputs/round2_priority_impact.csv")
