"""
Create visualizations for medical prioritization analysis
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from matplotlib.patches import Rectangle
import warnings
warnings.filterwarnings('ignore')

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (15, 10)
plt.rcParams['font.size'] = 10

print("Loading analysis results...")
df = pd.read_csv('outputs/prioritized_patients.csv')

# Create figure with subplots
fig = plt.figure(figsize=(20, 12))
gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)

# 1. Priority Distribution (Top Left)
ax1 = fig.add_subplot(gs[0, 0])
priority_counts = df['predicted_priority'].value_counts()
colors = {'CRITICAL': '#d32f2f', 'URGENT': '#ff9800', 'MODERATE': '#fdd835', 'STABLE': '#4caf50'}
priority_order = ['CRITICAL', 'URGENT', 'MODERATE', 'STABLE']
counts = [priority_counts.get(p, 0) for p in priority_order]
bars = ax1.bar(priority_order, counts, color=[colors[p] for p in priority_order])
ax1.set_title('Patient Priority Distribution', fontsize=14, fontweight='bold')
ax1.set_ylabel('Number of Patients')
ax1.set_xlabel('Priority Level')
for bar in bars:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height,
             f'{int(height)}\n({height/len(df)*100:.1f}%)',
             ha='center', va='bottom', fontsize=9)

# 2. Risk Score Distribution (Top Middle)
ax2 = fig.add_subplot(gs[0, 1])
ax2.hist(df['total_risk_score'], bins=50, color='#2196f3', edgecolor='black', alpha=0.7)
ax2.axvline(0.7, color='red', linestyle='--', linewidth=2, label='Critical Threshold')
ax2.axvline(0.5, color='orange', linestyle='--', linewidth=2, label='Urgent Threshold')
ax2.set_title('Total Risk Score Distribution', fontsize=14, fontweight='bold')
ax2.set_xlabel('Risk Score')
ax2.set_ylabel('Number of Patients')
ax2.legend()
ax2.grid(True, alpha=0.3)

# 3. Top 10 Critical Patients (Top Right)
ax3 = fig.add_subplot(gs[0, 2])
top_10 = df.nlargest(10, 'total_risk_score')[['patient_id', 'total_risk_score']]
y_pos = np.arange(len(top_10))
ax3.barh(y_pos, top_10['total_risk_score'], color='#d32f2f')
ax3.set_yticks(y_pos)
ax3.set_yticklabels(top_10['patient_id'])
ax3.set_xlabel('Risk Score')
ax3.set_title('Top 10 Critical Patients', fontsize=14, fontweight='bold')
ax3.invert_yaxis()
for i, v in enumerate(top_10['total_risk_score']):
    ax3.text(v + 0.01, i, f'{v:.3f}', va='center', fontsize=9)

# 4. Injury Type Distribution (Middle Left)
ax4 = fig.add_subplot(gs[1, 0])
injury_counts = df['injury_type'].value_counts()
ax4.pie(injury_counts.values, labels=injury_counts.index, autopct='%1.1f%%',
        startangle=90, colors=sns.color_palette("Set3"))
ax4.set_title('Distribution by Injury Type', fontsize=14, fontweight='bold')

# 5. Terrain Impact on Risk (Middle Middle)
ax5 = fig.add_subplot(gs[1, 1])
terrain_risk = df.groupby('terrain_type')['total_risk_score'].mean().sort_values(ascending=False)
bars = ax5.bar(terrain_risk.index, terrain_risk.values, color=['#8b4513', '#2e7d32', '#1976d2', '#f57c00'])
ax5.set_title('Average Risk Score by Terrain Type', fontsize=14, fontweight='bold')
ax5.set_ylabel('Average Risk Score')
ax5.set_xlabel('Terrain Type')
ax5.set_ylim(0, max(terrain_risk.values) * 1.2)
for bar in bars:
    height = bar.get_height()
    ax5.text(bar.get_x() + bar.get_width()/2., height,
             f'{height:.3f}', ha='center', va='bottom', fontsize=10)

# 6. Age Distribution by Priority (Middle Right)
ax6 = fig.add_subplot(gs[1, 2])
for priority in priority_order:
    subset = df[df['predicted_priority'] == priority]['age_years']
    ax6.hist(subset, bins=20, alpha=0.5, label=priority, color=colors[priority])
ax6.set_title('Age Distribution by Priority Level', fontsize=14, fontweight='bold')
ax6.set_xlabel('Age (years)')
ax6.set_ylabel('Number of Patients')
ax6.legend()
ax6.grid(True, alpha=0.3)

# 7. Resource Stress vs Risk Score (Bottom Left)
ax7 = fig.add_subplot(gs[2, 0])
scatter = ax7.scatter(df['resource_stress'], df['total_risk_score'], 
                     c=df['urgency_score'], cmap='YlOrRd', alpha=0.5, s=20)
ax7.set_title('Resource Stress vs Total Risk Score', fontsize=14, fontweight='bold')
ax7.set_xlabel('Resource Stress')
ax7.set_ylabel('Total Risk Score')
plt.colorbar(scatter, ax=ax7, label='Urgency Score')
ax7.grid(True, alpha=0.3)

# 8. Evacuation Time Distribution (Bottom Middle)
ax8 = fig.add_subplot(gs[2, 1])
evacuation_by_priority = df.groupby('predicted_priority')['evacuation_time_minutes'].mean().reindex(priority_order)
bars = ax8.bar(priority_order, evacuation_by_priority.values, 
               color=[colors[p] for p in priority_order])
ax8.set_title('Average Evacuation Time by Priority', fontsize=14, fontweight='bold')
ax8.set_ylabel('Minutes')
ax8.set_xlabel('Priority Level')
for bar in bars:
    height = bar.get_height()
    ax8.text(bar.get_x() + bar.get_width()/2., height,
             f'{height:.1f}', ha='center', va='bottom', fontsize=10)

# 9. Key Metrics Summary (Bottom Right)
ax9 = fig.add_subplot(gs[2, 2])
ax9.axis('off')

# Calculate key metrics
total_patients = len(df)
critical_count = (df['predicted_priority'] == 'CRITICAL').sum()
urgent_count = (df['predicted_priority'] == 'URGENT').sum()
avg_risk = df['total_risk_score'].mean()
high_bleeding = (df['bleeding_level'] > 7).sum()
immobile = (df['mobility_status'] == 'immobile').sum()
infection_risk = (df['infection_risk_composite'] > 0.5).sum()
low_supplies = (df['medical_supply_units'] < 20).sum()

# Create metrics text
metrics_text = f"""
KEY METRICS SUMMARY

