"""
Generate comprehensive medical insights report answering the 5 core questions
"""

import pandas as pd
import numpy as np
from datetime import datetime

print("="*80)
print("MEDICAL PRIORITIZATION - DETAILED INSIGHTS REPORT")
print("="*80)

# Load data
df = pd.read_csv('outputs/prioritized_patients.csv')

# Create detailed report
report_lines = []

def add_section(title):
    report_lines.append("\n" + "="*80)
    report_lines.append(title)
    report_lines.append("="*80 + "\n")

def add_subsection(title):
    report_lines.append("\n" + "-"*80)
    report_lines.append(title)
    report_lines.append("-"*80 + "\n")

# Header
add_section("MEDICAL PRIORITIZATION SYSTEM - COMPREHENSIVE INSIGHTS REPORT")
report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
report_lines.append(f"Dataset: BE9 (Environmental) + BM9 (Medical)")
report_lines.append(f"Total Patients Analyzed: {len(df):,}")
report_lines.append(f"Analysis Method: Hybrid ML + Medical Logic\n")

# ============================================================================
# QUESTION 1: Which patients are critical and need immediate attention?
# ============================================================================
add_section("QUESTION 1: Which Patients are Critical and Need Immediate Attention?")

critical_df = df[df['predicted_priority'] == 'CRITICAL'].sort_values('total_risk_score', ascending=False)
report_lines.append(f"TOTAL CRITICAL PATIENTS: {len(critical_df):,} ({len(critical_df)/len(df)*100:.1f}% of all patients)\n")

report_lines.append("IMMEDIATE ACTION REQUIRED - TOP 20 CRITICAL PATIENTS:\n")
report_lines.append(f"{'Rank':<6}{'Patient ID':<12}{'Risk':<8}{'Injury':<15}{'Bleeding':<10}{'Vitals':<10}{'Mobility':<12}")
report_lines.append("-"*80)

top_20_critical = critical_df.head(20)
for idx, (_, row) in enumerate(top_20_critical.iterrows(), 1):
    report_lines.append(
        f"{idx:<6}{row['patient_id']:<12}{row['total_risk_score']:.3f}    "
        f"{row['injury_type']:<15}{row['bleeding_level']:.1f}      "
        f"{row['vitals_stability_score']:.2f}      {row['mobility_status']:<12}"
    )

add_subsection("CRITICAL PATIENT CHARACTERISTICS")
report_lines.append(f"Average Risk Score: {critical_df['total_risk_score'].mean():.3f}")
report_lines.append(f"Highest Risk Score: {critical_df['total_risk_score'].max():.3f}")
report_lines.append(f"Patients with Risk Score > 0.8: {(critical_df['total_risk_score'] > 0.8).sum()}")
report_lines.append(f"\nInjury Types Among Critical Patients:")
for injury_type, count in critical_df['injury_type'].value_counts().items():
    report_lines.append(f"  • {injury_type.capitalize()}: {count} ({count/len(critical_df)*100:.1f}%)")

report_lines.append(f"\nMobility Status:")
report_lines.append(f"  • Immobile: {(critical_df['mobility_status'] == 'immobile').sum()} patients")
report_lines.append(f"  • Mobile: {(critical_df['mobility_status'] == 'mobile').sum()} patients")

# ============================================================================
# QUESTION 2: Why are these patients at high risk? (Contributing Factors)
# ============================================================================
add_section("QUESTION 2: Why Are These Patients at High Risk?")

add_subsection("PRIMARY MEDICAL RISK FACTORS")

high_injury = (df['injury_severity_score'] > 0.7).sum()
severe_bleeding = (df['bleeding_level'] > 7).sum()
low_consciousness = (df['consciousness_level'] < 4).sum()
unstable_vitals = (df['vitals_stability_score'] < 0.3).sum()
high_infection = (df['infection_risk_composite'] > 0.5).sum()

report_lines.append(f"1. HIGH INJURY SEVERITY (Score > 0.7):")
report_lines.append(f"   • {high_injury:,} patients ({high_injury/len(df)*100:.1f}%)")
report_lines.append(f"   • Impact: Direct indicator of trauma severity")
report_lines.append(f"   • Average risk score for this group: {df[df['injury_severity_score'] > 0.7]['total_risk_score'].mean():.3f}")

