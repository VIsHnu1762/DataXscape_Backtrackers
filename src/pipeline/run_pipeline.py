"""
End-to-End Pipeline Orchestrator
Coordinates all components: data → features → model → reasoning → output
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional
import yaml
import json
from datetime import datetime
from loguru import logger
import sys

# Import project modules
from src.data_processing import MedicalDataCleaner, FeatureEngineer
from src.models import PrioritizationModel
from src.reasoning import MedicalReasoner
from src.database import (
    get_db_manager, 
    Patient, Location, EnvironmentalFactor, MedicalResource,
    PrioritizationDecision, DecisionExplanation, DataQualityLog
)


class MedTriagePipeline:
    """Main orchestration pipeline for MEDTRIAGE AI"""
    
    def __init__(self, config_path: str = None):
        """Initialize pipeline"""
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"
        
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        # Initialize components
        self.cleaner = MedicalDataCleaner()
        self.feature_engineer = FeatureEngineer()
        self.ml_model = PrioritizationModel(config_path)
        self.reasoner = MedicalReasoner(config_path)
        self.db_manager = get_db_manager(config_path)
        
        # Storage for results
        self.medical_df = None
        self.environmental_df = None
        self.features_df = None
        self.results_df = None
    
    def run(
        self, 
        medical_data_path: str,
        environmental_data_path: str,
        output_dir: str = None
    ) -> Dict[str, Any]:
        """
        Run complete pipeline
        
        Args:
            medical_data_path: Path to medical CSV
            environmental_data_path: Path to environmental CSV
            output_dir: Directory for outputs
            
        Returns:
            Pipeline results summary
        """
        logger.info("=" * 60)
        logger.info("MEDTRIAGE AI - EMERGENCY PRIORITIZATION SYSTEM")
        logger.info("=" * 60)
        
        start_time = datetime.now()
        
        # 1. Load Data
        logger.info("\n[STEP 1/7] Loading data...")
        self.medical_df = pd.read_csv(medical_data_path)
        self.environmental_df = pd.read_csv(environmental_data_path)
        logger.success(f"Loaded {len(self.medical_df)} patients, {len(self.environmental_df)} locations")
        
        # 2. Clean Data
        logger.info("\n[STEP 2/7] Cleaning data...")
        self.medical_df = self.cleaner.clean_medical_data(self.medical_df)
        self.environmental_df = self.cleaner.clean_environmental_data(self.environmental_df)
        quality_report = self.cleaner.get_quality_report()
        logger.success(f"Data cleaned. {len(quality_report)} quality issues resolved")
        
        # 3. Engineer Features
        logger.info("\n[STEP 3/7] Engineering features...")
        self.features_df = self.feature_engineer.engineer_features(
            self.medical_df, 
            self.environmental_df
        )
        logger.success(f"Created {len(self.features_df.columns)} features")
        
        # 4. Train/Load Model
        logger.info("\n[STEP 4/7] Training ML model...")
        X, y, feature_names = self.ml_model.prepare_training_data(self.features_df)
        metrics = self.ml_model.train(X, y)
        logger.success(f"Model trained. Accuracy: {metrics['accuracy']:.3f}")
        
        # 5. Generate Predictions
        logger.info("\n[STEP 5/7] Generating predictions...")
        predictions, probabilities, pred_df = self.ml_model.predict(X)
        self.results_df = pd.concat([self.features_df, pred_df], axis=1)
        logger.success(f"Generated predictions for {len(self.results_df)} patients")
        
        # 6. Generate Explanations
        logger.info("\n[STEP 6/7] Generating AI explanations...")
        self.results_df = self._add_explanations(X, feature_names)
        logger.success("Explanations generated")
        
        # 7. Export Results
        logger.info("\n[STEP 7/7] Exporting results...")
        if output_dir is None:
            output_dir = self.config['data']['output']
        
        export_paths = self._export_results(output_dir)
        logger.success(f"Results exported to {output_dir}")
        
        # Summary
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        summary = self._generate_summary(metrics, duration, export_paths)
        self._print_summary(summary)
        
        return summary
    
    def _add_explanations(self, X: pd.DataFrame, feature_names: list) -> pd.DataFrame:
        """Add LLM-generated explanations to results"""
        
        explanations = []
        primary_reasons = []
        recommended_actions = []
        
        for idx in range(len(self.results_df)):
            # Get patient data
            patient_row = self.results_df.iloc[idx]
            
            patient_data = {
                'injury_severity': patient_row.get('injury_severity', 'Unknown'),
                'consciousness_level': patient_row.get('consciousness_level', 'Unknown'),
                'mobility': patient_row.get('mobility', 'Unknown'),
                'bleeding_severity': patient_row.get('bleeding_severity', 'None'),
                'age': patient_row.get('age', 'Unknown'),
                'infection_risk': patient_row.get('infection_risk', 'Low')
            }
            
            environmental_data = {
                'terrain_accessibility': patient_row.get('terrain_accessibility', 'Unknown'),
                'evacuation_time_minutes': patient_row.get('evacuation_time_minutes', 0),
                'supply_stress_ratio': patient_row.get('supply_stress_ratio', 0.5),
                'staff_availability_ratio': patient_row.get('staff_availability_ratio', 0.5)
            }
            
            priority = patient_row['predicted_priority']
            urgency = patient_row['total_risk_score']
            
            # Generate reasoning
            try:
                reasoning = self.reasoner.generate_medical_reasoning(
                    patient_data,
                    priority,
                    urgency,
                    environmental_data
                )
                
                # Get top factors
                contributions = self.ml_model.get_top_contributing_factors(X, idx)
                factor_explanation = self.reasoner.explain_contributing_factors(contributions)
                
                # Get actions
                actions = self.reasoner.recommend_actions(patient_data, priority)
                
                explanations.append(reasoning)
                primary_reasons.append(factor_explanation)
                recommended_actions.append(" | ".join(actions))
                
            except Exception as e:
                logger.warning(f"Failed to generate explanation for patient {idx}: {e}")
                explanations.append("Standard medical triage applied")
                primary_reasons.append("Multiple factors assessed")
                recommended_actions.append("Follow standard protocols")
        
        self.results_df['medical_reasoning'] = explanations
        self.results_df['primary_risk_factors'] = primary_reasons
        self.results_df['recommended_actions'] = recommended_actions
        
        return self.results_df
    
    def _export_results(self, output_dir: str) -> Dict[str, str]:
        """Export results in multiple formats"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        export_paths = {}
        
        # 1. Full results CSV
        csv_path = output_path / f"prioritization_results_{timestamp}.csv"
        self.results_df.to_csv(csv_path, index=False)
        export_paths['full_csv'] = str(csv_path)
        
        # 2. Critical patients only
        critical_df = self.results_df[
            self.results_df['predicted_priority'].isin(['CRITICAL', 'URGENT'])
        ].sort_values('total_risk_score', ascending=False)
        
        critical_path = output_path / f"critical_patients_{timestamp}.csv"
        critical_df.to_csv(critical_path, index=False)
        export_paths['critical_csv'] = str(critical_path)
        
        # 3. Summary statistics JSON
        summary_stats = self._calculate_summary_statistics()
        json_path = output_path / f"summary_statistics_{timestamp}.json"
        with open(json_path, 'w') as f:
            json.dump(summary_stats, f, indent=2)
        export_paths['summary_json'] = str(json_path)
        
        # 4. Power BI dataset
        powerbi_df = self._prepare_powerbi_dataset()
        powerbi_path = output_path / f"powerbi_dataset_{timestamp}.csv"
        powerbi_df.to_csv(powerbi_path, index=False)
        export_paths['powerbi_csv'] = str(powerbi_path)
        
        # 5. Detailed explanations
        explanations_df = self.results_df[[
            'patient_id', 'predicted_priority', 'total_risk_score',
            'medical_reasoning', 'primary_risk_factors', 'recommended_actions'
        ]].copy()
        
        explanations_path = output_path / f"explanations_{timestamp}.csv"
        explanations_df.to_csv(explanations_path, index=False)
        export_paths['explanations_csv'] = str(explanations_path)
        
        return export_paths
    
    def _calculate_summary_statistics(self) -> Dict[str, Any]:
        """Calculate summary statistics for reporting"""
        
        stats = {
            'total_patients': len(self.results_df),
            'priority_distribution': self.results_df['predicted_priority'].value_counts().to_dict(),
            'critical_count': len(self.results_df[self.results_df['predicted_priority'] == 'CRITICAL']),
            'urgent_count': len(self.results_df[self.results_df['predicted_priority'] == 'URGENT']),
            'average_urgency_score': float(self.results_df['total_risk_score'].mean()),
            'locations_analyzed': self.results_df['location_id'].nunique(),
            'average_supply_stress': float(self.results_df['supply_stress_ratio'].mean()),
            'average_terrain_difficulty': float(self.results_df['terrain_accessibility_score'].mean()),
            'timestamp': datetime.now().isoformat()
        }
        
        return stats
    
    def _prepare_powerbi_dataset(self) -> pd.DataFrame:
        """Prepare optimized dataset for Power BI"""
        
        powerbi_columns = [
            'patient_id', 'location_id', 'age', 'gender',
            'injury_severity', 'consciousness_level', 'mobility',
            'predicted_priority', 'total_risk_score', 'confidence_score',
            'urgency_score', 'response_capability_index', 'resource_stress_index',
            'terrain_accessibility', 'evacuation_time_minutes',
            'medical_supply_units', 'total_medical_staff',
            'primary_risk_factors', 'recommended_actions'
        ]
        
        # Filter to available columns
        available = [col for col in powerbi_columns if col in self.results_df.columns]
        
        powerbi_df = self.results_df[available].copy()
        
        # Add categorical bins for visualizations
        powerbi_df['age_group'] = pd.cut(
            powerbi_df['age'],
            bins=[0, 18, 35, 50, 65, 120],
            labels=['Child', 'Young Adult', 'Adult', 'Senior', 'Elderly']
        )
        
        powerbi_df['risk_category'] = pd.cut(
            powerbi_df['total_risk_score'],
            bins=[0, 0.25, 0.5, 0.75, 1.0],
            labels=['Low', 'Medium', 'High', 'Critical']
        )
        
        return powerbi_df
    
    def _generate_summary(
        self, 
        metrics: Dict[str, Any],
        duration: float,
        export_paths: Dict[str, str]
    ) -> Dict[str, Any]:
        """Generate pipeline execution summary"""
        
        return {
            'execution': {
                'duration_seconds': duration,
                'timestamp': datetime.now().isoformat(),
                'status': 'SUCCESS'
            },
            'data': {
                'patients_processed': len(self.results_df),
                'locations': self.results_df['location_id'].nunique(),
                'features_created': len(self.features_df.columns)
            },
            'model': {
                'accuracy': metrics['accuracy'],
                'f1_score': metrics['f1_score'],
                'model_type': self.ml_model.model_config['primary_model']
            },
            'results': {
                'critical_patients': len(self.results_df[self.results_df['predicted_priority'] == 'CRITICAL']),
                'urgent_patients': len(self.results_df[self.results_df['predicted_priority'] == 'URGENT']),
                'moderate_patients': len(self.results_df[self.results_df['predicted_priority'] == 'MODERATE']),
                'stable_patients': len(self.results_df[self.results_df['predicted_priority'] == 'STABLE'])
            },
            'exports': export_paths
        }
    
    def _print_summary(self, summary: Dict[str, Any]):
        """Print formatted summary to console"""
        
        logger.info("\n" + "=" * 60)
        logger.info("PIPELINE EXECUTION SUMMARY")
        logger.info("=" * 60)
        
        logger.info(f"\n⏱️  Duration: {summary['execution']['duration_seconds']:.2f} seconds")
        logger.info(f"📊 Patients Processed: {summary['data']['patients_processed']}")
        logger.info(f"📍 Locations Analyzed: {summary['data']['locations']}")
        logger.info(f"🎯 Model Accuracy: {summary['model']['accuracy']:.3f}")
        
        logger.info("\n🚨 PRIORITIZATION RESULTS:")
        logger.info(f"   CRITICAL: {summary['results']['critical_patients']} patients")
        logger.info(f"   URGENT:   {summary['results']['urgent_patients']} patients")
        logger.info(f"   MODERATE: {summary['results']['moderate_patients']} patients")
        logger.info(f"   STABLE:   {summary['results']['stable_patients']} patients")
        
        logger.info("\n📁 EXPORTED FILES:")
        for file_type, path in summary['exports'].items():
            logger.info(f"   {file_type}: {path}")
        
        logger.info("\n" + "=" * 60)
        logger.success("✅ PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("=" * 60 + "\n")


def main():
    """CLI entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="MEDTRIAGE AI - Emergency Prioritization System")
    parser.add_argument('--medical', required=True, help='Path to medical dataset CSV')
    parser.add_argument('--environmental', required=True, help='Path to environmental dataset CSV')
    parser.add_argument('--output', default='data/output', help='Output directory')
    parser.add_argument('--config', default=None, help='Path to config.yaml')
    
    args = parser.parse_args()
    
    # Setup logging
    logger.remove()
    logger.add(sys.stderr, level="INFO")
    logger.add("logs/pipeline.log", rotation="10 MB", level="DEBUG")
    
    # Run pipeline
    pipeline = MedTriagePipeline(args.config)
    summary = pipeline.run(
        args.medical,
        args.environmental,
        args.output
    )
    
    return summary


if __name__ == "__main__":
    main()
