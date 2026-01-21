"""
Create sample vulnerability datasets for testing pipeline.
Mimics the Kaggle vulnerability-management-datasets structure.
"""
import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

def create_sample_data():
    """Generate sample CVE, EPSS, and CISA KEV datasets."""
    
    os.makedirs('data/raw', exist_ok=True)
    
    # Generate CVE IDs
    np.random.seed(42)
    n = 500
    cve_ids = [f"CVE-{2020 + i//100}-{1000 + i}" for i in range(n)]
    
    # 1. CVE Dataset
    cve_data = {
        'cve_id': cve_ids,
        'published_date': [datetime(2020, 1, 1) + timedelta(days=int(np.random.exponential(100))) for _ in range(n)],
        'description': [
            f"Sample vulnerability {i}: potential buffer overflow in component {np.random.choice(['web', 'kernel', 'driver', 'library'])}"
            for i in range(n)
        ],
        'cvss_score': np.random.uniform(0, 10, n),
        'attack_vector': np.random.choice(['NETWORK', 'ADJACENT', 'LOCAL', 'PHYSICAL'], n),
        'attack_complexity': np.random.choice(['LOW', 'HIGH'], n),
        'privilege_required': np.random.choice(['NONE', 'LOW', 'HIGH'], n),
        'user_interaction': np.random.choice(['NONE', 'REQUIRED'], n),
    }
    cve_df = pd.DataFrame(cve_data)
    cve_df.to_csv('data/raw/cve.csv', index=False)
    print(f"✓ Created cve.csv ({len(cve_df)} rows)")
    
    # 2. EPSS Dataset (Exploit Prediction Scoring System)
    epss_data = {
        'cve_id': cve_ids,
        'epss_score': np.random.uniform(0, 1, n),
        'percentile': np.random.uniform(0, 100, n),
    }
    epss_df = pd.DataFrame(epss_data)
    epss_df.to_csv('data/raw/epss.csv', index=False)
    print(f"✓ Created epss.csv ({len(epss_df)} rows)")
    
    # 3. CISA KEV (Known Exploited Vulnerabilities)
    kev_data = {
        'cve_id': np.random.choice(cve_ids, int(n * 0.2), replace=False),  # 20% of CVEs
        'date_added': [datetime(2020, 1, 1) + timedelta(days=int(np.random.exponential(200))) for _ in range(int(n * 0.2))],
        'due_date': [datetime(2020, 1, 1) + timedelta(days=int(np.random.exponential(300))) for _ in range(int(n * 0.2))],
    }
    kev_df = pd.DataFrame(kev_data)
    kev_df.to_csv('data/raw/kev.csv', index=False)
    print(f"✓ Created kev.csv ({len(kev_df)} rows)")
    
    return cve_df, epss_df, kev_df


if __name__ == "__main__":
    create_sample_data()
