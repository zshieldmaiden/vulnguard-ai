"""data_preprocessing.py

Full data preprocessing pipeline: load, merge, clean CVE/EPSS/KEV datasets.
Run with: python3 src/data_preprocessing.py
"""
import pandas as pd
import numpy as np
from src.data_loader import load_csv, merge_vulnerability_datasets
from src.preprocessing import basic_clean, split_train_val_test, normalize_columns
from src.utils import save_processed
import sys
import os


def create_data_quality_report(df: pd.DataFrame, name: str = "merged") -> dict:
    """Generate data quality report showing missing values and distributions."""
    report = {
        'dataset_name': name,
        'total_rows': len(df),
        'total_columns': len(df.columns),
        'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024**2,
        'missing_values': df.isnull().sum().to_dict(),
        'missing_percent': (df.isnull().sum() / len(df) * 100).to_dict(),
        'duplicates': df.duplicated().sum(),
        'dtypes': df.dtypes.to_dict(),
    }
    return report


def print_quality_report(report: dict):
    """Pretty print data quality report."""
    print(f"\n{'='*60}")
    print(f"DATA QUALITY REPORT: {report['dataset_name']}")
    print(f"{'='*60}")
    print(f"Total Rows: {report['total_rows']}")
    print(f"Total Columns: {report['total_columns']}")
    print(f"Memory Usage: {report['memory_usage_mb']:.2f} MB")
    print(f"Duplicates: {report['duplicates']}")
    print(f"\nMissing Values:")
    for col, count in report['missing_values'].items():
        pct = report['missing_percent'].get(col, 0)
        if count > 0:
            print(f"  {col}: {count} ({pct:.1f}%)")
    print(f"{'='*60}\n")


def preprocess_vulnerability_data(cve_path: str, epss_path: str, kev_path: str):
    """
    Full preprocessing pipeline:
    1. Load and merge datasets
    2. Clean data (duplicates, missing values, text)
    3. Create data quality report
    4. Split into train/val/test
    5. Save processed datasets
    """
    
    print("Step 1: Loading datasets...")
    try:
        merged, metadata = merge_vulnerability_datasets(cve_path, epss_path, kev_path)
        print(f"✓ Loaded: {metadata['total_cves']} CVEs, {metadata['cves_with_epss']} with EPSS, {metadata['cves_in_kev']} in CISA KEV")
    except Exception as e:
        print(f"✗ Error loading datasets: {e}")
        return None
    
    print("\nStep 2: Basic cleaning (duplicates, text, dates)...")
    merged = basic_clean(merged)
    print(f"✓ After cleaning: {len(merged)} rows")
    
    print("\nStep 3: Filling numerical missing values...")
    # Fill EPSS with median if missing
    if 'epss_score' in merged.columns:
        median_epss = merged['epss_score'].median()
        merged['epss_score'] = merged['epss_score'].fillna(median_epss)
    
    # Fill CVSS with median if missing
    cvss_col = next((c for c in merged.columns if 'cvss' in c.lower()), None)
    if cvss_col:
        median_cvss = merged[cvss_col].median()
        merged[cvss_col] = merged[cvss_col].fillna(median_cvss)
    
    print("✓ Filled numerical missing values")
    
    print("\nStep 4: Data quality report...")
    report = create_data_quality_report(merged, "vulnerability_merged")
    print_quality_report(report)
    
    print("\nStep 5: Train/Val/Test split (70/15/15)...")
    # Create target variable based on CVSS if available
    cvss_col = next((c for c in merged.columns if 'cvss' in c.lower()), None)
    if cvss_col:
        # Categorize CVSS into Low/Medium/High/Critical for stratification
        merged['cvss_category'] = pd.cut(merged[cvss_col], bins=[0, 4, 7, 9, 10], labels=['Low', 'Medium', 'High', 'Critical'])
        target_col = 'cvss_category'
    else:
        target_col = 'is_cisa_kev' if 'is_cisa_kev' in merged.columns else None
    
    train, val, test = split_train_val_test(merged, target_col, random_state=42)
    print(f"✓ Train: {len(train)} | Val: {len(val)} | Test: {len(test)}")
    
    print("\nStep 6: Saving processed datasets...")
    save_processed(train, 'train.csv')
    save_processed(val, 'val.csv')
    save_processed(test, 'test.csv')
    save_processed(merged, 'merged_full.csv')
    print("✓ Saved to data/processed/")
    
    return {
        'merged': merged,
        'train': train,
        'val': val,
        'test': test,
        'report': report,
        'metadata': metadata
    }


if __name__ == "__main__":
    # Check if data files exist in data/raw
    cve_path = 'data/raw/cve.csv'
    epss_path = 'data/raw/epss.csv'
    kev_path = 'data/raw/kev.csv'
    
    # If using Kaggle dataset, files might have different names
    # Check for variations
    import glob
    csv_files = glob.glob('data/raw/*.csv')
    
    if len(csv_files) == 0:
        print("No CSV files found in data/raw/")
        print("Please download the Kaggle dataset first:")
        print("  1. Follow instructions in KAGGLE_SETUP.md")
        print("  2. Or run: python3 download_data.py")
        sys.exit(1)
    
    print(f"Found CSV files: {csv_files}")
    
    # Try to find the right files
    cve_f = next((f for f in csv_files if 'cve' in f.lower()), None)
    epss_f = next((f for f in csv_files if 'epss' in f.lower()), None)
    kev_f = next((f for f in csv_files if 'kev' in f.lower()), None)
    
    if not cve_f or not epss_f or not kev_f:
        print("Could not find required files (cve, epss, kev)")
        print(f"Available files: {csv_files}")
        # For testing, use sample data
        print("\nUsing sample data from create_sample_data.py")
        cve_f, epss_f, kev_f = cve_path, epss_path, kev_path
    
    result = preprocess_vulnerability_data(cve_f, epss_f, kev_f)
    
    if result:
        print("\n✓ Preprocessing complete!")
        print(f"\nDatasets ready:")
        print(f"  - Train: {len(result['train'])} samples")
        print(f"  - Val: {len(result['val'])} samples")
        print(f"  - Test: {len(result['test'])} samples")
