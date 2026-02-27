import time
import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_recall_fscore_support, accuracy_score, roc_auc_score, average_precision_score
from sbom_loader import load_sbom_data
from data_generator import generate_synthetic_sbom
from models import (
    IsolationForestWrapper,
    OneClassSVMWrapper,
    LOFWrapper,
    RandomForestSupervised,
    AutoencoderWrapper,
    ensemble_average,
)


def run_experiments(filepath=None, use_synthetic=False, synthetic_size=20000):
    if use_synthetic or filepath is None:
        print(f"Generating synthetic dataset ({synthetic_size} rows)...")
        df = generate_synthetic_sbom(n=synthetic_size, anomaly_fraction=0.01)
    else:
        df = load_sbom_data(filepath)

    # Select numeric features
    features = df.select_dtypes(include=['number']).copy()
    if 'true_label' in features.columns:
        y = features['true_label'].values
        features = features.drop(columns=['true_label'])
    else:
        y = None

    if features.shape[1] == 0:
        raise ValueError("No numeric features found. Extend featurization before running experiments.")

    X = features.values

    results = []

    unsupervised = [
        IsolationForestWrapper(n_estimators=200, contamination=0.01, random_state=42),
        OneClassSVMWrapper(gamma='auto', nu=0.01),
        LOFWrapper(novelty=True, n_neighbors=20),
    ]

    for detector in unsupervised:
        t0 = time.time()
        try:
            detector.fit(X)
            scores = detector.score(X)
            t1 = time.time()
            print(f"{detector.name} done in {t1-t0:.2f}s")
            if y is not None:
                # threshold by top-k percent if necessary; compute PR-AUC
                ap = average_precision_score(y, scores)
                try:
                    roc = roc_auc_score(y, scores)
                except Exception:
                    roc = None
                results.append({'model': detector.name, 'time_s': t1-t0, 'average_precision': ap, 'roc_auc': roc})
            else:
                results.append({'model': detector.name, 'time_s': t1-t0, 'anomaly_rate': float((scores > np.percentile(scores, 99)).mean())})
        except Exception as e:
            print(f"{detector.name} failed: {e}")

    try:
        ae = AutoencoderWrapper(hidden_layers=(64, 32), epochs=10, batch_size=256, verbose=0)
        t0 = time.time()
        ae.fit(X)
        scores = ae.score(X)
        t1 = time.time()
        print(f"autoencoder done in {t1-t0:.2f}s")
        if y is not None:
            ap = average_precision_score(y, scores)
            try:
                roc = roc_auc_score(y, scores)
            except Exception:
                roc = None
            results.append({'model': 'autoencoder', 'time_s': t1-t0, 'average_precision': ap, 'roc_auc': roc})
        else:
            results.append({'model': 'autoencoder', 'time_s': t1-t0, 'anomaly_rate': float((scores > np.percentile(scores, 99)).mean())})
    except Exception as e:
        print('Autoencoder skipped (TensorFlow may be missing):', e)

    if y is not None:
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
        rf = RandomForestSupervised(n_estimators=200, random_state=42)
        t0 = time.time()
        rf.fit(X_train, y_train)
        t1 = time.time()
        probs = rf.score(X_test)
        pred = (probs > 0.5).astype(int)
        acc = accuracy_score(y_test, pred)
        prec, rec, f1, _ = precision_recall_fscore_support(y_test, pred, average='binary', zero_division=0)
        try:
            ap = average_precision_score(y_test, probs)
            roc = roc_auc_score(y_test, probs)
        except Exception:
            ap, roc = None, None
        results.append({'model': 'random_forest_supervised', 'time_s': t1-t0, 'accuracy': acc, 'precision': prec, 'recall': rec, 'f1': f1, 'average_precision': ap, 'roc_auc': roc})

    try:
        fitted = [d for d in unsupervised if hasattr(d, 'score')]
        ensemble_scores = ensemble_average(fitted, X)
        if y is not None:
            ap = average_precision_score(y, ensemble_scores)
            roc = roc_auc_score(y, ensemble_scores)
            results.append({'model': 'ensemble_average', 'time_s': None, 'average_precision': ap, 'roc_auc': roc})
        else:
            results.append({'model': 'ensemble_average', 'time_s': None, 'anomaly_rate': float((ensemble_scores > np.percentile(ensemble_scores, 99)).mean())})
    except Exception as e:
        print('Ensemble failed:', e)

    res_df = pd.DataFrame(results)
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'experiment_results.csv')
    res_df.to_csv(out_path, index=False)
    print('\nExperiment summary:')
    print(res_df)
    print(f"Results saved to {out_path}")


if __name__ == '__main__':
    run_experiments(use_synthetic=True, synthetic_size=20000)