report_lines.append(f"\n2. SEVERE BLEEDING (Level > 7/10):")
report_lines.append(f"   • {severe_bleeding:,} patients ({severe_bleeding/len(df)*100:.1f}%)")
report_lines.append(f"   • Impact: Life-threatening hemorrhage requiring immediate intervention")
report_lines.append(f"   • Average risk score for this group: {df[df['bleeding_level'] > 7]['total_risk_score'].mean():.3f}")

report_lines.append(f"\n3. LOW CONSCIOUSNESS (Level < 4/10):")
report_lines.append(f"   • {low_consciousness:,} patients ({low_consciousness/len(df)*100:.1f}%)")
report_lines.append(f"   • Impact: Indicates severe trauma or shock, airway compromise risk")
report_lines.append(f"   • Average risk score for this group: {df[df['consciousness_level'] < 4]['total_risk_score'].mean():.3f}")

report_lines.append(f"\n4. UNSTABLE VITAL SIGNS (Stability < 0.3):")
report_lines.append(f"   • {unstable_vitals:,} patients ({unstable_vitals/len(df)*100:.1f}%)")
report_lines.append(f"   • Impact: Hemodynamic instability, organ failure risk")
report_lines.append(f"   • Average risk score for this group: {df[df['vitals_stability_score'] < 0.3]['total_risk_score'].mean():.3f}")

report_lines.append(f"\n5. HIGH INFECTION RISK:")
report_lines.append(f"   • {high_infection:,} patients ({high_infection/len(df)*100:.1f}%)")
report_lines.append(f"   • Impact: Sepsis risk, delayed healing, complications")
report_lines.append(f"   • Average risk score for this group: {df[df['infection_risk_composite'] > 0.5]['total_risk_score'].mean():.3f}")

add_subsection("SECONDARY RISK FACTORS")

# Age vulnerability
high_age_vuln = (df['age_vulnerability'] > 0.5).sum()
report_lines.append(f"6. AGE VULNERABILITY:")
report_lines.append(f"   • {high_age_vuln:,} patients in vulnerable age groups (<18 or >60)")
report_lines.append(f"   • Pediatric patients (<18): {(df['age_years'] < 18).sum()}")
report_lines.append(f"   • Elderly patients (>60): {(df['age_years'] > 60).sum()}")
report_lines.append(f"   • Impact: Reduced physiological reserve, higher complication rates")

# Mobility
immobile_count = (df['mobility_status'] == 'immobile').sum()
report_lines.append(f"\n7. MOBILITY STATUS:")
report_lines.append(f"   • Immobile patients: {immobile_count:,} ({immobile_count/len(df)*100:.1f}%)")
report_lines.append(f"   • Impact: Requires stretcher evacuation, prone to complications")
report_lines.append(f"   • Average risk score for immobile: {df[df['mobility_status'] == 'immobile']['total_risk_score'].mean():.3f}")

# Multiple risk factors
multiple_risk = df[
    ((df['injury_severity_score'] > 0.7) & (df['bleeding_level'] > 7)) |
    ((df['bleeding_level'] > 7) & (df['consciousness_level'] < 4)) |
    ((df['injury_severity_score'] > 0.7) & (df['vitals_stability_score'] < 0.3))
]
report_lines.append(f"\n8. PATIENTS WITH MULTIPLE RISK FACTORS:")
report_lines.append(f"   • {len(multiple_risk):,} patients have 2+ major risk factors")
report_lines.append(f"   • Average risk score: {multiple_risk['total_risk_score'].mean():.3f}")
report_lines.append(f"   • These patients require coordinated multi-system care")

# ============================================================================
# QUESTION 3: How do terrain and environmental factors impact patient outcomes?
# ============================================================================
add_section("QUESTION 3: How Do Terrain and Environmental Factors Impact Outcomes?")

add_subsection("TERRAIN TYPE ANALYSIS")

terrain_analysis = df.groupby('terrain_type').agg({
    'total_risk_score': 'mean',
    'evacuation_time_minutes': 'mean',
    'response_capability': 'mean',
    'patient_id': 'count'
}).round(2)

report_lines.append(f"{'Terrain':<12}{'Patients':<12}{'Avg Risk':<12}{'Evac Time':<15}{'Response Cap.'}")
report_lines.append("-"*80)
for terrain, row in terrain_analysis.iterrows():
    report_lines.append(
        f"{terrain:<12}{int(row['patient_id']):<12}{row['total_risk_score']:<12.3f}"
        f"{row['evacuation_time_minutes']:<15.1f}{row['response_capability']:.2f}"
    )

add_subsection("KEY TERRAIN IMPACTS")

