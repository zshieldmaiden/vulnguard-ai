"""features.py

Feature engineering utilities: text TF-IDF, keyword extraction, interaction features.
"""
from typing import Tuple, List
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
import re


KEYWORDS = [
    'buffer overflow', 'sql injection', 'remote code execution', 'cross-site scripting',
    'privilege escalation', 'dos', 'denial of service', 'heap overflow'
]


def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ''
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def tfidf_transform(docs: List[str], max_features: int = 500) -> Tuple[TfidfVectorizer, np.ndarray]:
    vect = TfidfVectorizer(max_features=max_features, stop_words='english')
    X = vect.fit_transform([clean_text(d) for d in docs])
    return vect, X.toarray()


def extract_keywords(text: str) -> dict:
    text = clean_text(text)
    out = {}
    for k in KEYWORDS:
        out[f'kw_{k.replace(" ","_")}'] = int(k in text)
    return out


def create_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # description length
    df['desc_len'] = df.get('description', '').astype(str).apply(lambda x: len(x))
    df['desc_word_count'] = df.get('description', '').astype(str).apply(lambda x: len(x.split()))
    # keyword flags
    for idx, row in df.iterrows():
        kws = extract_keywords(row.get('description', ''))
        for k, v in kws.items():
            df.at[idx, k] = v
    # interaction feature placeholder
    if 'cvss' in df.columns and 'epss' in df.columns:
        df['cvss_x_epss'] = pd.to_numeric(df['cvss'], errors='coerce').fillna(0) * pd.to_numeric(df['epss'], errors='coerce').fillna(0)
    return df
