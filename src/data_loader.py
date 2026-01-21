"""data_loader.py

Functions to load CVE, EPSS, and CISA KEV CSV files into pandas DataFrames.
"""
from typing import List, Dict, Tuple
import pandas as pd
import os


def load_csv(filepath: str, encoding: str = "utf-8") -> pd.DataFrame:
    """Load a CSV into a DataFrame with safe defaults.

    Args:
        filepath: absolute or relative path to CSV file.
        encoding: file encoding (default utf-8).

    Returns:
        Cleaned pandas DataFrame.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    try:
        df = pd.read_csv(filepath, encoding=encoding, low_memory=False)
    except UnicodeDecodeError:
        df = pd.read_csv(filepath, encoding="latin-1", low_memory=False)
    return df


def load_multiple(files: List[str]) -> Dict[str, pd.DataFrame]:
    """Load multiple CSV files and return dict mapping filename->DataFrame."""
    result = {}
    for f in files:
        result[os.path.basename(f)] = load_csv(f)
    return result


def merge_vulnerability_datasets(cve_path: str, epss_path: str, kev_path: str) -> Tuple[pd.DataFrame, Dict]:
    """Load and merge CVE, EPSS, and CISA KEV datasets on CVE ID.
    
    Args:
        cve_path: path to cve.csv
        epss_path: path to epss.csv
        kev_path: path to kev.csv
    
    Returns:
        Tuple of (merged_dataframe, metadata_dict)
    """
    # Load datasets
    cve_df = load_csv(cve_path)
    epss_df = load_csv(epss_path)
    kev_df = load_csv(kev_path)
    
    # Normalize column names for CVE ID
    cve_id_col = 'cve_id' if 'cve_id' in cve_df.columns else 'CVE'
    epss_id_col = 'cve_id' if 'cve_id' in epss_df.columns else 'CVE'
    kev_id_col = 'cve_id' if 'cve_id' in kev_df.columns else 'CVE'
    
    # Rename to standard 'cve_id'
    cve_df = cve_df.rename(columns={cve_id_col: 'cve_id'})
    epss_df = epss_df.rename(columns={epss_id_col: 'cve_id'})
    kev_df = kev_df.rename(columns={kev_id_col: 'cve_id'})
    
    # Add CISA KEV indicator
    kev_df['is_cisa_kev'] = 1
    kev_simplified = kev_df[['cve_id', 'is_cisa_kev']]
    
    # Merge CVE + EPSS on cve_id (left join to keep all CVEs)
    merged = cve_df.merge(epss_df, on='cve_id', how='left')
    
    # Merge with KEV indicator
    merged = merged.merge(kev_simplified, on='cve_id', how='left')
    merged['is_cisa_kev'] = merged['is_cisa_kev'].fillna(0).astype(int)
    
    # Metadata
    metadata = {
        'total_cves': len(merged),
        'cves_with_epss': merged['epss_score'].notna().sum() if 'epss_score' in merged.columns else 0,
        'cves_in_kev': merged['is_cisa_kev'].sum(),
    }
    
    return merged, metadata
