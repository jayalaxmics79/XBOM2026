import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay

def plot_anomaly_scores(df, scores, threshold=None):
    plt.figure(figsize=(10, 6))
    sns.histplot(scores, bins=50, kde=True)
    if threshold is not None:
        plt.axvline(threshold, color='red', linestyle='--', label='Threshold')
    plt.title('Anomaly Scores Distribution')
    plt.xlabel('Anomaly Score')
    plt.ylabel('Frequency')
    plt.legend()
    plt.show()

def plot_anomalies(df, preds, x_col, y_col):
    plt.figure(figsize=(10, 6))
    normal = df[preds == 1]
    anomaly = df[preds == -1]
    plt.scatter(normal[x_col], normal[y_col], c='blue', label='Normal')
    plt.scatter(anomaly[x_col], anomaly[y_col], c='red', label='Anomaly')
    plt.xlabel(x_col)
    plt.ylabel(y_col)
    plt.title('Anomaly Detection Results')
    plt.legend()
    plt.show()

def plot_confusion_matrix(y_true, y_pred):
    cm = confusion_matrix(y_true, y_pred)
    disp = ConfusionMatrixDisplay(confusion_matrix=cm)
    disp.plot(cmap='Blues')
    plt.title('Confusion Matrix')
    plt.show()

def plot_feature_importance(model, feature_names):
    importances = model.feature_importances_
    indices = np.argsort(importances)[::-1]
    plt.figure(figsize=(10, 6))
    plt.title("Feature Importances")
    plt.bar(range(len(importances)), importances[indices], align="center")
    plt.xticks(range(len(importances)), [feature_names[i] for i in indices], rotation=45)
    plt.tight_layout()
    plt.show()

def plot_pairplot(df, label_col='anomaly'):
    # Ensure label column is of type int for palette matching
    df = df.copy()
    df[label_col] = df[label_col].astype(int)
    sns.pairplot(df, hue=label_col, palette={1: 'blue', -1: 'red'})
    plt.suptitle('Pairplot of Features by Anomaly', y=1.02)
    plt.show()
