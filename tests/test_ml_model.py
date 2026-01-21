"""
Test suite for ML model components
"""

import pytest
import pandas as pd
import numpy as np
from src.models import PrioritizationModel
from src.data_processing import FeatureEngineer


class TestPrioritizationModel:
    """Test ML model functionality"""
    
    @pytest.fixture
    def sample_features(self):
        """Create sample feature data for training"""
        np.random.seed(42)
        n_samples = 100
        
        data = {
            'injury_severity_score': np.random.uniform(0, 1, n_samples),
            'vital_signs_stability': np.random.uniform(0, 1, n_samples),
            'bleeding_score': np.random.uniform(0, 1, n_samples),
            'infection_risk_score': np.random.uniform(0, 1, n_samples),
            'age_vulnerability_score': np.random.uniform(0, 1, n_samples),
            'terrain_accessibility_score': np.random.uniform(0, 1, n_samples),
            'evacuation_delay_score': np.random.uniform(0, 1, n_samples),
            'supply_stress_ratio': np.random.uniform(0, 1, n_samples),
            'staff_availability_ratio': np.random.uniform(0, 1, n_samples),
            'urgency_score': np.random.uniform(0, 1, n_samples),
            'response_capability_index': np.random.uniform(0, 1, n_samples),
            'resource_stress_index': np.random.uniform(0, 1, n_samples),
            'total_risk_score': np.random.uniform(0, 1, n_samples),
            'compound_injury_flag': np.random.randint(0, 2, n_samples),
            'consciousness_level_numeric': np.random.randint(1, 4, n_samples),
            'mobility_constraint_index': np.random.uniform(0, 1, n_samples),
            'terrain_penalty_score': np.random.uniform(0, 1, n_samples),
            'power_reliability_score': np.random.uniform(0, 1, n_samples),
            'communication_delay_score': np.random.uniform(0, 1, n_samples)
        }
        
        df = pd.DataFrame(data)
        
        # Create priority levels based on total_risk_score
        df['priority_level'] = pd.cut(
            df['total_risk_score'],
            bins=[0, 0.25, 0.50, 0.75, 1.0],
            labels=['STABLE', 'MODERATE', 'URGENT', 'CRITICAL'],
            include_lowest=True
        )
        
        return df
    
    def test_initialization(self):
        """Test model initialization"""
        model = PrioritizationModel()
        assert model is not None
        assert model.model is None  # Not trained yet
    
    def test_data_preparation(self, sample_features):
        """Test data preparation for training"""
        model = PrioritizationModel()
        X, y, feature_names = model.prepare_training_data(sample_features)
        
        assert len(X) == len(sample_features)
        assert len(y) == len(sample_features)
        assert len(feature_names) > 0
        assert X.isnull().sum().sum() == 0  # No missing values
    
    def test_model_training(self, sample_features):
        """Test model training"""
        model = PrioritizationModel()
        X, y, _ = model.prepare_training_data(sample_features)
        
        metrics = model.train(X, y, model_type='xgboost')
        
        assert model.model is not None
        assert 'accuracy' in metrics
        assert metrics['accuracy'] > 0.5  # Better than random
        assert 'f1_score' in metrics
    
    def test_prediction(self, sample_features):
        """Test model prediction"""
        model = PrioritizationModel()
        X, y, _ = model.prepare_training_data(sample_features)
        
        model.train(X, y)
        predictions, probabilities, results_df = model.predict(X)
        
        assert len(predictions) == len(X)
        assert len(probabilities) == len(X)
        assert probabilities.shape[1] == 4  # 4 classes
        assert 'predicted_priority' in results_df.columns
        assert 'confidence_score' in results_df.columns
    
    def test_feature_importance(self, sample_features):
        """Test feature importance extraction"""
        model = PrioritizationModel()
        X, y, _ = model.prepare_training_data(sample_features)
        
        model.train(X, y)
        
        assert model.feature_importance is not None
        assert len(model.feature_importance) > 0
        assert 'feature' in model.feature_importance.columns
        assert 'importance' in model.feature_importance.columns
    
    def test_contributing_factors(self, sample_features):
        """Test top contributing factors extraction"""
        model = PrioritizationModel()
        X, y, _ = model.prepare_training_data(sample_features)
        
        model.train(X, y)
        contributions = model.get_top_contributing_factors(X, 0)
        
        assert isinstance(contributions, dict)
        assert len(contributions) > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
