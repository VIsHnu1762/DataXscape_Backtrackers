"""
Machine Learning Model for Patient Prioritization
XGBoost and Random Forest implementation
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple, List
import joblib
from pathlib import Path
import yaml

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report, confusion_matrix, 
    accuracy_score, f1_score, roc_auc_score
)
import xgboost as xgb
from loguru import logger


class PrioritizationModel:
    """ML model for patient prioritization"""
    
    def __init__(self, config_path: str = None):
        """Initialize model with configuration"""
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"
        
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.model_config = self.config['models']
        self.feature_config = self.config['features']
        
        self.model = None
        self.feature_importance = None
        self.training_metrics = {}
    
    def prepare_training_data(
        self, 
        df: pd.DataFrame
    ) -> Tuple[pd.DataFrame, pd.Series, List[str]]:
        """
        Prepare features and target for training
        
        Args:
            df: Feature-engineered DataFrame
            
        Returns:
            X: Feature matrix
            y: Target variable (priority level)
            feature_names: List of feature column names
        """
        # Define feature columns
        feature_columns = (
            self.feature_config['medical_features'] +
            self.feature_config['environmental_features'] +
            self.feature_config['composite_features']
        )
        
        # Filter to available columns
        available_features = [col for col in feature_columns if col in df.columns]
        
        logger.info(f"Using {len(available_features)} features for training")
        
        # Prepare X and y
        X = df[available_features].copy()
        
        # Target: priority level (mapped to numeric)
        priority_map = {'STABLE': 0, 'MODERATE': 1, 'URGENT': 2, 'CRITICAL': 3}
        y = df['priority_level'].map(priority_map)
        
        # Handle any remaining missing values
        X = X.fillna(X.median())
        
        return X, y, available_features
    
    def train(
        self, 
        X: pd.DataFrame, 
        y: pd.Series,
        model_type: str = None
    ) -> Dict[str, Any]:
        """
        Train prioritization model
        
        Args:
            X: Feature matrix
            y: Target variable
            model_type: 'xgboost' or 'random_forest'
            
        Returns:
            Training metrics dictionary
        """
        if model_type is None:
            model_type = self.model_config['primary_model']
        
        logger.info(f"Training {model_type} model...")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, 
            test_size=self.config['evaluation']['test_split'],
            random_state=42,
            stratify=y
        )
        
        # Train model
        if model_type == 'xgboost':
            self.model = self._train_xgboost(X_train, y_train)
        elif model_type == 'random_forest':
            self.model = self._train_random_forest(X_train, y_train)
        else:
            raise ValueError(f"Unknown model type: {model_type}")
        
        # Evaluate
        metrics = self._evaluate_model(X_test, y_test)
        self.training_metrics = metrics
        
        # Feature importance
        self.feature_importance = self._get_feature_importance(X.columns)
        
        logger.success(f"Model training complete. Accuracy: {metrics['accuracy']:.3f}")
        return metrics
    
    def _train_xgboost(self, X_train: pd.DataFrame, y_train: pd.Series):
        """Train XGBoost model"""
        xgb_config = self.model_config['xgboost']
        
        model = xgb.XGBClassifier(
            n_estimators=xgb_config['n_estimators'],
            max_depth=xgb_config['max_depth'],
            learning_rate=xgb_config['learning_rate'],
            subsample=xgb_config['subsample'],
            colsample_bytree=xgb_config['colsample_bytree'],
            objective=xgb_config['objective'],
            num_class=xgb_config['num_class'],
            random_state=xgb_config['random_state'],
            eval_metric='mlogloss'
        )
        
        model.fit(X_train, y_train)
        return model
    
    def _train_random_forest(self, X_train: pd.DataFrame, y_train: pd.Series):
        """Train Random Forest model"""
        rf_config = self.model_config['random_forest']
        
        model = RandomForestClassifier(
            n_estimators=rf_config['n_estimators'],
            max_depth=rf_config['max_depth'],
            min_samples_split=rf_config['min_samples_split'],
            min_samples_leaf=rf_config['min_samples_leaf'],
            random_state=rf_config['random_state'],
            n_jobs=-1
        )
        
        model.fit(X_train, y_train)
        return model
    
    def _evaluate_model(self, X_test: pd.DataFrame, y_test: pd.Series) -> Dict[str, Any]:
        """Evaluate model performance"""
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)
        
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'f1_score': f1_score(y_test, y_pred, average='weighted'),
            'classification_report': classification_report(y_test, y_pred),
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist()
        }
        
        # ROC AUC for multiclass
        try:
            metrics['roc_auc'] = roc_auc_score(
                y_test, y_pred_proba, 
                multi_class='ovr', 
                average='weighted'
            )
        except:
            metrics['roc_auc'] = None
        
        return metrics
    
    def predict(self, X: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, pd.DataFrame]:
        """
        Make predictions on new data
        
        Args:
            X: Feature matrix
            
        Returns:
            predictions: Priority level predictions (0-3)
            probabilities: Prediction probabilities
            detailed_results: DataFrame with detailed results
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Predict
        predictions = self.model.predict(X)
        probabilities = self.model.predict_proba(X)
        
        # Create detailed results
        priority_labels = {0: 'STABLE', 1: 'MODERATE', 2: 'URGENT', 3: 'CRITICAL'}
        
        results_df = pd.DataFrame({
            'predicted_priority_numeric': predictions,
            'predicted_priority': [priority_labels[p] for p in predictions],
            'confidence_score': probabilities.max(axis=1),
            'prob_stable': probabilities[:, 0],
            'prob_moderate': probabilities[:, 1],
            'prob_urgent': probabilities[:, 2],
            'prob_critical': probabilities[:, 3]
        })
        
        return predictions, probabilities, results_df
    
    def _get_feature_importance(self, feature_names: List[str]) -> pd.DataFrame:
        """Get feature importance scores"""
        if hasattr(self.model, 'feature_importances_'):
            importances = self.model.feature_importances_
        else:
            return pd.DataFrame()
        
        importance_df = pd.DataFrame({
            'feature': feature_names,
            'importance': importances
        }).sort_values('importance', ascending=False)
        
        return importance_df
    
    def get_top_contributing_factors(
        self, 
        X: pd.DataFrame, 
        patient_idx: int
    ) -> Dict[str, float]:
        """
        Get top contributing factors for a specific patient
        
        Args:
            X: Feature matrix
            patient_idx: Index of patient to analyze
            
        Returns:
            Dictionary of top contributing features and their values
        """
        if self.feature_importance is None:
            return {}
        
        # Get patient features
        patient_features = X.iloc[patient_idx]
        
        # Combine with feature importance
        contributions = {}
        for idx, row in self.feature_importance.head(5).iterrows():
            feature_name = row['feature']
            feature_value = patient_features[feature_name]
            importance = row['importance']
            
            # Contribution = feature_value * importance
            contributions[feature_name] = {
                'value': float(feature_value),
                'importance': float(importance),
                'contribution': float(feature_value * importance)
            }
        
        return contributions
    
    def save_model(self, save_path: str = "models/prioritization_model.pkl"):
        """Save trained model to disk"""
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        model_data = {
            'model': self.model,
            'feature_importance': self.feature_importance,
            'training_metrics': self.training_metrics,
            'config': self.model_config
        }
        
        joblib.dump(model_data, save_path)
        logger.info(f"Model saved to {save_path}")
    
    def load_model(self, load_path: str = "models/prioritization_model.pkl"):
        """Load trained model from disk"""
        model_data = joblib.load(load_path)
        
        self.model = model_data['model']
        self.feature_importance = model_data['feature_importance']
        self.training_metrics = model_data['training_metrics']
        
        logger.info(f"Model loaded from {load_path}")
    
    def cross_validate(self, X: pd.DataFrame, y: pd.Series, cv: int = 5) -> Dict[str, Any]:
        """
        Perform cross-validation
        
        Args:
            X: Feature matrix
            y: Target variable
            cv: Number of folds
            
        Returns:
            Cross-validation scores
        """
        logger.info(f"Performing {cv}-fold cross-validation...")
        
        scores = cross_val_score(
            self.model, X, y, 
            cv=cv, 
            scoring='accuracy',
            n_jobs=-1
        )
        
        cv_results = {
            'mean_accuracy': scores.mean(),
            'std_accuracy': scores.std(),
            'fold_scores': scores.tolist()
        }
        
        logger.info(f"CV Accuracy: {cv_results['mean_accuracy']:.3f} (+/- {cv_results['std_accuracy']:.3f})")
        return cv_results
