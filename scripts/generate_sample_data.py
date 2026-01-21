# Sample Medical Dataset Generator
# Use this to create synthetic data for testing

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)

# Configuration
NUM_PATIENTS = 500
NUM_LOCATIONS = 20

# Generate locations first
locations = []
for i in range(NUM_LOCATIONS):
    locations.append({
        'location_id': f'LOC_{i+1:03d}',
        'location_name': f'Camp {chr(65 + i % 26)}{i//26 + 1}',
        'region': random.choice(['North', 'South', 'East', 'West', 'Central'])
    })

location_df = pd.DataFrame(locations)

# Generate medical dataset
medical_data = []

injury_severities = ['Mild', 'Moderate', 'Severe', 'Critical']
consciousness_levels = ['Alert', 'Drowsy', 'Unconscious']
mobility_levels = ['Mobile', 'Limited', 'Immobile']
bleeding_severities = ['None', 'Minor', 'Major', 'Severe']
infection_risks = ['Low', 'Medium', 'High']

for i in range(NUM_PATIENTS):
    # Base injury severity
    injury = np.random.choice(
        injury_severities, 
        p=[0.30, 0.35, 0.25, 0.10]  # More mild/moderate, fewer critical
    )
    
    # Consciousness correlated with injury
    if injury == 'Critical':
        consciousness = np.random.choice(consciousness_levels, p=[0.1, 0.3, 0.6])
    elif injury == 'Severe':
        consciousness = np.random.choice(consciousness_levels, p=[0.3, 0.5, 0.2])
    else:
        consciousness = np.random.choice(consciousness_levels, p=[0.8, 0.15, 0.05])
    
    # Mobility correlated with consciousness and injury
    if consciousness == 'Unconscious' or injury == 'Critical':
        mobility = np.random.choice(mobility_levels, p=[0.05, 0.15, 0.80])
    elif injury == 'Severe':
        mobility = np.random.choice(mobility_levels, p=[0.2, 0.5, 0.3])
    else:
        mobility = np.random.choice(mobility_levels, p=[0.7, 0.25, 0.05])
    
    # Bleeding
    if injury in ['Severe', 'Critical']:
        bleeding = np.random.choice(bleeding_severities, p=[0.1, 0.3, 0.4, 0.2])
    else:
        bleeding = np.random.choice(bleeding_severities, p=[0.5, 0.4, 0.08, 0.02])
    
    # Infection risk
    infection = np.random.choice(infection_risks, p=[0.5, 0.35, 0.15])
    
    # Age (U-shaped vulnerability: children and elderly)
    age = int(np.random.choice([
        np.random.uniform(0, 12),    # Children
        np.random.uniform(18, 65),   # Adults (most common)
        np.random.uniform(65, 90)    # Elderly
    ], p=[0.15, 0.70, 0.15]))
    
    # Introduce some missing values (10%)
    def maybe_null(value):
        return value if random.random() > 0.10 else np.nan
    
    patient = {
        'patient_id': f'P_{i+1:05d}',
        'location_id': random.choice(location_df['location_id'].tolist()),
        'age': maybe_null(age),
        'gender': random.choice(['Male', 'Female', 'Other']),
        'injury_severity': maybe_null(injury),
        'primary_symptoms': random.choice([
            'Trauma, bleeding', 'Fracture, pain', 'Burns', 
            'Respiratory distress', 'Abdominal pain', 'Head injury'
        ]),
        'consciousness_level': maybe_null(consciousness),
        'mobility': maybe_null(mobility),
        'bleeding_severity': maybe_null(bleeding),
        'infection_risk': maybe_null(infection),
        'chronic_conditions': random.choice([None, 'Diabetes', 'Hypertension', 'Asthma']),
        'admission_time': (datetime.now() - timedelta(hours=random.randint(0, 72))).isoformat()
    }
    
    medical_data.append(patient)

medical_df = pd.DataFrame(medical_data)

# Generate environmental dataset
environmental_data = []

terrain_types = ['Urban', 'Rural', 'Mountain', 'Desert', 'Coastal']
terrain_accessibility = ['Easy', 'Moderate', 'Difficult', 'Inaccessible']
power_availability = ['Stable', 'Intermittent', 'None']
communication_status = ['Good', 'Poor', 'None']

for loc in location_df['location_id']:
    terrain = np.random.choice(terrain_accessibility, p=[0.25, 0.35, 0.30, 0.10])
    
    # Evacuation time correlated with terrain
    if terrain == 'Easy':
        evac_time = int(np.random.uniform(15, 45))
    elif terrain == 'Moderate':
        evac_time = int(np.random.uniform(30, 90))
    elif terrain == 'Difficult':
        evac_time = int(np.random.uniform(60, 180))
    else:
        evac_time = int(np.random.uniform(120, 300))
    
    env = {
        'location_id': loc,
        'terrain_type': random.choice(terrain_types),
        'terrain_accessibility': terrain,
        'evacuation_time_minutes': evac_time,
        'distance_to_hospital_km': int(np.random.uniform(5, 200)),
        'power_availability': np.random.choice(power_availability, p=[0.4, 0.4, 0.2]),
        'communication_status': np.random.choice(communication_status, p=[0.5, 0.35, 0.15]),
        'communication_delay_seconds': int(np.random.exponential(10)),
        'medical_supply_units': int(np.random.uniform(50, 500)),
        'total_medical_staff': int(np.random.uniform(5, 50)),
        'available_doctors': int(np.random.uniform(1, 10)),
        'available_nurses': int(np.random.uniform(3, 20)),
        'weather_condition': random.choice(['Clear', 'Rain', 'Storm', 'Fog', None])
    }
    
    environmental_data.append(env)

environmental_df = pd.DataFrame(environmental_data)

# Save to CSV
medical_df.to_csv('data/raw/medical_dataset.csv', index=False)
environmental_df.to_csv('data/raw/environmental_dataset.csv', index=False)

print("✅ Sample datasets generated!")
print(f"📊 Medical dataset: {len(medical_df)} patients")
print(f"📍 Environmental dataset: {len(environmental_df)} locations")
print(f"📁 Saved to data/raw/")
print(f"\nPriority distribution (estimated):")
print(medical_df['injury_severity'].value_counts())
