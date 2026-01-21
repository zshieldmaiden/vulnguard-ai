"""
Advanced Risk Scoring Model
Random Forest modelini exploitability ve social intelligence ile eğit
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import joblib
from datetime import datetime, timedelta
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AdvancedRiskScoringModel:
    """
    CVSS ve Exploitability birleştiren Random Forest modeli
    Saldırganların hangi açıkları gerçekten kullanacağını tahmin eder
    """
    
    def __init__(self, model_path: str = "models/advanced_risk_model.pkl"):
        self.model_path = Path(model_path)
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.rf_priority = None  # Priority tahmini modeli
        self.rf_risk = None      # Risk skoru modeli
        self.scaler = StandardScaler()
        self.feature_names = []
        self.is_trained = False
    
    def _generate_training_data(self, n_samples: int = 5000) -> pd.DataFrame:
        """
        Eğitim verisi oluştur
        Real-world CVE behavior simulate edilir
        """
        
        np.random.seed(42)
        data = {
            # CVSS Features
            'cvss_score': np.random.uniform(0, 10, n_samples),
            'cvss_av': np.random.choice([2, 3, 4, 5], n_samples),  # Local, Adjacent, Network, Physical
            'cvss_au': np.random.choice([0, 1, 2], n_samples),     # None, Required, Multiple
            'cvss_c': np.random.choice([1, 3, 4], n_samples),      # Unchanged, Changed, Complete
            
            # Exploit Availability Features
            'poc_count': np.random.exponential(2, n_samples),  # Exponential distribution - çok az PoC, bazısı çok
            'exploit_type_score': np.random.uniform(0, 5, n_samples),
            'has_metasploit': np.random.choice([0, 1], n_samples, p=[0.85, 0.15]),
            'github_poc_count': np.random.exponential(5, n_samples),
            
            # Social Intelligence Features
            'social_mentions_7d': np.random.exponential(50, n_samples),
            'social_mentions_30d': np.random.exponential(150, n_samples),
            'threat_actor_sentiment': np.random.uniform(0, 1, n_samples),
            'defender_sentiment': np.random.uniform(0, 1, n_samples),
            
            # Threat Context
            'is_cisa_kev': np.random.choice([0, 1], n_samples, p=[0.98, 0.02]),
            'days_since_disclosure': np.random.exponential(100, n_samples),
            'affected_product_popularity': np.random.uniform(0, 1, n_samples),
            'patch_available': np.random.choice([0, 1], n_samples, p=[0.4, 0.6]),
        }
        
        df = pd.DataFrame(data)
        
        # Target: Exploitation Likelihood
        # Gerçek dünyadaki davranışa dayanır
        df['exploitation_likelihood'] = (
            (df['cvss_score'] * 0.25) +
            (df['poc_count'] * 2) +  # PoC sayısı çok önemli
            (df['has_metasploit'] * 15) +  # Metasploit var ise saldırganlar kullanır
            (df['is_cisa_kev'] * 20) +  # KEV listesindeyse kesinlikle kullanılıyor
            (df['social_mentions_7d'] * 0.05) +
            (df['threat_actor_sentiment'] * 10) +
            (df['affected_product_popularity'] * 5)
        )
        
        # 0-100 arasına normalize et
        df['exploitation_likelihood'] = np.clip(
            (df['exploitation_likelihood'] / df['exploitation_likelihood'].max()) * 100,
            0, 100
        )
        
        # Priority sınıflandırması (0: Low, 1: Medium, 2: High, 3: Critical)
        df['priority_class'] = pd.cut(
            df['exploitation_likelihood'],
            bins=[0, 25, 50, 75, 100],
            labels=[0, 1, 2, 3]
        ).astype(int)
        
        return df
    
    def train(self, n_samples: int = 5000):
        """Modeli eğit"""
        logger.info("Generating training data...")
        df = self._generate_training_data(n_samples)
        
        # Features ve target
        feature_cols = [col for col in df.columns if col not in ['exploitation_likelihood', 'priority_class']]
        self.feature_names = feature_cols
        
        X = df[feature_cols]
        y_regression = df['exploitation_likelihood']
        y_classification = df['priority_class']
        
        # Train-test split
        X_train, X_test, y_reg_train, y_reg_test, y_cls_train, y_cls_test = train_test_split(
            X, y_regression, y_classification, test_size=0.2, random_state=42
        )
        
        # Scaling
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Regression Model (Risk Skoru)
        logger.info("Training Risk Scoring Regressor...")
        self.rf_risk = RandomForestRegressor(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        self.rf_risk.fit(X_train_scaled, y_reg_train)
        
        # Risk skoru metrikleri
        risk_score_r2 = self.rf_risk.score(X_test_scaled, y_reg_test)
        logger.info(f"Risk Score R² Score: {risk_score_r2:.4f}")
        
        # Classification Model (Priority)
        logger.info("Training Priority Classification Model...")
        self.rf_priority = RandomForestClassifier(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        self.rf_priority.fit(X_train_scaled, y_cls_train)
        
        # Priority metrikleri
        priority_score = self.rf_priority.score(X_test_scaled, y_cls_test)
        logger.info(f"Priority Classification Accuracy: {priority_score:.4f}")
        
        # ROC-AUC (one-vs-rest for multiclass)
        y_pred_proba = self.rf_priority.predict_proba(X_test_scaled)
        # Binary conversion for AUC
        from sklearn.preprocessing import label_binarize
        y_cls_test_bin = label_binarize(y_cls_test, classes=[0, 1, 2, 3])
        
        try:
            roc_auc = roc_auc_score(y_cls_test_bin, y_pred_proba, multi_class='ovr', average='weighted')
            logger.info(f"ROC-AUC Score: {roc_auc:.4f}")
        except:
            logger.warning("ROC-AUC calculation skipped")
        
        # Feature importance
        self._print_feature_importance()
        
        self.is_trained = True
        logger.info("✅ Model training completed successfully!")
        
        return {
            'risk_r2': risk_score_r2,
            'priority_accuracy': priority_score,
            'feature_names': self.feature_names
        }
    
    def predict_exploitation_likelihood(self, features: dict) -> dict:
        """
        Bir CVE'nin exploitation olma ihtimalini tahmin et
        
        Args:
            features: {
                'cvss_score': 7.5,
                'poc_count': 3,
                'has_metasploit': 1,
                'is_cisa_kev': 1,
                ...
            }
        
        Returns:
            {
                'exploitation_likelihood': 85.5,
                'priority_class': 3,  # Critical
                'priority_label': 'CRITICAL',
                'confidence': 0.92
            }
        """
        
        if not self.is_trained:
            raise RuntimeError("Model must be trained first!")
        
        # Feature vektörünü hazırla
        feature_vector = np.array([features.get(name, 0) for name in self.feature_names]).reshape(1, -1)
        feature_vector_scaled = self.scaler.transform(feature_vector)
        
        # Tahmin yap
        exploitation_score = self.rf_risk.predict(feature_vector_scaled)[0]
        priority_class = self.rf_priority.predict(feature_vector_scaled)[0]
        priority_proba = self.rf_priority.predict_proba(feature_vector_scaled)[0]
        confidence = float(priority_proba[priority_class])
        
        # Priority label
        priority_labels = {0: 'LOW', 1: 'MEDIUM', 2: 'HIGH', 3: 'CRITICAL'}
        priority_label = priority_labels[priority_class]
        
        return {
            'exploitation_likelihood': float(np.clip(exploitation_score, 0, 100)),
            'priority_class': int(priority_class),
            'priority_label': priority_label,
            'confidence': float(confidence),
            'probability_distribution': {
                'low': float(priority_proba[0]),
                'medium': float(priority_proba[1]),
                'high': float(priority_proba[2]),
                'critical': float(priority_proba[3]),
            }
        }
    
    def predict_batch(self, vulnerabilities: list) -> list:
        """Toplu tahmin"""
        results = []
        for vuln in vulnerabilities:
            result = self.predict_exploitation_likelihood(vuln)
            result['cve_id'] = vuln.get('cve_id', 'UNKNOWN')
            results.append(result)
        return results
    
    def _print_feature_importance(self):
        """Feature importance göster"""
        
        if self.rf_risk is None or self.rf_priority is None:
            return
        
        logger.info("\n" + "="*70)
        logger.info("🎯 FEATURE IMPORTANCE ANALYSIS")
        logger.info("="*70)
        
        # Risk scoring features
        risk_importance = sorted(
            zip(self.feature_names, self.rf_risk.feature_importances_),
            key=lambda x: x[1],
            reverse=True
        )
        
        logger.info("\n📊 Risk Scoring Model - Top Features:")
        logger.info("-" * 50)
        for i, (feature, importance) in enumerate(risk_importance[:10], 1):
            bar = "█" * int(importance * 100)
            logger.info(f"{i:2d}. {feature:<30s} {importance:6.3f} {bar}")
        
        # Priority classification features
        priority_importance = sorted(
            zip(self.feature_names, self.rf_priority.feature_importances_),
            key=lambda x: x[1],
            reverse=True
        )
        
        logger.info("\n🎯 Priority Classification Model - Top Features:")
        logger.info("-" * 50)
        for i, (feature, importance) in enumerate(priority_importance[:10], 1):
            bar = "█" * int(importance * 100)
            logger.info(f"{i:2d}. {feature:<30s} {importance:6.3f} {bar}")
    
    def save(self):
        """Model'i kaydet"""
        try:
            joblib.dump(self.rf_risk, self.model_path.with_stem('risk_model'))
            joblib.dump(self.rf_priority, self.model_path.with_stem('priority_model'))
            joblib.dump(self.scaler, self.model_path.with_stem('scaler'))
            joblib.dump(self.feature_names, self.model_path.with_stem('features'))
            logger.info(f"✅ Models saved to {self.model_path.parent}")
            return True
        except Exception as e:
            logger.error(f"Model save failed: {e}")
            return False
    
    def load(self) -> bool:
        """Model'i yükle"""
        try:
            self.rf_risk = joblib.load(self.model_path.with_stem('risk_model'))
            self.rf_priority = joblib.load(self.model_path.with_stem('priority_model'))
            self.scaler = joblib.load(self.model_path.with_stem('scaler'))
            self.feature_names = joblib.load(self.model_path.with_stem('features'))
            self.is_trained = True
            logger.info("✅ Models loaded successfully")
            return True
        except Exception as e:
            logger.error(f"Model load failed: {e}")
            return False


