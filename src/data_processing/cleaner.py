"""
Medical Logic-Based Data Cleaning and Imputation
Handles missing values, conflicts, and outliers using domain knowledge
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple
from loguru import logger


class MedicalDataCleaner:
    """Intelligent data cleaning with medical reasoning"""
    
    # Medical logic rules
    INJURY_SEVERITY_ORDER = ['Mild', 'Moderate', 'Severe', 'Critical']
    CONSCIOUSNESS_LEVELS = ['Alert', 'Drowsy', 'Unconscious']
    MOBILITY_LEVELS = ['Mobile', 'Limited', 'Immobile']
    BLEEDING_SEVERITY = ['None', 'Minor', 'Major', 'Severe']
    RISK_LEVELS = ['Low', 'Medium', 'High']
    
    def __init__(self):
        self.quality_log = []
    
    def clean_medical_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Main cleaning pipeline for medical data
        
        Args:
            df: Raw medical DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        logger.info(f"Starting medical data cleaning: {len(df)} records")
        
        df = df.copy()
        
        # Basic standardization
        df = self._standardize_categorical_values(df)
        
        # Handle missing values
        df = self._impute_missing_medical_values(df)
        
        # Resolve conflicts
        df = self._resolve_medical_conflicts(df)
        
        # Handle outliers
        df = self._handle_age_outliers(df)
        
        logger.success(f"Medical data cleaning complete: {len(df)} records")
        return df
    
    def clean_environmental_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean environmental/logistics data
        
        Args:
            df: Raw environmental DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        logger.info(f"Starting environmental data cleaning: {len(df)} records")
        
        df = df.copy()
        
        # Standardize
        df = self._standardize_environmental_values(df)
        
        # Impute missing
        df = self._impute_missing_environmental_values(df)
        
        # Validate ranges
        df = self._validate_environmental_ranges(df)
        
        logger.success(f"Environmental data cleaning complete: {len(df)} records")
        return df
    
    def _standardize_categorical_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize categorical value formats"""
        
        # Injury severity
        if 'injury_severity' in df.columns:
            severity_map = {
                'mild': 'Mild', 'low': 'Mild',
                'moderate': 'Moderate', 'medium': 'Moderate',
                'severe': 'Severe', 'high': 'Severe',
                'critical': 'Critical', 'extreme': 'Critical'
            }
            df['injury_severity'] = df['injury_severity'].astype(str).str.lower().map(
                lambda x: severity_map.get(x, x.title())
            )
        
        # Consciousness
        if 'consciousness_level' in df.columns:
            consciousness_map = {
                'alert': 'Alert', 'awake': 'Alert', 'conscious': 'Alert',
                'drowsy': 'Drowsy', 'sleepy': 'Drowsy', 'lethargic': 'Drowsy',
                'unconscious': 'Unconscious', 'unresponsive': 'Unconscious'
            }
            df['consciousness_level'] = df['consciousness_level'].astype(str).str.lower().map(
                lambda x: consciousness_map.get(x, x.title())
            )
        
        # Mobility
        if 'mobility' in df.columns:
            mobility_map = {
                'mobile': 'Mobile', 'ambulatory': 'Mobile', 'walking': 'Mobile',
                'limited': 'Limited', 'assisted': 'Limited', 'partial': 'Limited',
                'immobile': 'Immobile', 'bedridden': 'Immobile', 'paralyzed': 'Immobile'
            }
            df['mobility'] = df['mobility'].astype(str).str.lower().map(
                lambda x: mobility_map.get(x, x.title())
            )
        
        return df
    
    def _impute_missing_medical_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Impute missing medical values using medical logic"""
        
        # Age: use median by location if available
        if 'age' in df.columns and df['age'].isnull().any():
            if 'location_id' in df.columns:
                df['age'] = df.groupby('location_id')['age'].transform(
                    lambda x: x.fillna(x.median())
                )
            df['age'] = df['age'].fillna(df['age'].median())
            self._log_quality_issue('age', 'missing_value', 'median_imputation')
        
        # Injury severity: infer from other symptoms
        if 'injury_severity' in df.columns and df['injury_severity'].isnull().any():
            df['injury_severity'] = self._infer_injury_severity(df)
        
        # Consciousness: infer from injury severity
        if 'consciousness_level' in df.columns and df['consciousness_level'].isnull().any():
            df['consciousness_level'] = df.apply(
                lambda row: self._infer_consciousness(row), axis=1
            )
        
        # Mobility: infer from injury severity and consciousness
        if 'mobility' in df.columns and df['mobility'].isnull().any():
            df['mobility'] = df.apply(
                lambda row: self._infer_mobility(row), axis=1
            )
        
        # Bleeding: assume None if not specified and injury is Mild/Moderate
        if 'bleeding_severity' in df.columns and df['bleeding_severity'].isnull().any():
            df['bleeding_severity'] = df.apply(
                lambda row: 'None' if pd.isnull(row['bleeding_severity']) and 
                            row.get('injury_severity') in ['Mild', 'Moderate'] 
                            else row['bleeding_severity'],
                axis=1
            )
        
        # Infection risk: default to Low for recent injuries, Medium otherwise
        if 'infection_risk' in df.columns and df['infection_risk'].isnull().any():
            df['infection_risk'] = df['infection_risk'].fillna('Low')
        
        return df
    
    def _infer_injury_severity(self, df: pd.DataFrame) -> pd.Series:
        """Infer injury severity from other indicators"""
        severity = df['injury_severity'].copy()
        
        for idx, row in df[severity.isnull()].iterrows():
            # Logic: If unconscious → likely Severe/Critical
            if row.get('consciousness_level') == 'Unconscious':
                severity.loc[idx] = 'Severe'
            # If immobile → Moderate/Severe
            elif row.get('mobility') == 'Immobile':
                severity.loc[idx] = 'Moderate'
            # If major bleeding → Severe
            elif row.get('bleeding_severity') in ['Major', 'Severe']:
                severity.loc[idx] = 'Severe'
            # Default to Moderate if unclear
            else:
                severity.loc[idx] = 'Moderate'
            
            self._log_quality_issue('injury_severity', 'missing_value', 'medical_inference')
        
        return severity
    
    def _infer_consciousness(self, row: pd.Series) -> str:
        """Infer consciousness level from injury severity"""
        if pd.notnull(row.get('consciousness_level')):
            return row['consciousness_level']
        
        severity = row.get('injury_severity')
        if severity == 'Critical':
            return 'Unconscious'
        elif severity == 'Severe':
            return 'Drowsy'
        else:
            return 'Alert'
    
    def _infer_mobility(self, row: pd.Series) -> str:
        """Infer mobility from injury and consciousness"""
        if pd.notnull(row.get('mobility')):
            return row['mobility']
        
        consciousness = row.get('consciousness_level')
        severity = row.get('injury_severity')
        
        if consciousness == 'Unconscious' or severity == 'Critical':
            return 'Immobile'
        elif severity == 'Severe':
            return 'Limited'
        else:
            return 'Mobile'
    
    def _resolve_medical_conflicts(self, df: pd.DataFrame) -> pd.DataFrame:
        """Resolve logical conflicts in medical data"""
        
        # Conflict: Unconscious but Mobile → Correct mobility to Immobile
        mask = (df['consciousness_level'] == 'Unconscious') & (df['mobility'] == 'Mobile')
        if mask.any():
            df.loc[mask, 'mobility'] = 'Immobile'
            self._log_quality_issue('mobility', 'conflict', 'consciousness_correction')
        
        # Conflict: Critical injury but Alert consciousness → Re-evaluate
        mask = (df['injury_severity'] == 'Critical') & (df['consciousness_level'] == 'Alert')
        if mask.any():
            df.loc[mask, 'injury_severity'] = 'Severe'
            self._log_quality_issue('injury_severity', 'conflict', 'consciousness_downgrade')
        
        # Conflict: No bleeding but bleeding severity listed → Clear bleeding
        if 'bleeding_severity' in df.columns and 'injury_severity' in df.columns:
            mask = (df['injury_severity'] == 'Mild') & (df['bleeding_severity'].isin(['Major', 'Severe']))
            if mask.any():
                df.loc[mask, 'bleeding_severity'] = 'Minor'
                self._log_quality_issue('bleeding_severity', 'conflict', 'injury_alignment')
        
        return df
    
    def _handle_age_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle age outliers (e.g., age > 120 or < 0)"""
        
        if 'age' not in df.columns:
            return df
        
        # Remove impossible ages
        mask = (df['age'] < 0) | (df['age'] > 120)
        if mask.any():
            df.loc[mask, 'age'] = df['age'].median()
            self._log_quality_issue('age', 'outlier', 'median_replacement')
        
        return df
    
    def _standardize_environmental_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize environmental data formats"""
        
        # Terrain accessibility
        if 'terrain_accessibility' in df.columns:
            access_map = {
                'easy': 'Easy', 'good': 'Easy', 'accessible': 'Easy',
                'moderate': 'Moderate', 'medium': 'Moderate',
                'difficult': 'Difficult', 'hard': 'Difficult',
                'inaccessible': 'Inaccessible', 'impossible': 'Inaccessible'
            }
            df['terrain_accessibility'] = df['terrain_accessibility'].astype(str).str.lower().map(
                lambda x: access_map.get(x, x.title())
            )
        
        return df
    
    def _impute_missing_environmental_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Impute missing environmental values"""
        
        # Evacuation time: use median by terrain type
        if 'evacuation_time_minutes' in df.columns and df['evacuation_time_minutes'].isnull().any():
            if 'terrain_accessibility' in df.columns:
                df['evacuation_time_minutes'] = df.groupby('terrain_accessibility')['evacuation_time_minutes'].transform(
                    lambda x: x.fillna(x.median())
                )
            df['evacuation_time_minutes'] = df['evacuation_time_minutes'].fillna(
                df['evacuation_time_minutes'].median()
            )
        
        # Medical staff: use median
        if 'total_medical_staff' in df.columns and df['total_medical_staff'].isnull().any():
            df['total_medical_staff'] = df['total_medical_staff'].fillna(
                df['total_medical_staff'].median()
            )
        
        # Supply units: conservative estimate
        if 'medical_supply_units' in df.columns and df['medical_supply_units'].isnull().any():
            df['medical_supply_units'] = df['medical_supply_units'].fillna(
                df['medical_supply_units'].quantile(0.25)  # Lower quartile - conservative
            )
        
        return df
    
    def _validate_environmental_ranges(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate and correct environmental value ranges"""
        
        # Evacuation time should be positive
        if 'evacuation_time_minutes' in df.columns:
            df.loc[df['evacuation_time_minutes'] < 0, 'evacuation_time_minutes'] = df['evacuation_time_minutes'].median()
        
        # Staff counts should be non-negative
        staff_columns = ['total_medical_staff', 'available_doctors', 'available_nurses']
        for col in staff_columns:
            if col in df.columns:
                df.loc[df[col] < 0, col] = 0
        
        return df
    
    def _log_quality_issue(self, field: str, issue_type: str, resolution: str):
        """Log data quality issues for audit trail"""
        self.quality_log.append({
            'field': field,
            'issue_type': issue_type,
            'resolution_method': resolution
        })
    
    def get_quality_report(self) -> pd.DataFrame:
        """Get data quality report"""
        return pd.DataFrame(self.quality_log)
