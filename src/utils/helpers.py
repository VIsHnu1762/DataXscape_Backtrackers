"""Utility functions for MEDTRIAGE AI system"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List
import json
from pathlib import Path
from datetime import datetime


def load_config(config_path: str = "config/config.yaml") -> Dict[str, Any]:
    """Load YAML configuration file"""
    import yaml
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def save_json(data: Dict[str, Any], filepath: str):
    """Save dictionary to JSON file"""
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


def load_json(filepath: str) -> Dict[str, Any]:
    """Load JSON file"""
    with open(filepath, 'r') as f:
        return json.load(f)


def format_timestamp(dt: datetime = None) -> str:
    """Format datetime for filenames"""
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%Y%m%d_%H%M%S")


def calculate_percentile_rank(series: pd.Series, value: float) -> float:
    """Calculate percentile rank of a value in a series"""
    return (series < value).sum() / len(series) * 100


def normalize_score(value: float, min_val: float = 0, max_val: float = 1) -> float:
    """Normalize score to 0-1 range"""
    return np.clip((value - min_val) / (max_val - min_val), 0, 1)


def create_age_groups(age: float) -> str:
    """Categorize age into groups"""
    if pd.isnull(age):
        return 'Unknown'
    elif age < 18:
        return 'Child'
    elif age < 35:
        return 'Young Adult'
    elif age < 50:
        return 'Adult'
    elif age < 65:
        return 'Senior'
    else:
        return 'Elderly'


def format_risk_score(score: float) -> str:
    """Format risk score as percentage with color coding"""
    if score >= 0.75:
        return f"🔴 {score*100:.1f}% (CRITICAL)"
    elif score >= 0.50:
        return f"🟠 {score*100:.1f}% (URGENT)"
    elif score >= 0.25:
        return f"🟡 {score*100:.1f}% (MODERATE)"
    else:
        return f"🟢 {score*100:.1f}% (STABLE)"


def get_priority_color(priority: str) -> str:
    """Get hex color code for priority level"""
    colors = {
        'CRITICAL': '#DC3545',
        'URGENT': '#FD7E14',
        'MODERATE': '#FFC107',
        'STABLE': '#28A745'
    }
    return colors.get(priority, '#6C757D')


def validate_data_quality(df: pd.DataFrame) -> Dict[str, Any]:
    """Generate data quality report"""
    report = {
        'total_rows': len(df),
        'total_columns': len(df.columns),
        'missing_values': df.isnull().sum().to_dict(),
        'duplicate_rows': df.duplicated().sum(),
        'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024 / 1024
    }
    return report


def export_to_excel(
    dataframes: Dict[str, pd.DataFrame],
    filepath: str,
    sheet_names: List[str] = None
):
    """Export multiple dataframes to Excel with separate sheets"""
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    
    with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
        for i, (name, df) in enumerate(dataframes.items()):
            sheet_name = sheet_names[i] if sheet_names else name
            df.to_excel(writer, sheet_name=sheet_name, index=False)


def create_summary_table(df: pd.DataFrame, group_by: str, metric: str) -> pd.DataFrame:
    """Create summary table grouped by a column"""
    summary = df.groupby(group_by).agg({
        metric: ['count', 'mean', 'min', 'max', 'std']
    }).round(3)
    return summary


def batch_process(
    items: List[Any],
    process_func: callable,
    batch_size: int = 100
) -> List[Any]:
    """Process items in batches"""
    results = []
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        batch_results = [process_func(item) for item in batch]
        results.extend(batch_results)
    return results


def merge_datasets_safe(
    left: pd.DataFrame,
    right: pd.DataFrame,
    on: str,
    how: str = 'left'
) -> pd.DataFrame:
    """Safely merge two datasets with validation"""
    # Check for key existence
    assert on in left.columns, f"Key '{on}' not found in left dataset"
    assert on in right.columns, f"Key '{on}' not found in right dataset"
    
    # Perform merge
    merged = left.merge(right, on=on, how=how, suffixes=('', '_right'))
    
    # Check for unexpected duplicates
    if len(merged) > len(left):
        print(f"⚠️ Warning: Merge created {len(merged) - len(left)} additional rows")
    
    return merged