def demo_model():
    """Model demo - eğit ve test et"""
    
    print("\n" + "="*70)
    print("🚀 ADVANCED RISK SCORING MODEL TRAINING")
    print("="*70)
    
    model = AdvancedRiskScoringModel()
    
    # Eğit
    metrics = model.train(n_samples=5000)
    
    # Model'i kaydet
    model.save()
    
    # Test tahminleri
    print("\n" + "="*70)
    print("📋 TEST PREDICTIONS")
    print("="*70)
    
    test_cases = [
        {
            'cve_id': 'CVE-2021-44228',
            'cvss_score': 10.0,
            'poc_count': 50,
            'has_metasploit': 1,
            'is_cisa_kev': 1,
            'social_mentions_7d': 500,
            'threat_actor_sentiment': 0.9,
            'affected_product_popularity': 0.95,
            'patch_available': 0,
            'cvss_av': 4,
            'cvss_au': 0,
            'cvss_c': 4,
            'exploit_type_score': 5,
            'github_poc_count': 150,
            'social_mentions_30d': 2000,
            'defender_sentiment': 0.3,
            'days_since_disclosure': 30,
        },
        {
            'cve_id': 'CVE-2019-1234',
            'cvss_score': 5.2,
            'poc_count': 0,
            'has_metasploit': 0,
            'is_cisa_kev': 0,
            'social_mentions_7d': 2,
            'threat_actor_sentiment': 0.1,
            'affected_product_popularity': 0.1,
            'patch_available': 1,
            'cvss_av': 2,
            'cvss_au': 1,
            'cvss_c': 1,
            'exploit_type_score': 0,
            'github_poc_count': 0,
            'social_mentions_30d': 5,
            'defender_sentiment': 0.8,
            'days_since_disclosure': 1000,
        },
    ]
    
    print(f"\n{'CVE ID':<18} {'CVSS':<6} {'Likelihood':<12} {'Priority':<10} {'Confidence':<12}")
    print("-" * 70)
    
    for test in test_cases:
        result = model.predict_exploitation_likelihood(test)
        print(
            f"{test['cve_id']:<18} {test['cvss_score']:<6.1f} "
            f"{result['exploitation_likelihood']:<12.1f}% "
            f"{result['priority_label']:<10} {result['confidence']:<12.2%}"
        )


if __name__ == "__main__":
    demo_model()