Total Patients: {total_patients:,}

PRIORITY LEVELS:
  • Critical: {critical_count:,} ({critical_count/total_patients*100:.1f}%)
  • Urgent: {urgent_count:,} ({urgent_count/total_patients*100:.1f}%)
  
RISK INDICATORS:
  • Avg Risk Score: {avg_risk:.3f}
  • Max Risk Score: {df['total_risk_score'].max():.3f}
  
MEDICAL FACTORS:
  • Severe Bleeding: {high_bleeding:,}
  • Immobile: {immobile:,}
  • Infection Risk: {infection_risk:,}
  
RESOURCE CHALLENGES:
  • Low Supply Locations: {low_supplies:,}
  • Avg Evac Time: {df['evacuation_time_minutes'].mean():.1f} min
"""

ax9.text(0.1, 0.5, metrics_text, fontsize=11, verticalalignment='center',
         family='monospace', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3))

# Main title
fig.suptitle('MEDICAL PRIORITIZATION SYSTEM - COMPREHENSIVE ANALYSIS DASHBOARD', 
             fontsize=18, fontweight='bold', y=0.98)

# Save figure
plt.tight_layout()
plt.savefig('outputs/analysis_dashboard.png', dpi=300, bbox_inches='tight')
print("✓ Visualization saved: outputs/analysis_dashboard.png")

# Create additional focused visualizations

# Critical Patients Heatmap
fig2, ax = plt.subplots(figsize=(16, 10))
critical_df = df[df['predicted_priority'] == 'CRITICAL']

if len(critical_df) == 0:
    # No critical patients - show top 50 URGENT patients instead
    critical_df = df[df['predicted_priority'] == 'URGENT'].nlargest(min(50, len(df[df['predicted_priority'] == 'URGENT'])), 'total_risk_score')
    title_suffix = "(Top URGENT Patients - No CRITICAL found)"
else:
    critical_df = critical_df.nlargest(min(50, len(critical_df)), 'total_risk_score')
    title_suffix = "(Top 50)"

if len(critical_df) > 0:
    heatmap_data = critical_df[['injury_severity_score', 'bleeding_level', 'urgency_score', 
                                 'resource_stress', 'total_risk_score']].T
    sns.heatmap(heatmap_data, annot=True, fmt='.2f', cmap='RdYlGn_r', 
                cbar_kws={'label': 'Score'}, ax=ax)
    ax.set_title(f'High-Risk Patients Risk Factor Heatmap {title_suffix}', fontsize=16, fontweight='bold', pad=20)
    ax.set_xlabel('Patient Index', fontsize=12)
    ax.set_ylabel('Risk Factors', fontsize=12)
else:
    ax.text(0.5, 0.5, 'No high-risk patients identified', 
            ha='center', va='center', fontsize=16, transform=ax.transAxes)
    ax.set_title('High-Risk Patients Risk Factor Heatmap', fontsize=16, fontweight='bold', pad=20)
    
plt.tight_layout()
plt.savefig('outputs/critical_patients_heatmap.png', dpi=300, bbox_inches='tight')
print("✓ Critical patients heatmap saved: outputs/critical_patients_heatmap.png")

# Correlation Matrix
fig3, ax = plt.subplots(figsize=(12, 10))
corr_features = ['injury_severity_score', 'bleeding_level', 'consciousness_level', 
                 'vitals_stability_score', 'urgency_score', 'resource_stress', 
                 'evacuation_time_minutes', 'total_risk_score']
corr_matrix = df[corr_features].corr()
sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', center=0, 
            square=True, linewidths=1, cbar_kws={"shrink": 0.8}, ax=ax)
ax.set_title('Risk Factor Correlation Matrix', fontsize=16, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig('outputs/correlation_matrix.png', dpi=300, bbox_inches='tight')
print("✓ Correlation matrix saved: outputs/correlation_matrix.png")

print("\n" + "="*80)
print("VISUALIZATION GENERATION COMPLETE!")
print("="*80)
print("\nGenerated files:")
print("  • outputs/analysis_dashboard.png - Comprehensive 9-panel dashboard")
print("  • outputs/critical_patients_heatmap.png - Top 50 critical patients analysis")
print("  • outputs/correlation_matrix.png - Risk factor correlations")
