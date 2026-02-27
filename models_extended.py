"""
Extended anomaly detection models for SBOM vulnerability detection.
Includes supervised classifiers and additional unsupervised methods.
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, AdaBoostClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.covariance import EllipticEnvelope
from sklearn.neighbors import LocalOutlierFactor
from sklearn.svm import OneClassSVM
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    average_precision_score, roc_auc_score, accuracy_score,
    precision_score, recall_score, f1_score, confusion_matrix
)
import time
import warnings
warnings.filterwarnings('ignore')

try:
    from tensorflow.keras.layers import Input, Dense
    from tensorflow.keras.models import Model
    from tensorflow.keras.optimizers import Adam
    TF_AVAILABLE = True
except:
    TF_AVAILABLE = False


class DetectorBase:
    """Base class for all detectors"""
    def __init__(self, name):
        self.name = name
        self.model = None
        self.is_fitted = False
    
    def fit(self, X):
        raise NotImplementedError
    
    def predict(self, X):
        raise NotImplementedError
    
    def score(self, X):
        raise NotImplementedError


# ============================================================================
# SUPERVISED MODELS (for labeled data)
# ============================================================================

class RandomForestSupervisedExtended(DetectorBase):
    """Random Forest Classifier (Supervised)"""
    def __init__(self, n_estimators=100, random_state=42):
        super().__init__("RandomForest (Supervised)")
        self.model = RandomForestClassifier(n_estimators=n_estimators, random_state=random_state, n_jobs=-1)
    
    def fit(self, X, y):
        self.model.fit(X, y)
        self.is_fitted = True
        return self
    
    def predict(self, X):
        return self.model.predict(X)
    
    def score(self, X):
        # Return probability of anomaly class (class 1)
        proba = self.model.predict_proba(X)
        return proba[:, 1]


class GradientBoostingSupervised(DetectorBase):
    """Gradient Boosting Classifier (Supervised)"""
    def __init__(self, n_estimators=100, learning_rate=0.1, random_state=42):
        super().__init__("GradientBoosting (Supervised)")
        self.model = GradientBoostingClassifier(n_estimators=n_estimators, learning_rate=learning_rate, random_state=random_state)
    
    def fit(self, X, y):
        self.model.fit(X, y)
        self.is_fitted = True
        return self
    
    def predict(self, X):
        return self.model.predict(X)
    
    def score(self, X):
        proba = self.model.predict_proba(X)
        return proba[:, 1]


class AdaBoostSupervised(DetectorBase):
    """AdaBoost Classifier (Supervised)"""
    def __init__(self, n_estimators=100, learning_rate=1.0, random_state=42):
        super().__init__("AdaBoost (Supervised)")
        self.model = AdaBoostClassifier(n_estimators=n_estimators, learning_rate=learning_rate, random_state=random_state)
    
    def fit(self, X, y):
        self.model.fit(X, y)
        self.is_fitted = True
        return self
    
    def predict(self, X):
        return self.model.predict(X)
    
    def score(self, X):
        proba = self.model.predict_proba(X)
        return proba[:, 1]


class SVMSupervised(DetectorBase):
    """Support Vector Machine Classifier (Supervised)"""
    def __init__(self, kernel='rbf', C=1.0, gamma='scale', probability=True, random_state=42):
        super().__init__("SVM (Supervised)")
        self.model = SVC(kernel=kernel, C=C, gamma=gamma, probability=probability, random_state=random_state)
    
    def fit(self, X, y):
        self.model.fit(X, y)
        self.is_fitted = True
        return self
    
    def predict(self, X):
        return self.model.predict(X)
    
    def score(self, X):
        proba = self.model.predict_proba(X)
        return proba[:, 1]


class LogisticRegressionSupervised(DetectorBase):
    """Logistic Regression (Supervised)"""
    def __init__(self, max_iter=1000, random_state=42):
        super().__init__("LogisticRegression (Supervised)")
        self.model = LogisticRegression(max_iter=max_iter, random_state=random_state)
    
    def fit(self, X, y):
        self.model.fit(X, y)
        self.is_fitted = True
        return self
    
    def predict(self, X):
        return self.model.predict(X)
    
    def score(self, X):
        proba = self.model.predict_proba(X)
        return proba[:, 1]


class MLPSupervised(DetectorBase):
    """Multi-Layer Perceptron Classifier (Supervised)"""
    def __init__(self, hidden_layers=(100, 50), max_iter=500, random_state=42):
        super().__init__("MLP (Supervised)")
        self.model = MLPClassifier(hidden_layer_sizes=hidden_layers, max_iter=max_iter, random_state=random_state)
    
    def fit(self, X, y):
        self.model.fit(X, y)
        self.is_fitted = True
        return self
    
    def predict(self, X):
        return self.model.predict(X)
    
    def score(self, X):
        proba = self.model.predict_proba(X)
        return proba[:, 1]


class DecisionTreeSupervised(DetectorBase):
    """Decision Tree Classifier (Supervised)"""
    def __init__(self, max_depth=10, random_state=42):
        super().__init__("DecisionTree (Supervised)")
        self.model = DecisionTreeClassifier(max_depth=max_depth, random_state=random_state)
    
    def fit(self, X, y):
        self.model.fit(X, y)
        self.is_fitted = True
        return self
    
    def predict(self, X):
        return self.model.predict(X)
    
    def score(self, X):
        proba = self.model.predict_proba(X)
        return proba[:, 1]


class KNNSupervised(DetectorBase):
    """K-Nearest Neighbors Classifier (Supervised)"""
    def __init__(self, n_neighbors=5):
        super().__init__("KNN (Supervised)")
        self.model = KNeighborsClassifier(n_neighbors=n_neighbors, n_jobs=-1)
    
    def fit(self, X, y):
        self.model.fit(X, y)
        self.is_fitted = True
        return self
    
    def predict(self, X):
        return self.model.predict(X)
    
    def score(self, X):
        proba = self.model.predict_proba(X)
        return proba[:, 1]


# ============================================================================
# UNSUPERVISED MODELS (for unlabeled data)
# ============================================================================

class IsolationForestUnsupervised(DetectorBase):
    """Isolation Forest (Unsupervised)"""
    def __init__(self, contamination=0.1, random_state=42):
        super().__init__("IsolationForest (Unsupervised)")
        self.model = IsolationForest(contamination=contamination, random_state=random_state)
    
    def fit(self, X):
        self.model.fit(X)
        self.is_fitted = True
        return self
    
    def predict(self, X):
        return self.model.predict(X)
    
    def score(self, X):
        # Negative scores indicate anomalies; normalize to [0,1]
        scores = -self.model.score_samples(X)
        return (scores - scores.min()) / (scores.max() - scores.min() + 1e-10)


class LocalOutlierFactorUnsupervised(DetectorBase):
    """Local Outlier Factor (Unsupervised)"""
    def __init__(self, n_neighbors=20, contamination=0.1):
        super().__init__("LOF (Unsupervised)")
        self.model = LocalOutlierFactor(n_neighbors=n_neighbors, contamination=contamination, novelty=False)
    
    def fit(self, X):
        self.model.fit(X)
        self.is_fitted = True
        return self
    
    def predict(self, X):
        return self.model.predict(X)
    
    def score(self, X):
        # LOF returns negative outlier factors; normalize
        lof_scores = -self.model.negative_outlier_factor_
        return (lof_scores - lof_scores.min()) / (lof_scores.max() - lof_scores.min() + 1e-10)


class OneClassSVMUnsupervised(DetectorBase):
    """One-Class SVM (Unsupervised)"""
    def __init__(self, kernel='rbf', nu=0.05, gamma='auto'):
        super().__init__("OneClassSVM (Unsupervised)")
        self.model = OneClassSVM(kernel=kernel, nu=nu, gamma=gamma)
    
    def fit(self, X):
        self.model.fit(X)
        self.is_fitted = True
        return self
    
    def predict(self, X):
        return self.model.predict(X)
    
    def score(self, X):
        # Decision function: positive=normal, negative=anomaly
        scores = -self.model.decision_function(X)
        return (scores - scores.min()) / (scores.max() - scores.min() + 1e-10)


class EllipticEnvelopeUnsupervised(DetectorBase):
    """Elliptic Envelope (Robust Covariance) (Unsupervised)"""
    def __init__(self, contamination=0.1, random_state=42):
        super().__init__("EllipticEnvelope (Unsupervised)")
        self.model = EllipticEnvelope(contamination=contamination, random_state=random_state)
    
    def fit(self, X):
        self.model.fit(X)
        self.is_fitted = True
        return self
    
    def predict(self, X):
        return self.model.predict(X)
    
    def score(self, X):
        # Mahalanobis distance
        scores = -self.model.mahalanobis(X)
        return (scores - scores.min()) / (scores.max() - scores.min() + 1e-10)


class AutoencoderUnsupervised(DetectorBase):
    """Autoencoder (Reconstruction Error) (Unsupervised)"""
    def __init__(self, encoding_dim=8, epochs=50, batch_size=32):
        super().__init__("Autoencoder (Unsupervised)")
        self.encoding_dim = encoding_dim
        self.epochs = epochs
        self.batch_size = batch_size
        self.model = None
        self.encoder = None
        self.reconstruction_threshold = None
    
    def fit(self, X):
        if not TF_AVAILABLE:
            raise RuntimeError("TensorFlow not available. Install with: pip install tensorflow")
        
        input_dim = X.shape[1]
        
        # Encoder
        input_layer = Input(shape=(input_dim,))
        encoded = Dense(self.encoding_dim, activation='relu')(input_layer)
        
        # Decoder
        decoded = Dense(input_dim, activation='linear')(encoded)
        
        # Autoencoder
        self.model = Model(input_layer, decoded)
        self.model.compile(optimizer=Adam(learning_rate=0.001), loss='mse')
        
        # Train
        self.model.fit(X, X, epochs=self.epochs, batch_size=self.batch_size, verbose=0)
        
        self.is_fitted = True
        return self
    
    def predict(self, X):
        # Not applicable for unsupervised autoencoder
        return np.zeros(len(X))
    
    def score(self, X):
        if not TF_AVAILABLE:
            return np.zeros(len(X))
        
        # Reconstruction error
        X_reconstructed = self.model.predict(X, verbose=0)
        errors = np.mean(np.power(X - X_reconstructed, 2), axis=1)
        
        # Normalize
        return (errors - errors.min()) / (errors.max() - errors.min() + 1e-10)


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def get_all_supervised_models():
    """Return list of all supervised models"""
    return [
        RandomForestSupervisedExtended(),
        GradientBoostingSupervised(),
        AdaBoostSupervised(),
        SVMSupervised(),
        LogisticRegressionSupervised(),
        MLPSupervised(),
        DecisionTreeSupervised(),
        KNNSupervised(),
    ]


def get_all_unsupervised_models():
    """Return list of all unsupervised models"""
    models = [
        IsolationForestUnsupervised(),
        LocalOutlierFactorUnsupervised(),
        OneClassSVMUnsupervised(),
        EllipticEnvelopeUnsupervised(),
    ]
    if TF_AVAILABLE:
        models.append(AutoencoderUnsupervised())
    return models


def run_extended_experiments(X, y, use_supervised=True, use_unsupervised=True):
    """
    Run experiments with all supervised and unsupervised models.
    
    Parameters:
    -----------
    X : array-like, shape (n_samples, n_features)
        Feature matrix
    y : array-like, shape (n_samples,)
        Binary labels (0=normal, 1=anomaly)
    use_supervised : bool
        Whether to train supervised models
    use_unsupervised : bool
        Whether to train unsupervised models
    
    Returns:
    --------
    results : list of dict
        Each dict contains: model, scores, metrics
    """
    results = []
    
    # Standardize features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # =====================================================================
    # SUPERVISED MODELS
    # =====================================================================
    if use_supervised:
        print("\n" + "="*70)
        print("SUPERVISED MODELS (Trained on labeled data)")
        print("="*70)
        
        supervised_models = get_all_supervised_models()
        
        for model in supervised_models:
            print(f"\nTraining {model.name}...")
            t0 = time.time()
            
            try:
                model.fit(X_scaled, y)
                t_train = time.time() - t0
                
                # Get predictions
                y_pred = model.predict(X_scaled)
                scores = model.score(X_scaled)
                
                # Compute metrics
                metrics = {
                    'model': model.name,
                    'model_type': 'Supervised',
                    'time_s': t_train,
                    'average_precision': average_precision_score(y, scores),
                    'roc_auc': roc_auc_score(y, scores),
                    'accuracy': accuracy_score(y, y_pred),
                    'precision': precision_score(y, y_pred, zero_division=0),
                    'recall': recall_score(y, y_pred, zero_division=0),
                    'f1': f1_score(y, y_pred, zero_division=0),
                    'scores': scores
                }
                
                results.append(metrics)
                print(f"  ✓ Done in {t_train:.2f}s | AUPRC: {metrics['average_precision']:.4f} | ROC-AUC: {metrics['roc_auc']:.4f} | Acc: {metrics['accuracy']:.4f}")
            
            except Exception as e:
                print(f"  ✗ Failed: {str(e)}")
    
    # =====================================================================
    # UNSUPERVISED MODELS
    # =====================================================================
    if use_unsupervised:
        print("\n" + "="*70)
        print("UNSUPERVISED MODELS (Trained on unlabeled data)")
        print("="*70)
        
        unsupervised_models = get_all_unsupervised_models()
        
        for model in unsupervised_models:
            print(f"\nTraining {model.name}...")
            t0 = time.time()
            
            try:
                model.fit(X_scaled)
                t_train = time.time() - t0
                
                # Get scores
                scores = model.score(X_scaled)
                
                # Compute metrics (scores vs true labels)
                metrics = {
                    'model': model.name,
                    'model_type': 'Unsupervised',
                    'time_s': t_train,
                    'average_precision': average_precision_score(y, scores),
                    'roc_auc': roc_auc_score(y, scores),
                    'accuracy': None,  # Not applicable for unsupervised
                    'precision': None,
                    'recall': None,
                    'f1': None,
                    'scores': scores
                }
                
                results.append(metrics)
                print(f"  ✓ Done in {t_train:.2f}s | AUPRC: {metrics['average_precision']:.4f} | ROC-AUC: {metrics['roc_auc']:.4f}")
            
            except Exception as e:
                print(f"  ✗ Failed: {str(e)}")
    
    return results


def results_to_dataframe(results):
    """Convert results list to formatted DataFrame"""
    df = pd.DataFrame([{
        'Model': r['model'],
        'Type': r['model_type'],
        'Time (s)': f"{r['time_s']:.4f}",
        'AUPRC': f"{r['average_precision']:.4f}",
        'ROC-AUC': f"{r['roc_auc']:.4f}",
        'Accuracy': f"{r['accuracy']:.4f}" if r['accuracy'] is not None else 'N/A',
        'Precision': f"{r['precision']:.4f}" if r['precision'] is not None else 'N/A',
        'Recall': f"{r['recall']:.4f}" if r['recall'] is not None else 'N/A',
        'F1': f"{r['f1']:.4f}" if r['f1'] is not None else 'N/A'
    } for r in results])
    
    return df