# Find most challenging terrain
worst_terrain = terrain_analysis['evacuation_time_minutes'].idxmax()
best_terrain = terrain_analysis['evacuation_time_minutes'].idxmin()

report_lines.append(f"MOST CHALLENGING TERRAIN: {worst_terrain.upper()}")
report_lines.append(f"  • Longest evacuation time: {terrain_analysis.loc[worst_terrain, 'evacuation_time_minutes']:.1f} minutes")
report_lines.append(f"  • Average risk score: {terrain_analysis.loc[worst_terrain, 'total_risk_score']:.3f}")
report_lines.append(f"  • Response capability: {terrain_analysis.loc[worst_terrain, 'response_capability']:.2f}")
report_lines.append(f"  • Patients affected: {int(terrain_analysis.loc[worst_terrain, 'patient_id']):,}")

report_lines.append(f"\nBEST ACCESS TERRAIN: {best_terrain.upper()}")
report_lines.append(f"  • Shortest evacuation time: {terrain_analysis.loc[best_terrain, 'evacuation_time_minutes']:.1f} minutes")
report_lines.append(f"  • Average risk score: {terrain_analysis.loc[best_terrain, 'total_risk_score']:.3f}")
report_lines.append(f"  • Response capability: {terrain_analysis.loc[best_terrain, 'response_capability']:.2f}")

add_subsection("ENVIRONMENTAL RISK FACTORS")

long_evac = (df['evacuation_time_minutes'] > 30).sum()
low_response = (df['response_capability'] < 0.4).sum()

report_lines.append(f"1. PROLONGED EVACUATION TIMES:")
report_lines.append(f"   • Patients with evacuation time > 30 minutes: {long_evac:,} ({long_evac/len(df)*100:.1f}%)")
report_lines.append(f"   • Average risk for long evacuation: {df[df['evacuation_time_minutes'] > 30]['total_risk_score'].mean():.3f}")
report_lines.append(f"   • Critical patients with long evacuation: {((df['predicted_priority'] == 'CRITICAL') & (df['evacuation_time_minutes'] > 30)).sum()}")

report_lines.append(f"\n2. LOW RESPONSE CAPABILITY:")
report_lines.append(f"   • Patient records affected by poor response capability: {low_response:,}")
report_lines.append(f"   • Impact: Delays intervention, complicates stabilization")
report_lines.append(f"   • Average risk for low response: {df[df['response_capability'] < 0.4]['total_risk_score'].mean():.3f}")

report_lines.append(f"\n3. TERRAIN CHALLENGES:")
report_lines.append(f"   • Most challenging terrain: {worst_terrain} ({int(terrain_analysis.loc[worst_terrain, 'patient_id']):,} patients)")
report_lines.append(f"   • Average evacuation time in worst terrain: {terrain_analysis.loc[worst_terrain, 'evacuation_time_minutes']:.1f} minutes")
report_lines.append(f"   • Impact: Extended golden hour, increased mortality risk")

# ============================================================================
# QUESTION 4: Are medical supplies and staff sufficient?
# ============================================================================
add_section("QUESTION 4: Are Medical Supplies and Staff Sufficient?")

add_subsection("RESOURCE AVAILABILITY OVERVIEW")

avg_supplies = df['medical_supply_units'].mean()
avg_staff = df['staff_available_count'].mean()
low_supply_locations = (df['medical_supply_units'] < 20).sum()
low_staff_locations = (df['staff_available_count'] < 3).sum()
high_resource_stress = (df['resource_stress'] > 0.6).sum()

report_lines.append(f"MEDICAL SUPPLIES:")
report_lines.append(f"  • Average supply units: {avg_supplies:.1f}")
report_lines.append(f"  • Locations with low supplies (<20 units): {low_supply_locations:,}")
report_lines.append(f"  • Patient records affected by low supplies: {low_supply_locations:,} ({low_supply_locations/len(df)*100:.1f}%)")

report_lines.append(f"\nSTAFFING LEVELS:")
report_lines.append(f"  • Average staff available: {avg_staff:.1f} per location")
report_lines.append(f"  • Locations with insufficient staff (<3): {low_staff_locations:,}")
report_lines.append(f"  • Patient records affected by low staffing: {low_staff_locations:,} ({low_staff_locations/len(df)*100:.1f}%)")

report_lines.append(f"\nOVERALL RESOURCE STRESS:")
report_lines.append(f"  • Patient records experiencing high resource stress: {high_resource_stress:,} ({high_resource_stress/len(df)*100:.1f}%)")
report_lines.append(f"  • Average resource stress score: {df['resource_stress'].mean():.3f}")

