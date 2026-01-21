"""model_training.py

Full model training pipeline: feature engineering, training, hyperparameter tuning, evaluation.
Run with: python3 model_training.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV, cross_val_score
from sklearn.metrics import (
    classification_report, confusion_matrix, accuracy_score,
    precision_score, recall_score, f1_score, roc_auc_score, roc_curve
)
from sklearn.feature_extraction.text import TfidfVectorizer
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

from src.utils import load_processed, save_processed


def engineer_features(df: pd.DataFrame) -> tuple:
    """
    Feature engineering:
    1. Text features (TF-IDF from description)
    2. Keyword extraction
    3. Numerical normalization
    4. Categorical encoding
    5. Temporal features
    """
    print("Encoding categorical features...")
    
    df = df.copy()
    
    # 1. CVSS-related features
    cvss_col = next((c for c in df.columns if 'cvss_score' in c.lower()), None)
    if cvss_col:
        df['cvss_score'] = pd.to_numeric(df[cvss_col], errors='coerce').fillna(5.0)
        df['cvss_normalized'] = df['cvss_score'] / 10.0  # Normalize to 0-1
    else:
        df['cvss_score'] = 5.0
        df['cvss_normalized'] = 0.5
    
    # 2. EPSS features
    if 'epss_score' in df.columns:
        df['epss_score'] = pd.to_numeric(df['epss_score'], errors='coerce').fillna(0.5)
    else:
        df['epss_score'] = 0.5
    
    # 3. Interaction feature
    df['cvss_x_epss'] = df['cvss_score'] / 10.0 * df['epss_score']
    
    # 4. CISA KEV flag
    if 'is_cisa_kev' not in df.columns:
        df['is_cisa_kev'] = 0
    
    # 5. Encode attack vector
    if 'attack_vector' in df.columns:
        av_map = {'NETWORK': 3, 'ADJACENT': 2, 'LOCAL': 1, 'PHYSICAL': 0}
        df['attack_vector_enc'] = df['attack_vector'].map(av_map).fillna(1)
    else:
        df['attack_vector_enc'] = 1
    
    # 6. Encode attack complexity
    if 'attack_complexity' in df.columns:
        ac_map = {'HIGH': 0, 'LOW': 1}
        df['attack_complexity_enc'] = df['attack_complexity'].map(ac_map).fillna(0.5)
    else:
        df['attack_complexity_enc'] = 0.5
    
    # 7. Encode privilege required
    if 'privilege_required' in df.columns:
        pr_map = {'NONE': 2, 'LOW': 1, 'HIGH': 0}
        df['privilege_required_enc'] = df['privilege_required'].map(pr_map).fillna(1)
    else:
        df['privilege_required_enc'] = 1
    
    # 8. Text features - description length
    if 'description' in df.columns:
        df['desc_length'] = df['description'].astype(str).apply(len)
        df['desc_word_count'] = df['description'].astype(str).apply(lambda x: len(x.split()))
    else:
        df['desc_length'] = 0
        df['desc_word_count'] = 0
    
    # 9. Temporal feature - days since publication
    if 'published_date' in df.columns:
        df['published_date'] = pd.to_datetime(df['published_date'], errors='coerce')
        today = pd.Timestamp.now()
        df['days_since_publication'] = (today - df['published_date']).dt.days.fillna(0)
    else:
        df['days_since_publication'] = 0
    
    return df


def create_feature_matrix(train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame):
    """Create feature matrices for training."""
    
    print("Creating feature matrices...")
    
    # Engineer features on all sets
    train_eng = engineer_features(train_df)
    val_eng = engineer_features(val_df)
    test_eng = engineer_features(test_df)
    
    # Select features (exclude CVE ID, description, dates, and original columns)
    feature_cols = [
        'cvss_score', 'cvss_normalized', 'epss_score', 'cvss_x_epss',
        'is_cisa_kev', 'attack_vector_enc', 'attack_complexity_enc',
        'privilege_required_enc', 'desc_length', 'desc_word_count',
        'days_since_publication'
    ]
    
    # Filter to columns that exist
    feature_cols = [c for c in feature_cols if c in train_eng.columns]
    
    X_train = train_eng[feature_cols].fillna(0).astype(float)
    X_val = val_eng[feature_cols].fillna(0).astype(float)
    X_test = test_eng[feature_cols].fillna(0).astype(float)
    
    # Create target from CVSS score
    y_train = pd.cut(train_eng['cvss_score'], bins=[0, 4, 7, 9, 10],
                      labels=[0, 1, 2, 3], include_lowest=True)
    y_val = pd.cut(val_eng['cvss_score'], bins=[0, 4, 7, 9, 10],
                    labels=[0, 1, 2, 3], include_lowest=True)
    y_test = pd.cut(test_eng['cvss_score'], bins=[0, 4, 7, 9, 10],
                     labels=[0, 1, 2, 3], include_lowest=True)
    
    # Convert to int
    y_train = y_train.astype(int)
    y_val = y_val.astype(int)
    y_test = y_test.astype(int)
    
    print(f"Features: {feature_cols}")
    print(f"X_train shape: {X_train.shape}, y_train shape: {y_train.shape}")
    print(f"X_val shape: {X_val.shape}, y_val shape: {y_val.shape}")
    print(f"X_test shape: {X_test.shape}, y_test shape: {y_test.shape}")
    
    return X_train, y_train, X_val, y_val, X_test, y_test, train_eng, val_eng, test_eng


def train_and_evaluate_model(X_train, y_train, X_val, y_val, X_test, y_test):
    """Train Random Forest with hyperparameter tuning."""
    
    print("\n" + "="*60)
    print("TRAINING RANDOM FOREST MODEL")
    print("="*60)
    
    # Cross-validation on training set
    print("\nStep 1: Cross-validation on training set...")
    rf_base = RandomForestClassifier(n_estimators=100, max_depth=15, 
                                     class_weight='balanced', random_state=42)
    cv_scores = cross_val_score(rf_base, X_train, y_train, cv=5, scoring='f1_macro')
    print(f"5-Fold CV F1-Macro scores: {cv_scores}")
    print(f"Mean: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
    
    # Hyperparameter tuning
    print("\nStep 2: Hyperparameter tuning with GridSearchCV...")
    param_grid = {
        'n_estimators': [100, 200],
        'max_depth': [10, 15, 20],
        'min_samples_split': [2, 5],
    }
    
    gs = GridSearchCV(
        RandomForestClassifier(class_weight='balanced', random_state=42),
        param_grid,
        cv=5,
        scoring='f1_macro',
        n_jobs=-1
    )
    gs.fit(X_train, y_train)
    
    print(f"Best parameters: {gs.best_params_}")
    print(f"Best CV F1-Macro: {gs.best_score_:.4f}")
    
    best_model = gs.best_estimator_
    
    # Evaluate on validation set
    print("\nStep 3: Validation set evaluation...")
    y_val_pred = best_model.predict(X_val)
    val_acc = accuracy_score(y_val, y_val_pred)
    val_f1 = f1_score(y_val, y_val_pred, average='macro')
    print(f"Validation Accuracy: {val_acc:.4f}")
    print(f"Validation F1-Macro: {val_f1:.4f}")
    
    # Evaluate on test set
    print("\nStep 4: Test set evaluation...")
    y_test_pred = best_model.predict(X_test)
    test_acc = accuracy_score(y_test, y_test_pred)
    test_f1 = f1_score(y_test, y_test_pred, average='macro')
    test_prec = precision_score(y_test, y_test_pred, average='macro', zero_division=0)
    test_rec = recall_score(y_test, y_test_pred, average='macro', zero_division=0)
    
    print(f"Test Accuracy: {test_acc:.4f}")
    print(f"Test Precision-Macro: {test_prec:.4f}")
    print(f"Test Recall-Macro: {test_rec:.4f}")
    print(f"Test F1-Macro: {test_f1:.4f}")
    
    # Classification report
    print("\nDetailed Classification Report:")
    print(classification_report(y_test, y_test_pred, 
                               target_names=['Low', 'Medium', 'High', 'Critical']))
    
    # Confusion matrix
    cm = confusion_matrix(y_test, y_test_pred)
    print("\nConfusion Matrix:")
    print(cm)
    
    # Feature importance
    print("\nTop 10 Feature Importances:")
    feature_importance = pd.DataFrame({
        'feature': X_train.columns,
        'importance': best_model.feature_importances_
    }).sort_values('importance', ascending=False)
    print(feature_importance.head(10))
    
    return best_model, {
        'cv_scores': cv_scores,
        'val_acc': val_acc,
        'val_f1': val_f1,
        'test_acc': test_acc,
        'test_prec': test_prec,
        'test_rec': test_rec,
        'test_f1': test_f1,
        'confusion_matrix': cm,
        'feature_importance': feature_importance,
        'y_test': y_test,
        'y_test_pred': y_test_pred
    }


def save_model_and_results(model, results, feature_cols):
    """Save trained model and results."""
    
    print("\n" + "="*60)
    print("SAVING MODEL AND RESULTS")
    print("="*60)
    
    os.makedirs('models', exist_ok=True)
    
    # Save model
    model_path = 'models/rf_model.pkl'
    joblib.dump(model, model_path)
    print(f"✓ Model saved to {model_path}")
    
    # Save feature columns for later use
    joblib.dump(feature_cols, 'models/feature_columns.pkl')
    print(f"✓ Feature columns saved")
    
    # Save results
    results_path = 'models/training_results.txt'
    with open(results_path, 'w') as f:
        f.write("VULNERABILITY RISK SCORING MODEL - TRAINING RESULTS\n")
        f.write("="*60 + "\n")
        f.write(f"Date: {datetime.now()}\n\n")
        f.write(f"Cross-validation F1-Macro: {results['cv_scores'].mean():.4f} (+/- {results['cv_scores'].std():.4f})\n")
        f.write(f"Validation Accuracy: {results['val_acc']:.4f}\n")
        f.write(f"Validation F1-Macro: {results['val_f1']:.4f}\n\n")
        f.write(f"Test Accuracy: {results['test_acc']:.4f}\n")
        f.write(f"Test Precision: {results['test_prec']:.4f}\n")
        f.write(f"Test Recall: {results['test_rec']:.4f}\n")
        f.write(f"Test F1-Macro: {results['test_f1']:.4f}\n\n")
        f.write("FEATURE IMPORTANCE:\n")
        f.write(results['feature_importance'].to_string())
    print(f"✓ Results saved to {results_path}")


def main():
    print("\n" + "="*60)
    print("VULNERABILITY RISK SCORING - MODEL TRAINING PIPELINE")
    print("="*60)
    
    # Load preprocessed data
    print("\nLoading preprocessed datasets...")
    try:
        train_df = load_processed('train.csv')
        val_df = load_processed('val.csv')
        test_df = load_processed('test.csv')
        print(f"✓ Loaded train ({len(train_df)}), val ({len(val_df)}), test ({len(test_df)})")
    except Exception as e:
        print(f"✗ Error loading data: {e}")
        print("Please run data preprocessing first:")
        print("  python3 -c \"import sys; sys.path.insert(0, '.'); from src.data_preprocessing import preprocess_vulnerability_data; preprocess_vulnerability_data('data/raw/cve.csv', 'data/raw/epss.csv', 'data/raw/kev.csv')\"")
        sys.exit(1)
    
    # Feature engineering
    X_train, y_train, X_val, y_val, X_test, y_test, train_eng, val_eng, test_eng = create_feature_matrix(train_df, val_df, test_df)
    
    # Train model
    best_model, results = train_and_evaluate_model(X_train, y_train, X_val, y_val, X_test, y_test)
    
    # Save
    save_model_and_results(best_model, results, X_train.columns.tolist())
    
    print("\n✓ TRAINING COMPLETE!")


if __name__ == "__main__":
    main()
