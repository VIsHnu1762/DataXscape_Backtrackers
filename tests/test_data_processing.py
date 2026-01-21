"""
Test suite for data processing components
"""

import pytest
import pandas as pd
import numpy as np
from src.data_processing import MedicalDataCleaner, FeatureEngineer


class TestMedicalDataCleaner:
    """Test data cleaning functionality"""
    
    @pytest.fixture
    def sample_medical_data(self):
        """Create sample medical dataset"""
        return pd.DataFrame({
            'patient_id': ['P001', 'P002', 'P003', 'P004'],
            'location_id': ['L001', 'L001', 'L002', 'L002'],
            'age': [45, np.nan, 75, 12],
            'injury_severity': ['Severe', np.nan, 'Critical', 'Moderate'],
            'consciousness_level': ['Alert', 'Drowsy', np.nan, 'Alert'],
            'mobility': ['Limited', np.nan, 'Immobile', 'Mobile'],
            'bleeding_severity': ['Major', 'Minor', np.nan, 'None'],
            'infection_risk': ['High', np.nan, 'High', 'Low']
        })
    
    def test_initialization(self):
        """Test cleaner initialization"""
        cleaner = MedicalDataCleaner()
        assert cleaner is not None
        assert isinstance(cleaner.quality_log, list)
    
    def test_missing_value_imputation(self, sample_medical_data):
        """Test that missing values are imputed"""
        cleaner = MedicalDataCleaner()
        cleaned = cleaner.clean_medical_data(sample_medical_data)
        
        # Age should be filled
        assert cleaned['age'].isnull().sum() == 0
        
        # Injury severity should be filled
        assert cleaned['injury_severity'].isnull().sum() == 0
    
    def test_conflict_resolution(self):
        """Test medical conflict resolution"""
        cleaner = MedicalDataCleaner()
        
        # Test case: Unconscious but Mobile (conflict)
        data = pd.DataFrame({
            'patient_id': ['P001'],
            'location_id': ['L001'],
            'age': [45],
            'injury_severity': ['Critical'],
            'consciousness_level': ['Unconscious'],
            'mobility': ['Mobile'],  # Conflict!
            'bleeding_severity': ['None'],
            'infection_risk': ['Low']
        })
        
        cleaned = cleaner.clean_medical_data(data)
        
        # Should be corrected to Immobile
        assert cleaned.iloc[0]['mobility'] == 'Immobile'
    
    def test_quality_log(self, sample_medical_data):
        """Test that quality issues are logged"""
        cleaner = MedicalDataCleaner()
        cleaner.clean_medical_data(sample_medical_data)
        
        log = cleaner.get_quality_report()
        assert len(log) > 0
        assert 'field' in log.columns


class TestFeatureEngineer:
    """Test feature engineering functionality"""
    
    @pytest.fixture
    def sample_data(self):
        """Create sample processed data"""
        medical = pd.DataFrame({
            'patient_id': ['P001', 'P002'],
            'location_id': ['L001', 'L001'],
            'age': [45, 75],
            'injury_severity': ['Severe', 'Critical'],
            'consciousness_level': ['Drowsy', 'Unconscious'],
            'mobility': ['Limited', 'Immobile'],
            'bleeding_severity': ['Major', 'Severe'],
            'infection_risk': ['High', 'High']
        })
        
        environmental = pd.DataFrame({
            'location_id': ['L001'],
            'terrain_accessibility': ['Difficult'],
            'evacuation_time_minutes': [120],
            'medical_supply_units': [100],
            'total_medical_staff': [10],
            'power_availability': ['Intermittent'],
            'communication_delay_seconds': [30]
        })
        
        return medical, environmental
    
    def test_initialization(self):
        """Test engineer initialization"""
        engineer = FeatureEngineer()
        assert engineer is not None
    
    def test_feature_creation(self, sample_data):
        """Test that features are created"""
        medical, environmental = sample_data
        engineer = FeatureEngineer()
        
        features = engineer.engineer_features(medical, environmental)
        
        # Check key features exist
        assert 'injury_severity_score' in features.columns
        assert 'urgency_score' in features.columns
        assert 'total_risk_score' in features.columns
        assert 'priority_level' in features.columns
    
    def test_score_ranges(self, sample_data):
        """Test that scores are in valid ranges (0-1)"""
        medical, environmental = sample_data
        engineer = FeatureEngineer()
        
        features = engineer.engineer_features(medical, environmental)
        
        # All score columns should be 0-1
        score_columns = [
            'injury_severity_score', 'urgency_score', 
            'total_risk_score', 'response_capability_index'
        ]
        
        for col in score_columns:
            assert features[col].min() >= 0
            assert features[col].max() <= 1
    
    def test_priority_assignment(self, sample_data):
        """Test priority level assignment"""
        medical, environmental = sample_data
        engineer = FeatureEngineer()
        
        features = engineer.engineer_features(medical, environmental)
        
        # Should have priority levels
        assert 'priority_level' in features.columns
        priorities = features['priority_level'].unique()
        
        # Should be valid priority levels
        valid_priorities = ['STABLE', 'MODERATE', 'URGENT', 'CRITICAL']
        for p in priorities:
            assert p in valid_priorities


class TestIntegration:
    """Integration tests for full pipeline"""
    
    def test_end_to_end_processing(self):
        """Test complete data processing flow"""
        # Create sample data
        medical = pd.DataFrame({
            'patient_id': ['P001', 'P002', 'P003'],
            'location_id': ['L001', 'L001', 'L002'],
            'age': [45, np.nan, 75],
            'injury_severity': ['Severe', 'Moderate', np.nan],
            'consciousness_level': ['Drowsy', 'Alert', 'Unconscious'],
            'mobility': ['Limited', 'Mobile', 'Immobile'],
            'bleeding_severity': ['Major', 'Minor', 'Severe'],
            'infection_risk': ['High', 'Low', 'High']
        })
        
        environmental = pd.DataFrame({
            'location_id': ['L001', 'L002'],
            'terrain_accessibility': ['Difficult', 'Easy'],
            'evacuation_time_minutes': [120, 30],
            'medical_supply_units': [100, 200],
            'total_medical_staff': [10, 20],
            'power_availability': ['Intermittent', 'Stable'],
            'communication_delay_seconds': [30, 5]
        })
        
        # Process
        cleaner = MedicalDataCleaner()
        engineer = FeatureEngineer()
        
        medical_clean = cleaner.clean_medical_data(medical)
        environmental_clean = cleaner.clean_environmental_data(environmental)
        
        features = engineer.engineer_features(medical_clean, environmental_clean)
        
        # Validate
        assert len(features) == 3
        assert features['total_risk_score'].isnull().sum() == 0
        assert 'priority_level' in features.columns


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