add_subsection("RESOURCE GAPS AND CRITICAL NEEDS")

# Critical patients in low-resource areas
critical_low_resource = df[
    (df['predicted_priority'] == 'CRITICAL') & 
    (df['resource_stress'] > 0.5)
]

report_lines.append(f"CRITICAL PATIENTS IN LOW-RESOURCE AREAS:")
if len(critical_df) > 0:
    report_lines.append(f"  • {len(critical_low_resource):,} critical patients face resource shortages")
    report_lines.append(f"  • This represents {len(critical_low_resource)/len(critical_df)*100:.1f}% of all critical patients")
    report_lines.append(f"  • IMMEDIATE ACTION REQUIRED: Resource reallocation essential")
else:
    report_lines.append(f"  • No CRITICAL patients identified")
    report_lines.append(f"  • System shows good overall medical condition or effective early intervention")
    report_lines.append(f"  • Focus on URGENT patients: {(df['predicted_priority'] == 'URGENT').sum():,} patients need attention")

# Supply recommendations
total_critical_urgent = ((df['predicted_priority'] == 'CRITICAL') | (df['predicted_priority'] == 'URGENT')).sum()
report_lines.append(f"\nSUPPLY RECOMMENDATIONS:")
report_lines.append(f"  • Total patients requiring immediate/urgent care: {total_critical_urgent:,}")
report_lines.append(f"  • Recommended minimum supplies per location: 40 units")
report_lines.append(f"  • Locations currently below recommended level: {(df['medical_supply_units'] < 40).sum()}")
report_lines.append(f"  • Estimated additional supplies needed: {((df['medical_supply_units'] < 40).sum() * 20):.0f} units")

# Staffing recommendations
report_lines.append(f"\nSTAFFING RECOMMENDATIONS:")
report_lines.append(f"  • Recommended minimum staff per location: 4 personnel")
report_lines.append(f"  • Locations currently below recommended level: {(df['staff_available_count'] < 4).sum()}")
report_lines.append(f"  • Additional staff needed: ~{((df['staff_available_count'] < 4).sum() * 1.5):.0f} personnel")

# ============================================================================
# QUESTION 5: What factors contribute most to the overall risk score?
# ============================================================================
add_section("QUESTION 5: What Factors Contribute Most to Overall Risk Score?")

add_subsection("RISK SCORE COMPOSITION")

report_lines.append("The total_risk_score is calculated using a weighted formula:")
report_lines.append("  total_risk_score = (urgency_score × 0.50) + (response_capability × 0.25) + (resource_stress × 0.25)")
report_lines.append("\nWhere urgency_score itself is composed of:")
report_lines.append("  urgency_score = (injury_severity × 0.40) + (vitals_instability × 0.30) +")
report_lines.append("                  (bleeding_level × 0.20) + (infection_risk × 0.10)")

add_subsection("CONTRIBUTION ANALYSIS")

# Calculate correlations with total risk score
corr_with_risk = df[[
    'injury_severity_score', 'bleeding_level', 'consciousness_level',
    'vitals_stability_score', 'urgency_score', 'resource_stress',
    'evacuation_time_minutes', 'total_risk_score'
]].corr()['total_risk_score'].sort_values(ascending=False)

report_lines.append("CORRELATION WITH TOTAL RISK SCORE (Ranked by Importance):\n")
report_lines.append(f"{'Factor':<35}{'Correlation':<15}{'Interpretation'}")
report_lines.append("-"*80)

interpretations = {
    'total_risk_score': 'Self-correlation',
    'urgency_score': 'Very Strong',
    'injury_severity_score': 'Strong',
    'bleeding_level': 'Strong',
    'resource_stress': 'Moderate-Strong',
    'consciousness_level': 'Moderate',
    'evacuation_time_minutes': 'Weak-Moderate',
    'vitals_stability_score': 'Moderate (Inverse)'
}

for factor, corr_value in corr_with_risk.items():
    if factor != 'total_risk_score':
        interp = interpretations.get(factor, 'N/A')
        report_lines.append(f"{factor:<35}{corr_value:>8.3f}        {interp}")

add_subsection("KEY FINDINGS")

report_lines.append("1. URGENCY SCORE is the DOMINANT factor (50% weight)")
report_lines.append(f"   • Correlation with total risk: {corr_with_risk['urgency_score']:.3f}")
report_lines.append("   • Combines injury severity, vital signs, bleeding, and infection")
report_lines.append("   • Directly reflects patient's immediate medical condition")

