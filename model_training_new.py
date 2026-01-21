"""
Yeni dataset ile model eğitimi - model_training_new.py
"""
import pandas as pd
import numpy as np
import sys
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, f1_score
import joblib
import warnings

warnings.filterwarnings('ignore')

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

print("=" * 60)
print("🔄 MODEL TRAINING WITH NEW DATASET")
print("=" * 60)

# --- STEP 1: LOAD AND CLEAN DATA ---
print("\n📥 Step 1: Loading new dataset...")
try:
    df = pd.read_csv('sample_vulnerabilities.csv')
    print(f"✅ Loaded {len(df)} records from sample_vulnerabilities.csv")
except Exception as e:
    print(f"❌ Error loading data: {e}")
    sys.exit(1)

# Display data info
print(f"\nDataset Info:")
print(f"  Shape: {df.shape}")
print(f"  Columns: {list(df.columns)}")
print(f"\nFirst few rows:")
print(df.head())

# --- STEP 2: DATA PREPROCESSING ---
print("\n🔧 Step 2: Data preprocessing...")

# Select relevant columns based on both datasets
cols_to_use = []
if 'cvss_score' in df.columns or 'base_score' in df.columns:
    cols_to_use.append('cvss_score' if 'cvss_score' in df.columns else 'base_score')
if 'epss_score' in df.columns or 'exploitability_score' in df.columns:
    cols_to_use.append('epss_score' if 'epss_score' in df.columns else 'exploitability_score')

print(f"Using columns: {cols_to_use}")

# Standardize column names
if 'base_score' in df.columns and 'cvss_score' not in df.columns:
    df.rename(columns={'base_score': 'cvss_score'}, inplace=True)
if 'exploitability_score' in df.columns and 'epss_score' not in df.columns:
    df.rename(columns={'exploitability_score': 'epss_score'}, inplace=True)

# Create target variable: Risk Level based on CVSS Score
# Low: 0-3.9, Medium: 4.0-6.9, High: 7.0-8.9, Critical: 9.0-10.0
def assign_risk_level(cvss):
    if cvss >= 9.0:
        return 3  # Critical
    elif cvss >= 7.0:
        return 2  # High
    elif cvss >= 4.0:
        return 1  # Medium
    else:
        return 0  # Low

df['target'] = df['cvss_score'].apply(assign_risk_level)

print(f"Risk distribution:")
print(df['target'].value_counts().sort_index())
print(f"  - Low (0): {(df['target'] == 0).sum()} ({(df['target'] == 0).sum() / len(df) * 100:.1f}%)")
print(f"  - Medium (1): {(df['target'] == 1).sum()} ({(df['target'] == 1).sum() / len(df) * 100:.1f}%)")
print(f"  - High (2): {(df['target'] == 2).sum()} ({(df['target'] == 2).sum() / len(df) * 100:.1f}%)")
print(f"  - Critical (3): {(df['target'] == 3).sum()} ({(df['target'] == 3).sum() / len(df) * 100:.1f}%)")

# --- STEP 3: FEATURE ENGINEERING ---
print("\n⚙️ Step 3: Feature engineering...")

# Create feature columns
features = []

# Core numeric features
if 'cvss_score' in df.columns:
    df['cvss_normalized'] = df['cvss_score'] / 10.0
    features.extend(['cvss_score', 'cvss_normalized'])

if 'epss_score' in df.columns:
    df['epss_score'] = pd.to_numeric(df['epss_score'], errors='coerce').fillna(0)
    features.append('epss_score')

# Interaction features
if 'cvss_score' in df.columns and 'epss_score' in df.columns:
    df['cvss_x_epss'] = (df['cvss_score'] / 10.0) * df['epss_score']
    features.append('cvss_x_epss')

# Categorical features - encode if present
if 'attack_vector' in df.columns or 'attack_vector' in df.columns:
    av_col = 'attack_vector' if 'attack_vector' in df.columns else None
    if av_col:
        av_map = {'NETWORK': 3, 'ADJACENT': 2, 'LOCAL': 1, 'PHYSICAL': 0, 'ADJACENT_NETWORK': 2}
        df['attack_vector_enc'] = df[av_col].fillna('NETWORK').map(av_map).fillna(1)
        features.append('attack_vector_enc')

if 'attack_complexity' in df.columns or 'attack_complexity' in df.columns:
    ac_col = 'attack_complexity' if 'attack_complexity' in df.columns else None
    if ac_col:
        ac_map = {'LOW': 1, 'HIGH': 0}
        df['attack_complexity_enc'] = df[ac_col].fillna('LOW').map(ac_map).fillna(0)
        features.append('attack_complexity_enc')

if 'privilege_required' in df.columns or 'privileges_required' in df.columns:
    pr_col = 'privilege_required' if 'privilege_required' in df.columns else 'privileges_required'
    if pr_col in df.columns:
        pr_map = {'NONE': 2, 'LOW': 1, 'HIGH': 0}
        df['privilege_required_enc'] = df[pr_col].fillna('NONE').map(pr_map).fillna(1)
        features.append('privilege_required_enc')

# CISA KEV indicator
if 'is_cisa_kev' in df.columns or 'cisa_kev' in df.columns:
    kev_col = 'is_cisa_kev' if 'is_cisa_kev' in df.columns else 'cisa_kev'
    if kev_col in df.columns:
        df['is_cisa_kev'] = df[kev_col].astype(str).apply(lambda x: 1 if x.lower() in ['yes', 'true', '1'] else 0)
        features.append('is_cisa_kev')

