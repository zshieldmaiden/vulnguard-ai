"""predict.py

Functions to load model and predict on new data.
"""
import pandas as pd
import numpy as np
from typing import Tuple
from .model import load_model


RISK_BINS = {
    'Critical': (9.0, 10.0),
    'High': (7.0, 9.0),
    'Medium': (4.0, 7.0),
    'Low': (0.0, 4.0)
}


def score_to_category(score: float) -> str:
    if score >= 9.0:
        return 'Critical'
    if score >= 7.0:
        return 'High'
    if score >= 4.0:
        return 'Medium'
    return 'Low'


def predict_df(df: pd.DataFrame, model_path: str):
    model = load_model(model_path)
    X = df.values
    probs = model.predict_proba(X)
    scores = probs.dot(np.arange(probs.shape[1]))  # crude
    categories = [score_to_category(s) for s in scores]
    out = df.copy()
    out['ai_score'] = scores
    out['ai_category'] = categories
    return out
