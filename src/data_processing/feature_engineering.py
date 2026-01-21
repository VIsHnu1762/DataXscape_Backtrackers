"""
Feature Engineering for Medical Prioritization
Derives intelligent features from medical and environmental data
"""

import pandas as pd
import numpy as np
from typing import Dict, Any
from loguru import logger


class FeatureEngineer:
    """Create derived features for ML model"""
    
    # Scoring weights (tuned for medical context)
    INJURY_WEIGHTS = {'Mild': 0.25, 'Moderate': 0.50, 'Severe': 0.75, 'Critical': 1.0}
    CONSCIOUSNESS_WEIGHTS = {'Alert': 0.0, 'Drowsy': 0.5, 'Unconscious': 1.0}
    MOBILITY_WEIGHTS = {'Mobile': 0.0, 'Limited': 0.5, 'Immobile': 1.0}
    BLEEDING_WEIGHTS = {'None': 0.0, 'Minor': 0.3, 'Major': 0.7, 'Severe': 1.0}
    INFECTION_WEIGHTS = {'Low': 0.2, 'Medium': 0.5, 'High': 1.0}
    TERRAIN_WEIGHTS = {'Easy': 0.0, 'Moderate': 0.4, 'Difficult': 0.7, 'Inaccessible': 1.0}
    
    def __init__(self):
        pass
    
    def engineer_features(
        self, 
        medical_df: pd.DataFrame, 
        environmental_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Create all engineered features
        
        Args:
            medical_df: Cleaned medical data
            environmental_df: Cleaned environmental data
            
        Returns:
            DataFrame with all features (medical + environmental + derived)
        """
        logger.info("Starting feature engineering...")
        
        # Merge datasets
        merged_df = medical_df.merge(
            environmental_df,
            on='location_id',
            how='left',
            suffixes=('', '_env')
        )
        
        logger.info(f"Merged dataset: {len(merged_df)} records")
        
        # Create medical features
        merged_df = self._create_medical_features(merged_df)
        
        # Create environmental features
        merged_df = self._create_environmental_features(merged_df)
        
        # Create composite features
        merged_df = self._create_composite_features(merged_df)
        
        # Create priority indicators
        merged_df = self._create_priority_indicators(merged_df)
        
        logger.success(f"Feature engineering complete: {len(merged_df.columns)} features")
        return merged_df
    
    def _create_medical_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create medical-related features"""
        
        # 1. Injury Severity Score (0-1)
        df['injury_severity_score'] = df['injury_severity'].map(self.INJURY_WEIGHTS)
        
        # 2. Vital Signs Stability Score (0-1, lower is better)
        df['consciousness_score'] = df['consciousness_level'].map(self.CONSCIOUSNESS_WEIGHTS)
        df['mobility_score'] = df['mobility'].map(self.MOBILITY_WEIGHTS)
        df['vital_signs_stability'] = (df['consciousness_score'] + df['mobility_score']) / 2
        
        # 3. Bleeding Severity Score (0-1)
        if 'bleeding_severity' in df.columns:
            df['bleeding_score'] = df['bleeding_severity'].map(self.BLEEDING_WEIGHTS).fillna(0)
        else:
            df['bleeding_score'] = 0
        
        # 4. Infection Risk Score (0-1)
        if 'infection_risk' in df.columns:
            df['infection_risk_score'] = df['infection_risk'].map(self.INFECTION_WEIGHTS).fillna(0.2)
        else:
            df['infection_risk_score'] = 0.2
        
        # 5. Age Vulnerability Score (U-shaped: children and elderly are vulnerable)
        df['age_vulnerability_score'] = df['age'].apply(self._calculate_age_vulnerability)
        
        # 6. Compound Injury Flag (multiple serious conditions)
        df['compound_injury_flag'] = (
            (df['injury_severity_score'] >= 0.5) &
            ((df['bleeding_score'] >= 0.5) | (df['infection_risk_score'] >= 0.5))
        ).astype(int)
        
        # 7. Consciousness Level Numeric (for ML)
        df['consciousness_level_numeric'] = df['consciousness_level'].map({
            'Alert': 1, 'Drowsy': 2, 'Unconscious': 3
        })
        
        # 8. Mobility Constraint Index (0-1)
        df['mobility_constraint_index'] = df['mobility_score']
        
        return df
    
    def _create_environmental_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create environment-related features"""
        
        # 1. Terrain Accessibility Score (0-1, higher means worse)
        if 'terrain_accessibility' in df.columns:
            df['terrain_accessibility_score'] = df['terrain_accessibility'].map(
                self.TERRAIN_WEIGHTS
            ).fillna(0.5)
        else:
            df['terrain_accessibility_score'] = 0.5
        
        # 2. Evacuation Delay Score (normalized 0-1)
        if 'evacuation_time_minutes' in df.columns:
            max_time = df['evacuation_time_minutes'].quantile(0.95)
            df['evacuation_delay_score'] = np.clip(
                df['evacuation_time_minutes'] / max_time, 0, 1
            )
        else:
            df['evacuation_delay_score'] = 0.5
        
        # 3. Medical Supply Stress Ratio
        # Ratio of patients to supply units (higher = more stress)
        if 'medical_supply_units' in df.columns:
            patients_per_location = df.groupby('location_id')['patient_id'].transform('count')
            df['supply_stress_ratio'] = patients_per_location / (df['medical_supply_units'] + 1)
            df['supply_stress_ratio'] = np.clip(df['supply_stress_ratio'], 0, 10) / 10
        else:
            df['supply_stress_ratio'] = 0.5
        
        # 4. Staff Availability Ratio
        if 'total_medical_staff' in df.columns:
            patients_per_location = df.groupby('location_id')['patient_id'].transform('count')
            df['staff_availability_ratio'] = patients_per_location / (df['total_medical_staff'] + 1)
            df['staff_availability_ratio'] = np.clip(df['staff_availability_ratio'], 0, 20) / 20
        else:
            df['staff_availability_ratio'] = 0.5
        
        # 5. Power Reliability Score
        if 'power_availability' in df.columns:
            power_map = {'Stable': 0.0, 'Intermittent': 0.5, 'None': 1.0}
            df['power_reliability_score'] = df['power_availability'].map(power_map).fillna(0.5)
        else:
            df['power_reliability_score'] = 0.5
        
        # 6. Communication Delay Score
        if 'communication_delay_seconds' in df.columns:
            max_delay = df['communication_delay_seconds'].quantile(0.95)
            df['communication_delay_score'] = np.clip(
                df['communication_delay_seconds'] / max_delay, 0, 1
            )
        else:
            df['communication_delay_score'] = 0.5
        
        return df
    
    def _create_composite_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create composite features combining medical + environmental"""
        
        # 1. Urgency Score (medical urgency only)
        df['urgency_score'] = (
            df['injury_severity_score'] * 0.40 +
            df['vital_signs_stability'] * 0.30 +
            df['bleeding_score'] * 0.20 +
            df['infection_risk_score'] * 0.10
        )
        
        # 2. Response Capability Index (how hard is it to respond?)
        df['response_capability_index'] = (
            df['terrain_accessibility_score'] * 0.35 +
            df['evacuation_delay_score'] * 0.35 +
            df['communication_delay_score'] * 0.15 +
            df['power_reliability_score'] * 0.15
        )
        
        # 3. Resource Stress Index (supply vs demand)
        df['resource_stress_index'] = (
            df['supply_stress_ratio'] * 0.60 +
            df['staff_availability_ratio'] * 0.40
        )
        
        # 4. Terrain Penalty Score (medical urgency + terrain difficulty)
        df['terrain_penalty_score'] = (
            df['urgency_score'] * df['terrain_accessibility_score']
        )
        
        # 5. Total Risk Score (comprehensive risk assessment)
        df['total_risk_score'] = (
            df['urgency_score'] * 0.50 +
            df['response_capability_index'] * 0.25 +
            df['resource_stress_index'] * 0.25
        )
        
        # 6. Critical Flag (binary indicator for top-priority cases)
        df['critical_flag'] = (df['total_risk_score'] >= 0.75).astype(int)
        
        return df
    
    def _create_priority_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create priority level indicators"""
        
        # Priority Level (4-tier system)
        df['priority_level'] = pd.cut(
            df['total_risk_score'],
            bins=[0, 0.25, 0.50, 0.75, 1.0],
            labels=['STABLE', 'MODERATE', 'URGENT', 'CRITICAL'],
            include_lowest=True
        )
        
        # Priority Rank within location
        df['priority_rank'] = df.groupby('location_id')['total_risk_score'].rank(
            method='dense', ascending=False
        )
        
        # Top N flag (top 10% most critical)
        threshold_90 = df['total_risk_score'].quantile(0.90)
        df['top_10_percent_flag'] = (df['total_risk_score'] >= threshold_90).astype(int)
        
        return df
    
    @staticmethod
    def _calculate_age_vulnerability(age: float) -> float:
        """
        Calculate age-based vulnerability score (U-shaped curve)
        Children (0-10) and elderly (65+) are more vulnerable
        
        Returns: 0-1 score where higher means more vulnerable
        """
        if pd.isnull(age):
            return 0.3  # Default moderate vulnerability
        
        if age <= 10:
            return 0.8  # Children are very vulnerable
        elif age <= 18:
            return 0.4  # Adolescents moderately vulnerable
        elif age <= 65:
            return 0.2  # Adults least vulnerable
        elif age <= 75:
            return 0.5  # Early elderly moderately vulnerable
        else:
            return 0.8  # Very elderly are very vulnerable
    
    def get_feature_list(self) -> Dict[str, list]:
        """Get categorized list of all features"""
        return {
            'medical_features': [
                'injury_severity_score',
                'vital_signs_stability',
                'bleeding_score',
                'infection_risk_score',
                'age_vulnerability_score',
                'compound_injury_flag',
                'consciousness_level_numeric',
                'mobility_constraint_index'
            ],
            'environmental_features': [
                'terrain_accessibility_score',
                'evacuation_delay_score',
                'supply_stress_ratio',
                'staff_availability_ratio',
                'power_reliability_score',
                'communication_delay_score'
            ],
            'composite_features': [
                'urgency_score',
                'response_capability_index',
                'resource_stress_index',
                'terrain_penalty_score',
                'total_risk_score'
            ],
            'target_features': [
                'priority_level',
                'critical_flag',
                'priority_rank',
                'top_10_percent_flag'
            ]
        }
