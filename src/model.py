"""model.py

Train and evaluate RandomForestClassifier for vulnerability risk.
Integrated with CVE Blockchain for immutable prediction audit trail.
"""
from typing import Dict, Any, Optional, Tuple
import joblib
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV, cross_val_score
from sklearn.metrics import classification_report
import logging

# Blockchain integration
try:
    from src.blockchain import CVEBlockchain
    BLOCKCHAIN_AVAILABLE = True
except ImportError:
    BLOCKCHAIN_AVAILABLE = False
    print("⚠️  Blockchain module not available. Audit trail will be disabled.")

logger = logging.getLogger(__name__)

# Global blockchain instance
blockchain: Optional[CVEBlockchain] = None

def initialize_blockchain():
    """Initialize global blockchain instance"""
    global blockchain
    if BLOCKCHAIN_AVAILABLE and blockchain is None:
        blockchain = CVEBlockchain()
        logger.info("✅ Blockchain initialized for audit trail")
    return blockchain


DEFAULT_PARAMS = {
    'n_estimators': 200,
    'max_depth': 15,
    'class_weight': 'balanced',
    'random_state': 42
}


def build_model(params: Dict[str, Any] = None) -> RandomForestClassifier:
    params = params or DEFAULT_PARAMS
    model = RandomForestClassifier(**params)
    return model


def train_model(X, y, params: Dict[str, Any] = None):
    model = build_model(params)
    # simple cross-val
    scores = cross_val_score(model, X, y, cv=5, scoring='f1_macro')
    model.fit(X, y)
    return model, scores


def grid_search(X, y, param_grid: Dict[str, list], cv: int = 5):
    rf = RandomForestClassifier(class_weight='balanced', random_state=42)
    gs = GridSearchCV(rf, param_grid, cv=cv, n_jobs=-1, scoring='f1_macro')
    gs.fit(X, y)
    return gs


def save_model(model, path: str):
    joblib.dump(model, path)


def load_model(path: str):
    return joblib.load(path)


def record_prediction_to_blockchain(
    cve_id: str,
    cvss_score: float,
    epss_score: float,
    exploitability_score: float,
    priority_level: str,
    prediction_confidence: float,
    risk_assessment: str
) -> bool:
    """
    Record CVE prediction to blockchain for immutable audit trail
    
    Args:
        cve_id: CVE identifier
        cvss_score: CVSS score (0-10)
        epss_score: EPSS score (0-1)
        exploitability_score: Our model's exploitability score (0-100)
        priority_level: Risk level (LOW/MEDIUM/HIGH/CRITICAL)
        prediction_confidence: Model confidence (0-1)
        risk_assessment: Text assessment of risk
    
    Returns:
        bool: True if recorded, False if blockchain unavailable
    """
    if blockchain is None:
        initialize_blockchain()
    
    if blockchain is None:
        logger.warning(f"Blockchain unavailable, skipping audit for {cve_id}")
        return False
    
    try:
        blockchain.add_cve_record(
            cve_id=cve_id,
            cvss_score=cvss_score,
            epss_score=epss_score,
            exploitability_score=exploitability_score,
            priority_level=priority_level,
            prediction_confidence=prediction_confidence,
            risk_assessment=risk_assessment,
            metadata={'model_version': '1.0', 'recorded_at': pd.Timestamp.now().isoformat()}
        )
        
        # Periodically finalize blocks
        if blockchain.pending_records and len(blockchain.pending_records) >= 10:
            blockchain.finalize()
        
        return True
    except Exception as e:
        logger.error(f"Failed to record prediction to blockchain: {e}")
        return False

