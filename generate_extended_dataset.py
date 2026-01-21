import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Seed for reproducibility
np.random.seed(42)

# Base CVE samples
base_cves = [
    {"cve_id": "CVE-2024-1001", "cvss_score": 9.8, "epss_score": 0.97, "attack_vector": "NETWORK", 
     "attack_complexity": "LOW", "privilege_required": "NONE", "is_cisa_kev": "yes", 
     "description": "Critical remote code execution in core service"},
    {"cve_id": "CVE-2024-1002", "cvss_score": 7.5, "epss_score": 0.45, "attack_vector": "NETWORK", 
     "attack_complexity": "LOW", "privilege_required": "LOW", "is_cisa_kev": "no", 
     "description": "SQL injection vulnerability in authentication module"},
    {"cve_id": "CVE-2024-1003", "cvss_score": 5.3, "epss_score": 0.12, "attack_vector": "LOCAL", 
     "attack_complexity": "HIGH", "privilege_required": "HIGH", "is_cisa_kev": "no", 
     "description": "Privilege escalation via local file manipulation"},
    {"cve_id": "CVE-2024-1004", "cvss_score": 8.9, "epss_score": 0.78, "attack_vector": "NETWORK", 
     "attack_complexity": "LOW", "privilege_required": "LOW", "is_cisa_kev": "yes", 
     "description": "Denial of service vulnerability in HTTP parser"},
    {"cve_id": "CVE-2024-1005", "cvss_score": 3.2, "epss_score": 0.02, "attack_vector": "LOCAL", 
     "attack_complexity": "HIGH", "privilege_required": "HIGH", "is_cisa_kev": "no", 
     "description": "Information disclosure in log files"},
    {"cve_id": "CVE-2024-1006", "cvss_score": 6.7, "epss_score": 0.34, "attack_vector": "ADJACENT", 
     "attack_complexity": "HIGH", "privilege_required": "LOW", "is_cisa_kev": "no", 
     "description": "Man-in-the-middle vulnerability in wireless protocol"},
    {"cve_id": "CVE-2024-1007", "cvss_score": 9.1, "epss_score": 0.85, "attack_vector": "NETWORK", 
     "attack_complexity": "LOW", "privilege_required": "NONE", "is_cisa_kev": "yes", 
     "description": "Buffer overflow in network daemon"},
    {"cve_id": "CVE-2024-1008", "cvss_score": 4.5, "epss_score": 0.08, "attack_vector": "LOCAL", 
     "attack_complexity": "LOW", "privilege_required": "HIGH", "is_cisa_kev": "no", 
     "description": "Resource exhaustion through crafted input"},
    {"cve_id": "CVE-2024-1009", "cvss_score": 7.2, "epss_score": 0.52, "attack_vector": "NETWORK", 
     "attack_complexity": "LOW", "privilege_required": "LOW", "is_cisa_kev": "no", 
     "description": "Authentication bypass in API endpoint"},
    {"cve_id": "CVE-2024-1010", "cvss_score": 2.1, "epss_score": 0.01, "attack_vector": "LOCAL", 
     "attack_complexity": "HIGH", "privilege_required": "HIGH", "is_cisa_kev": "no", 
     "description": "Minor memory leak in background process"},
]

# Generate extended dataset by variations
variations = []
for i in range(250):  # 250 variations per base CVE = 2500 records
    for base in base_cves:
        new_cve = base.copy()
        year = 2023 + np.random.randint(0, 2)
        month = np.random.randint(1, 13)
        day = np.random.randint(1, 29)
        
        # Add variation ID
        new_cve["cve_id"] = f"CVE-{year}-{1001 + i*10 + base_cves.index(base)}"
        
        # Add small noise to scores
        new_cve["cvss_score"] = max(0, min(10, base["cvss_score"] + np.random.normal(0, 0.5)))
        new_cve["epss_score"] = max(0, min(1, base["epss_score"] + np.random.normal(0, 0.1)))
        
        # Random variations in attributes (some correlation preserved)
        if np.random.random() > 0.7:
            attacks = ["NETWORK", "ADJACENT", "LOCAL"]
            new_cve["attack_vector"] = np.random.choice(attacks)
        
        if np.random.random() > 0.8:
            new_cve["attack_complexity"] = np.random.choice(["LOW", "HIGH"])
        
        if np.random.random() > 0.8:
            new_cve["privilege_required"] = np.random.choice(["NONE", "LOW", "HIGH"])
        
        if np.random.random() > 0.85:
            new_cve["is_cisa_kev"] = "yes" if new_cve["cvss_score"] > 7 or new_cve["epss_score"] > 0.6 else "no"
        
        variations.append(new_cve)

df = pd.DataFrame(variations)

# Shuffle
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# Save
df.to_csv("sample_vulnerabilities.csv", index=False)
print(f"✅ Extended dataset created: {len(df)} records")
print(f"Shape: {df.shape}")
print(f"\nSample rows:\n{df.head()}")
print(f"\nData distribution by CVSS score:")
print(df['cvss_score'].describe())
