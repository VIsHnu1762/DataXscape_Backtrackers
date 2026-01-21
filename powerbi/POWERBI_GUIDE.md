# Power BI Data Visualization Guide

## MEDTRIAGE AI - Power BI Integration

### 📊 Overview

This guide provides specifications for creating Power BI visualizations for the MEDTRIAGE AI Emergency Prioritization System.

---

## 🎯 Key Performance Indicators (KPIs)

### Dashboard 1: Executive Summary

**KPI Cards:**
1. **Total Patients** - Count of all patients
2. **Critical Cases** - Count where Priority = CRITICAL (Red)
3. **Urgent Cases** - Count where Priority = URGENT (Orange)
4. **Average Urgency Score** - Mean of total_risk_score (0-1 scale)
5. **Locations Under Stress** - Count of locations with resource_stress_index > 0.7

---

## 📈 Required Visualizations

### 1. Priority Distribution (Donut Chart)
- **Data**: predicted_priority
- **Values**: Count of patients
- **Colors**: 
  - CRITICAL: Red (#DC3545)
  - URGENT: Orange (#FD7E14)
  - MODERATE: Yellow (#FFC107)
  - STABLE: Green (#28A745)
- **Title**: "Patient Priority Distribution"

### 2. Injury Severity vs Priority (Stacked Bar Chart)
- **Axis**: injury_severity (Mild, Moderate, Severe, Critical)
- **Legend**: predicted_priority
- **Values**: Count of patients
- **Title**: "Injury Severity Impact on Prioritization"

### 3. Terrain Accessibility Impact (Column Chart)
- **Axis**: terrain_accessibility (Easy, Moderate, Difficult, Inaccessible)
- **Values**: Average total_risk_score
- **Title**: "Terrain Impact on Patient Risk"
- **Y-Axis**: 0-1 scale

### 4. Supply vs Demand (Scatter Plot)
- **X-Axis**: medical_supply_units
- **Y-Axis**: Patient count per location
- **Size**: total_risk_score (average)
- **Color**: Gradient by resource_stress_index
- **Title**: "Medical Supply Adequacy Analysis"

### 5. Top 10 Critical Patients (Table)
- **Columns**:
  - patient_id
  - age
  - injury_severity
  - predicted_priority
  - total_risk_score (formatted as %)
  - recommended_actions
- **Sort**: total_risk_score descending
- **Filter**: Top 10
- **Conditional Formatting**: Red highlight for CRITICAL

### 6. Age Distribution by Priority (Area Chart)
- **X-Axis**: age_group (Child, Young Adult, Adult, Senior, Elderly)
- **Y-Axis**: Count of patients
- **Legend**: predicted_priority (stacked)
- **Title**: "Age Vulnerability Analysis"

### 7. Factor Contribution (Waterfall Chart)
- **Categories**:
  - Injury Severity
  - Vital Signs
  - Environmental Constraints
  - Resource Availability
- **Values**: Average contribution scores
- **Title**: "Risk Factor Contribution Breakdown"

### 8. Location Heatmap (Map Visual)
- **Location**: latitude, longitude (if available) OR location_id
- **Size**: Count of critical patients
- **Color**: Average urgency_score
- **Tooltip**: 
  - Location name
  - Total patients
  - Critical count
  - Supply stress ratio
- **Title**: "Critical Patient Geographic Distribution"

### 9. Evacuation Time vs Priority (Line + Column Chart)
- **X-Axis**: Evacuation time bins (0-30, 30-60, 60-120, 120+ minutes)
- **Column Values**: Patient count
- **Line Values**: Average total_risk_score
- **Title**: "Evacuation Delay Impact on Risk"

### 10. Response Capability Matrix (Matrix Visual)
- **Rows**: location_id
- **Columns**: predicted_priority
- **Values**: Count of patients
- **Heat Map**: By count (darker = more patients)
- **Title**: "Location-Priority Matrix"

---

## 🔍 Slicers & Filters

Add the following interactive filters:

1. **Priority Level** (Dropdown/Buttons)
   - All, CRITICAL, URGENT, MODERATE, STABLE

2. **Injury Severity** (Dropdown)
   - All, Mild, Moderate, Severe, Critical

3. **Location** (Dropdown with search)
   - All locations + individual selection

4. **Age Range** (Slider)
   - 0-120 years

5. **Risk Score Range** (Slider)
   - 0.0 - 1.0

6. **Terrain Accessibility** (Buttons)
   - All, Easy, Moderate, Difficult, Inaccessible

---

## 📊 Dashboard Layout

### Page 1: Executive Dashboard
```
┌─────────────────────────────────────────────────────┐
│  KPI Cards: Total | Critical | Urgent | Avg Score  │
├──────────────────────┬──────────────────────────────┤
│ Priority Donut       │  Age Distribution Area Chart│
│ Chart (Left)         │  (Right)                     │
├──────────────────────┴──────────────────────────────┤
│ Injury Severity vs Priority Stacked Bar             │
├──────────────────────┬──────────────────────────────┤
│ Terrain Impact       │  Top 10 Critical Patients    │
│ Column Chart         │  Table                       │
└──────────────────────┴──────────────────────────────┘
```

### Page 2: Operational Analytics
```
┌─────────────────────────────────────────────────────┐
│  Slicers: Priority | Injury | Location             │
├──────────────────────┬──────────────────────────────┤
│ Supply vs Demand     │  Evacuation Time Impact      │
│ Scatter Plot         │  Line + Column Chart         │
├──────────────────────┴──────────────────────────────┤
│ Location Heatmap (Full Width)                       │
├──────────────────────────────────────────────────────┤
│ Response Capability Matrix                          │
└──────────────────────────────────────────────────────┘
```

### Page 3: Factor Analysis
```
┌─────────────────────────────────────────────────────┐
│  Factor Contribution Waterfall Chart                │
├──────────────────────┬──────────────────────────────┤
│ Detailed Patient     │  Medical Reasoning           │
│ Factors Table        │  Text Display                │
└──────────────────────┴──────────────────────────────┘
```

---

## 🎨 Color Scheme

**Priority Colors:**
- CRITICAL: `#DC3545` (Red)
- URGENT: `#FD7E14` (Orange)
- MODERATE: `#FFC107` (Yellow)
- STABLE: `#28A745` (Green)

**Score Gradient:**
- Low (0-0.25): `#D4EDDA` (Light Green)
- Medium (0.25-0.5): `#FFF3CD` (Light Yellow)
- High (0.5-0.75): `#FFE5CC` (Light Orange)
- Critical (0.75-1.0): `#F8D7DA` (Light Red)

---

## 📥 Data Connection

### Power BI Desktop Setup

1. **Get Data** → Text/CSV
2. **Select File**: `powerbi_dataset_YYYYMMDD_HHMMSS.csv`
3. **Load** data into Power BI

### Data Model Relationships

If using multiple tables:
- **Patients** (1) → (Many) **Decisions** on patient_id
- **Locations** (1) → (Many) **Patients** on location_id
- **Locations** (1) → (Many) **Environmental Factors** on location_id

---

## 🔄 Calculated Measures (DAX)

```dax
// Critical Patient Percentage
Critical % = 
DIVIDE(
    COUNTROWS(FILTER('Dataset', 'Dataset'[predicted_priority] = "CRITICAL")),
    COUNTROWS('Dataset'),
    0
) * 100

// Average Risk by Location
Avg Risk by Location = 
AVERAGEX(
    VALUES('Dataset'[location_id]),
    CALCULATE(AVERAGE('Dataset'[total_risk_score]))
)

// High Risk Flag
High Risk = IF('Dataset'[total_risk_score] >= 0.75, "High Risk", "Standard")

// Supply Adequacy
Supply Status = 
IF(
    'Dataset'[supply_stress_ratio] > 0.7,
    "Critical",
    IF(
        'Dataset'[supply_stress_ratio] > 0.5,
        "Strained",
        "Adequate"
    )
)

// Critical Cases Count
Critical Count = 
CALCULATE(
    COUNTROWS('Dataset'),
    'Dataset'[predicted_priority] = "CRITICAL"
)
```

---

## 📱 Mobile Layout Recommendations

For mobile/tablet view:
1. Stack visualizations vertically
2. Prioritize KPI cards at top
3. Use collapsible sections
4. Limit tables to 5 columns max
5. Enable drill-through on location map

---

## 🔔 Alerts & Bookmarks

### Recommended Alerts
1. **Critical Surge**: When critical_count > 10% of total
2. **Supply Critical**: When any location has supply_stress_ratio > 0.8
3. **Evacuation Delay**: When avg evacuation_time > 90 minutes

### Bookmarks
1. **Critical View**: Filter to CRITICAL + URGENT only
2. **Resource Analysis**: Focus on supply and staff metrics
3. **Geographic View**: Highlight location-based visuals

---

## 📤 Export Options

Enable export for:
- PDF reports (Executive Summary)
- Excel data tables
- PowerPoint slides (auto-generated)

---

## 🎓 Training Materials

### Key Insights to Communicate

1. **Priority Distribution**: Shows triage effectiveness
2. **Terrain Impact**: Highlights logistical challenges
3. **Supply Adequacy**: Identifies resource gaps
4. **Factor Analysis**: Explains AI decision-making

### User Guide

Provide training on:
- How to filter by location
- Understanding urgency scores (0-1 scale)
- Reading medical reasoning explanations
- Exporting action lists for field teams

---

## 📞 Support

For Power BI implementation questions:
- Refer to `powerbi_dataset_*.csv` for data structure
- Check `summary_statistics_*.json` for validation
- Review `explanations_*.csv` for reasoning details

---

**Last Updated**: Generated by MEDTRIAGE AI System