report_lines.append("\n2. INJURY SEVERITY drives risk classification")
report_lines.append(f"   • Correlation: {corr_with_risk['injury_severity_score']:.3f}")
report_lines.append(f"   • High-risk patients (>0.7): {(df['injury_severity_score'] > 0.7).sum():,}")
report_lines.append("   • Primary determinant of urgency score")

report_lines.append("\n3. BLEEDING LEVEL has strong impact")
report_lines.append(f"   • Correlation: {corr_with_risk['bleeding_level']:.3f}")
report_lines.append(f"   • Severe bleeding (>7): {(df['bleeding_level'] > 7).sum():,} patients")
report_lines.append("   • Critical for immediate triage decisions")

report_lines.append("\n4. RESOURCE STRESS amplifies risk")
report_lines.append(f"   • Correlation: {corr_with_risk['resource_stress']:.3f}")
report_lines.append("   • Even moderate injuries become high-risk in resource-constrained areas")
report_lines.append(f"   • High stress locations: {(df['resource_stress'] > 0.6).sum():,} patient records")

report_lines.append("\n5. EVACUATION TIME affects outcomes")
report_lines.append(f"   • Correlation: {corr_with_risk['evacuation_time_minutes']:.3f}")
report_lines.append(f"   • Average evacuation time: {df['evacuation_time_minutes'].mean():.1f} minutes")
report_lines.append("   • Longer times increase risk of deterioration")

# ============================================================================
# ACTIONABLE RECOMMENDATIONS
# ============================================================================
add_section("ACTIONABLE RECOMMENDATIONS")

report_lines.append("IMMEDIATE ACTIONS (0-2 hours):")
report_lines.append(f"  1. Prioritize {len(critical_df):,} CRITICAL patients for immediate evacuation")
report_lines.append(f"  2. Deploy additional medical teams to {(df['resource_stress'] > 0.6).sum():,} high-stress locations")
report_lines.append(f"  3. Establish triage points in {worst_terrain} terrain (longest evacuation times)")
report_lines.append(f"  4. Allocate blood products for {severe_bleeding:,} patients with severe bleeding")

report_lines.append("\nSHORT-TERM ACTIONS (2-24 hours):")
report_lines.append(f"  5. Resupply {low_supply_locations:,} locations with <20 medical supply units")
report_lines.append(f"  6. Deploy additional {((df['staff_available_count'] < 4).sum() * 1.5):.0f} personnel to understaffed locations")
report_lines.append(f"  7. Set up field hospitals near {terrain_analysis['patient_id'].idxmax()} terrain (highest patient concentration)")
report_lines.append(f"  8. Monitor {len(multiple_risk):,} patients with multiple risk factors closely")

report_lines.append("\nMEDIUM-TERM ACTIONS (1-7 days):")
report_lines.append(f"  9. Improve access routes for {long_evac:,} patients with long evacuation times")
report_lines.append(f" 10. Establish infection control protocols for {high_infection:,} high-risk patients")
report_lines.append(" 11. Train additional triage personnel in risk assessment")
report_lines.append(" 12. Implement real-time monitoring system for vital signs")

# ============================================================================
# CONCLUSION
# ============================================================================
add_section("CONCLUSION")

report_lines.append(f"This analysis processed {len(df):,} patient records, identifying {len(critical_df):,} critical patients")
report_lines.append("requiring immediate medical intervention. The hybrid ML + medical logic approach")
report_lines.append("successfully stratified patients by risk level, revealing key insights:")
report_lines.append("")
report_lines.append(f"  • Medical factors (injury severity, bleeding, vitals) drive {corr_with_risk['urgency_score']:.1%} of risk")
report_lines.append(f"  • Terrain challenges affect {long_evac:,} patients with long evacuation times")
report_lines.append(f"  • Resource constraints impact {high_resource_stress:,} patients ({high_resource_stress/len(df)*100:.1f}%)")
report_lines.append("")
report_lines.append("The system provides actionable intelligence for medical prioritization, resource")
report_lines.append("allocation, and evacuation planning in emergency scenarios.")

# Write report to file
report_text = '\n'.join(report_lines)
with open('outputs/detailed_insights_report.txt', 'w') as f:
    f.write(report_text)

# Print to console
print(report_text)

print("\n" + "="*80)
print("REPORT GENERATION COMPLETE")
print("="*80)
print("\nReport saved to: outputs/detailed_insights_report.txt")
