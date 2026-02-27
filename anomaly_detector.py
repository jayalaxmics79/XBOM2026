import os
from sklearn.ensemble import IsolationForest
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from sklearn.decomposition import PCA

class SBOMAnomalyDetector:
    def __init__(self, n_estimators=100, contamination=0.05, random_state=42):
        self.model = IsolationForest(n_estimators=n_estimators, contamination=contamination, random_state=random_state)

    def fit(self, X):
        self.model.fit(X)

    def predict(self, X):
        return self.model.predict(X)

    def anomaly_score(self, X):
        return self.model.decision_function(X)

    def generate_results_summary(self, X, component_names=None):
        predictions = self.predict(X)
        scores = self.anomaly_score(X)
        
        results_df = pd.DataFrame({
            'Component': component_names if component_names is not None else range(len(X)),
            'Prediction': predictions,
            'Anomaly_Score': scores
        })
        
        # Add detailed interpretation
        results_df['Status'] = results_df['Prediction'].map({1: 'Normal', -1: 'Anomaly'})
        results_df['Risk_Level'] = pd.qcut(results_df['Anomaly_Score'], 
                                         q=4, 
                                         labels=['Critical', 'High', 'Medium', 'Low'])
        anomaly_threshold = np.percentile(scores, 5)
        high_risk_components = sum(scores < anomaly_threshold)
        
        summary = {
            'Component Analysis': {
                'Total Components': len(X),
                'Normal Components': sum(predictions == 1),
                'Anomalous Components': sum(predictions == -1),
                'Anomaly Rate': f"{(sum(predictions == -1) / len(X)) * 100:.2f}%"
            },
            'Risk Assessment': {
                'Critical Risk Components': sum(results_df['Risk_Level'] == 'Critical'),
                'High Risk Components': sum(results_df['Risk_Level'] == 'High'),
                'Medium Risk Components': sum(results_df['Risk_Level'] == 'Medium'),
                'Low Risk Components': sum(results_df['Risk_Level'] == 'Low')
            },
            'Score Analysis': {
                'Average Anomaly Score': f"{scores.mean():.3f}",
                'Score Range': f"{scores.min():.3f} to {scores.max():.3f}",
                'Score Threshold': f"{anomaly_threshold:.3f}"
            },
            'Recommendations': {
                'Immediate Action Required': f"{high_risk_components} components below {anomaly_threshold:.3f} threshold",
                'Monitoring Candidates': f"{sum((scores >= anomaly_threshold) & (scores < 0))} components",
                'Stable Components': f"{sum(scores >= 0)} components"
            }
        }
        
        # Generate SBOM-specific recommendations
        recommendations = self.generate_sbom_recommendations(results_df, scores)
        summary['Detailed Recommendations'] = recommendations
        
        return results_df, summary

    def generate_sbom_recommendations(self, results_df, scores):
        critical_components = results_df[results_df['Risk_Level'] == 'Critical']['Component'].tolist()
        high_risk_components = results_df[results_df['Risk_Level'] == 'High']['Component'].tolist()
        
        recommendations = {
            'Priority Actions': [
                f"Immediate security audit required for {len(critical_components)} critical-risk components",
                f"Schedule detailed review for {len(high_risk_components)} high-risk components",
                "Implement continuous monitoring for components with anomaly scores below threshold"
            ],
            'Security Measures': [
                "Regular vulnerability scanning for identified anomalous components",
                "Version control and update management for critical dependencies",
                "Implementation of automated security testing pipeline"
            ],
            'Governance Recommendations': [
                "Establish clear update and patch management policies",
                "Document risk assessment procedures for new components",
                "Regular review of component dependencies and their security status"
            ],
            'Monitoring Strategy': [
                f"Set up alerts for components with scores below {np.percentile(scores, 5):.3f}",
                "Implement continuous integration checks for security vulnerabilities",
                "Regular review of component behavior patterns"
            ]
        }
        return recommendations

    def plot_anomaly_scores_distribution(self, X):
        scores = self.anomaly_score(X)
        plt.figure(figsize=(10, 6))
        sns.histplot(scores, bins=50, kde=True)
        plt.axvline(0, color='r', linestyle='--', label='Decision Boundary')
        plt.title('Distribution of Anomaly Scores')
        plt.xlabel('Anomaly Score')
        plt.ylabel('Count')
        plt.legend()
        plt.savefig('anomaly_scores_distribution.png')
        plt.close()

    def plot_feature_importance(self, X):
        scores = self.anomaly_score(X)
        importance = []
        for col in X.columns:
            corr = abs(np.corrcoef(X[col], scores)[0,1])
            importance.append((col, corr))
        
        importance.sort(key=lambda x: x[1], reverse=True)
        features, values = zip(*importance)
        
        plt.figure(figsize=(10, 6))
        plt.bar(features, values)
        plt.xticks(rotation=45)
        plt.title('Feature Importance in Anomaly Detection')
        plt.xlabel('Features')
        plt.ylabel('|Correlation with Anomaly Score|')
        plt.tight_layout()
        plt.savefig('feature_importance.png')
        plt.close()

    def plot_2d_scatter(self, X):
        if X.shape[1] > 2:
            pca = PCA(n_components=2)
            X_2d = pca.fit_transform(X)
        else:
            X_2d = X.values

        predictions = self.predict(X)
        plt.figure(figsize=(10, 6))
        plt.scatter(X_2d[predictions == 1, 0], X_2d[predictions == 1, 1], 
                   c='blue', label='Normal')
        plt.scatter(X_2d[predictions == -1, 0], X_2d[predictions == -1, 1], 
                   c='red', label='Anomaly')
        plt.title('2D Visualization of Anomaly Detection Results')
        plt.xlabel('First Principal Component' if X.shape[1] > 2 else X.columns[0])
        plt.ylabel('Second Principal Component' if X.shape[1] > 2 else X.columns[1])
        plt.legend()
        plt.savefig('anomaly_2d_scatter.png')
        plt.close()

if __name__ == "__main__":
    try:
        print("\n=== SBOM Anomaly Detection Analysis ===\n")
        
        print("Loading data from sbom_sample.csv...")
        df = pd.read_csv("sbom_sample.csv")
        print("Data loaded successfully!")
        print("Columns in dataset:", df.columns.tolist())
        
        print("\nExtracting numeric features...")
        features = df.select_dtypes(include=['number'])
        print("Numeric features found:", features.columns.tolist())
        
        print("\nInitializing and training anomaly detector...")
        detector = SBOMAnomalyDetector()
        detector.fit(features)
        print("Model trained successfully!")
        
        print("\nGenerating visualizations...")
        detector.plot_anomaly_scores_distribution(features)
        detector.plot_feature_importance(features)
        detector.plot_2d_scatter(features)
        print("Visualizations completed!")
        
        # Generate detailed results
        results_df, summary = detector.generate_results_summary(features, df['component_name'])
        
        print("\n=== Analysis Summary ===")
        for key, value in summary.items():
            print(f"{key}: {value}")
            
        print("\n=== Detailed Results ===")
        pd.set_option('display.max_rows', None)
        print(results_df.to_string(index=False))
        
        # Save results to CSV
        results_df.to_csv('anomaly_detection_results.csv', index=False)
        print("\nDetailed results saved to 'anomaly_detection_results.csv'")
        
    except FileNotFoundError:
        print("Error: sbom_sample.csv not found in the current directory!")
        print("Current working directory:", os.getcwd())
    except Exception as e:
        print("An error occurred:", str(e))
        import traceback
        traceback.print_exc()
