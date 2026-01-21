"""preprocessing.py

Data cleaning and preprocessing utilities.
"""
from typing import Tuple
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler, LabelEncoder


def basic_clean(df: pd.DataFrame) -> pd.DataFrame:
    """Basic cleaning: drop duplicates, strip text columns, parse dates if present."""
    df = df.copy()
    df = df.drop_duplicates()
    for col in df.select_dtypes(include=[object]).columns:
        # convert to string, strip whitespace
        df[col] = df[col].astype(str).str.strip()
        # normalize literal 'None' and 'nan' strings back to actual NaN
        df[col] = df[col].replace({'None': pd.NA, 'nan': pd.NA, 'NaN': pd.NA})
    # try parse date columns
    for col in df.columns:
        if 'date' in col.lower() or 'published' in col.lower():
            try:
                df[col] = pd.to_datetime(df[col], errors='coerce')
            except Exception:
                pass
    # drop rows with any missing values to keep downstream processing simple
    df = df.dropna(how='any').reset_index(drop=True)
    return df


def split_train_val_test(df: pd.DataFrame, target_col: str, random_state: int = 42):
    """Split DataFrame into train/val/test 70/15/15 stratified if possible."""
    from sklearn.model_selection import train_test_split
    if target_col in df.columns:
        stratify = df[target_col]
    else:
        stratify = None
    train, temp = train_test_split(df, test_size=0.3, random_state=random_state, stratify=stratify)
    val, test = train_test_split(temp, test_size=0.5, random_state=random_state, stratify=(temp[target_col] if target_col in temp.columns else None))
    return train.reset_index(drop=True), val.reset_index(drop=True), test.reset_index(drop=True)


def normalize_columns(df: pd.DataFrame, cols: list):
    scaler = MinMaxScaler()
    df = df.copy()
    df[cols] = scaler.fit_transform(df[cols])
    return df, scaler


def encode_categorical(df: pd.DataFrame, cols: list):
    df = df.copy()
    encoders = {}
    for c in cols:
        le = LabelEncoder()
        df[c] = df[c].fillna('missing')
        df[c] = le.fit_transform(df[c].astype(str))
        encoders[c] = le
    return df, encoders