# Description features
if 'description' in df.columns:
    df['desc_length'] = df['description'].fillna('').str.len()
    df['desc_word_count'] = df['description'].fillna('').str.split().str.len()
    features.extend(['desc_length', 'desc_word_count'])

# Days since publication (default to 30)
df['days_since_publication'] = 30
features.append('days_since_publication')

print(f"✅ Created {len(features)} features:")
print(f"   {features}")

# --- STEP 4: DATA SPLITTING ---
print("\n📊 Step 4: Splitting data...")

X = df[features].fillna(0)
y = df['target']

X_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)
X_val, X_test, y_val, y_test = train_test_split(X_temp, y_temp, test_size=0.5, random_state=42, stratify=y_temp)

print(f"✅ Train set: {len(X_train)} samples ({len(X_train) / len(X) * 100:.1f}%)")
print(f"✅ Val set: {len(X_val)} samples ({len(X_val) / len(X) * 100:.1f}%)")
print(f"✅ Test set: {len(X_test)} samples ({len(X_test) / len(X) * 100:.1f}%)")

# Save data splits
X_train.to_csv('data/processed/train.csv', index=False)
X_val.to_csv('data/processed/val.csv', index=False)
X_test.to_csv('data/processed/test.csv', index=False)
y_train.to_csv('data/processed/train_labels.csv', index=False)
y_val.to_csv('data/processed/val_labels.csv', index=False)
y_test.to_csv('data/processed/test_labels.csv', index=False)
print(f"✅ Data splits saved to data/processed/")

# --- STEP 5: MODEL TRAINING WITH HYPERPARAMETER TUNING ---
print("\n🤖 Step 5: Training Random Forest with GridSearchCV...")

param_grid = {
    'n_estimators': [100, 200],
    'max_depth': [10, 15, 20],
    'min_samples_split': [2, 5],
    'min_samples_leaf': [1, 2],
    'max_features': ['sqrt', 'log2']
}

rf = RandomForestClassifier(random_state=42, n_jobs=-1)
grid_search = GridSearchCV(rf, param_grid, cv=5, scoring='f1_macro', n_jobs=-1, verbose=1)

print("Fitting model with GridSearchCV (this may take a moment)...")
grid_search.fit(X_train, y_train)

best_model = grid_search.best_estimator_
print(f"\n✅ Best parameters: {grid_search.best_params_}")
print(f"✅ Best CV F1-Score: {grid_search.best_score_:.4f}")

# --- STEP 6: EVALUATION ---
print("\n📈 Step 6: Model evaluation...")

# Training accuracy
y_train_pred = best_model.predict(X_train)
train_acc = accuracy_score(y_train, y_train_pred)
train_f1 = f1_score(y_train, y_train_pred, average='macro')
print(f"\nTrain Set:")
print(f"  Accuracy: {train_acc:.4f}")
print(f"  F1-Score (macro): {train_f1:.4f}")

# Validation accuracy
y_val_pred = best_model.predict(X_val)
val_acc = accuracy_score(y_val, y_val_pred)
val_f1 = f1_score(y_val, y_val_pred, average='macro')
print(f"\nValidation Set:")
print(f"  Accuracy: {val_acc:.4f}")
print(f"  F1-Score (macro): {val_f1:.4f}")

# Test accuracy
y_test_pred = best_model.predict(X_test)
test_acc = accuracy_score(y_test, y_test_pred)
test_f1 = f1_score(y_test, y_test_pred, average='macro')
print(f"\nTest Set:")
print(f"  Accuracy: {test_acc:.4f}")
print(f"  F1-Score (macro): {test_f1:.4f}")

print(f"\n📋 Detailed Classification Report (Test Set):")
print(classification_report(y_test, y_test_pred, target_names=['Low', 'Medium', 'High', 'Critical']))

print(f"\n🔲 Confusion Matrix (Test Set):")
cm = confusion_matrix(y_test, y_test_pred)
print(cm)

# --- STEP 7: SAVE MODEL ---
print("\n💾 Step 7: Saving model...")

joblib.dump(best_model, 'models/rf_model.pkl')
joblib.dump(features, 'models/feature_columns.pkl')

print(f"✅ Model saved to models/rf_model.pkl")
print(f"✅ Features saved to models/feature_columns.pkl")

# Save results summary
results_text = f"""
MODEL TRAINING RESULTS
======================
Date: {pd.Timestamp.now()}

Dataset: sample_vulnerabilities.csv ({len(df)} records)

Features Used: {len(features)}
  {features}

Model: Random Forest Classifier
Best Parameters: {grid_search.best_params_}

Performance Metrics:
  Train Accuracy: {train_acc:.4f}
  Train F1-Score: {train_f1:.4f}
  
  Validation Accuracy: {val_acc:.4f}
  Validation F1-Score: {val_f1:.4f}
  
  Test Accuracy: {test_acc:.4f}
  Test F1-Score: {test_f1:.4f}

Confusion Matrix (Test Set):
{cm}

Classification Report (Test Set):
{classification_report(y_test, y_test_pred, target_names=['Low', 'Medium', 'High', 'Critical'])}
"""

with open('models/training_results.txt', 'w') as f:
    f.write(results_text)

print(f"✅ Results saved to models/training_results.txt")

print("\n" + "=" * 60)
print("✨ MODEL TRAINING COMPLETED SUCCESSFULLY!")
print("=" * 60)
