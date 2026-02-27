import pandas as pd
from sbom_loader import load_sbom_data
from anomaly_detector import SBOMAnomalyDetector
from plot_results import plot_anomaly_scores, plot_anomalies
from sklearn.metrics import accuracy_score, precision_score, f1_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split


data_path = r"E:\new task rahul sir\TASK\sbom_anomaly\sbom_sample.csv"  
def main():
    print("\n--- SBOM Anomaly Detection ---")
    df = load_sbom_data(data_path)
    features = df.select_dtypes(include=['number'])
    if 'true_label' in df.columns:
        print("\n--- Supervised Model Results (RandomForestClassifier) ---")
        # Using supervised RandomForestClassifier for anomaly detection (1=anomaly, 0=normal)
        X = features
        y = (df['true_label'] == -1).astype(int)  # 1 for anomaly, 0 for normal
        

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
        clf = RandomForestClassifier(random_state=42)
        clf.fit(X_train, y_train)
        y_pred = clf.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        print(f"Test set size: {len(y_test)}")
        print(f"Predicted anomalies: {sum(y_pred)} / {len(y_pred)}")
        print(f"Actual anomalies: {sum(y_test)} / {len(y_test)}")
        print(f"Supervised Accuracy: {acc:.2f}")
        print(f"Supervised Precision: {prec:.2f}")
        print(f"Supervised F1 Score: {f1:.2f}")
        print(f"Final Supervised Accuracy Value: {acc}")
        
        
        df['anomaly'] = clf.predict(features)
    else:
        print("Using unsupervised IsolationForest for anomaly detection (no ground truth labels found)")
        detector = SBOMAnomalyDetector()
        detector.fit(features)
        preds = detector.predict(features)
        df['anomaly'] = preds
        df['anomaly_score'] = detector.anomaly_score(features)

    # Visualizations
    plot_anomaly_scores(df, df.get('anomaly_score', [0]*len(df)))
    numeric_cols = features.columns.tolist()
    if len(numeric_cols) >= 2:
        plot_anomalies(df, df['anomaly'], numeric_cols[0], numeric_cols[1])
    else:
        print("Not enough numeric columns for scatter plot.")

if __name__ == "__main__":
    main()
