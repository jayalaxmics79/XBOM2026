import time
import numpy as np
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.svm import OneClassSVM
from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import MinMaxScaler

try:
    from tensorflow.keras import Model, Sequential
    from tensorflow.keras.layers import Dense, Input
    from tensorflow.keras.optimizers import Adam
    has_tf = True
except Exception:
    has_tf = False


class BaseDetector:


class IsolationForestWrapper(BaseDetector):
    name = "isolation_forest"

    def __init__(self, **kwargs):
        self.model = IsolationForest(**kwargs)

    def fit(self, X, y=None):
        self.model.fit(X)

    def score(self, X):
        return -self.model.decision_function(X)


class OneClassSVMWrapper(BaseDetector):
    name = "one_class_svm"

    def __init__(self, **kwargs):
        self.model = OneClassSVM(**kwargs)

    def fit(self, X, y=None):
        self.model.fit(X)

    def score(self, X):
        return -self.model.decision_function(X)


class LOFWrapper(BaseDetector):
    name = "local_outlier_factor"

    def __init__(self, novelty=True, **kwargs):
        self.model = LocalOutlierFactor(novelty=novelty, **kwargs)

    def fit(self, X, y=None):
        self.model.fit(X)

    def score(self, X):
        if hasattr(self.model, 'decision_function'):
            return -self.model.decision_function(X)
        else:
            lof = self.model._decision_function(X)
            return -lof


class RandomForestSupervised(BaseDetector):
    name = "random_forest_supervised"

    def __init__(self, **kwargs):
        self.model = RandomForestClassifier(**kwargs)

    def fit(self, X, y=None):
        if y is None:
            raise ValueError("RandomForestSupervised requires labels y to fit")
        self.model.fit(X, y)

    def score(self, X):
        if hasattr(self.model, 'predict_proba'):
            probs = self.model.predict_proba(X)[:, 1]
            return probs
        else:
            return self.model.predict(X)


class AutoencoderWrapper(BaseDetector):
    name = "autoencoder"

    def __init__(self, hidden_layers=(64, 32), epochs=20, batch_size=256, lr=1e-3, verbose=0):
        if not has_tf:
            raise RuntimeError("TensorFlow/Keras is required for AutoencoderWrapper")
        self.hidden_layers = hidden_layers
        self.epochs = epochs
        self.batch_size = batch_size
        self.lr = lr
        self.verbose = verbose
        self.model = None

    def _build(self, input_dim):
        enc = Input(shape=(input_dim,))
        x = enc
        for h in self.hidden_layers:
            x = Dense(h, activation='relu')(x)
        for h in reversed(self.hidden_layers[:-1]):
            x = Dense(h, activation='relu')(x)
        x = Dense(input_dim, activation='linear')(x)
        m = Model(enc, x)
        m.compile(optimizer=Adam(learning_rate=self.lr), loss='mse')
        return m

    def fit(self, X, y=None):
        X = np.asarray(X, dtype=np.float32)
        self.scaler = MinMaxScaler()
        Xs = self.scaler.fit_transform(X)
        self.model = self._build(Xs.shape[1])
        self.model.fit(Xs, Xs, epochs=self.epochs, batch_size=self.batch_size, verbose=self.verbose)

    def score(self, X):
        X = np.asarray(X, dtype=np.float32)
        Xs = self.scaler.transform(X)
        recon = self.model.predict(Xs)
        err = np.mean(np.square(Xs - recon), axis=1)
        return err


def normalize_scores(scores):
    s = np.asarray(scores, dtype=float)
    if s.max() == s.min():
        return np.zeros_like(s)
    s_min, s_max = s.min(), s.max()
    return (s - s_min) / (s_max - s_min)


def ensemble_average(models, X):
    """Given a list of fitted detector instances, return averaged normalized anomaly scores."""
    scores = []
    scores = []
    for m in models:
        scores.append(normalize_scores(m.score(X)))
    stacked = np.vstack(scores)
    avg = np.mean(stacked, axis=0)
    return avg


if __name__ == '__main__':
    print("models.py: helper module for anomaly detectors")
