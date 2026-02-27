import pandas as pd
import numpy as np
from datetime import datetime
from sbom_loader import load_sbom_data
from anomaly_detector import SBOMAnomalyDetector
from plot_results import plot_anomaly_scores, plot_anomalies, plot_confusion_matrix, plot_feature_importance, plot_pairplot
from sklearn.metrics import accuracy_score, precision_score, f1_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import os

data_path = r"E:\new task rahul sir\TASK\sbom_anomaly\sbom_sample.csv"

def create_excel_report(results_df, summary, original_df):
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        excel_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"sbom_analysis_{timestamp}.xlsx")
        print(f"\nAttempting to save Excel file at:\n{excel_path}")
        print(f"\nGenerating Excel report at: {excel_path}")
        
        print("Creating Excel file...")
        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
            print("Writing Component Analysis sheet...")
            results_df.to_excel(writer, sheet_name='Component Analysis', index=False)
            
            print("Writing Summary Statistics sheet...")
            summary_data = []
            for category, items in summary.items():
                if isinstance(items, dict):
                    for key, value in items.items():
                        summary_data.append([category, key, value])
            
            pd.DataFrame(summary_data, columns=['Category', 'Metric', 'Value']).to_excel(
                writer, sheet_name='Summary Statistics', index=False
            )
            
            print("Writing Recommendations sheet...")
            if 'Detailed Recommendations' in summary:
                recommendations_data = []
                for category, items in summary['Detailed Recommendations'].items():
                    for item in items:
                        recommendations_data.append([category, item])
                
                pd.DataFrame(recommendations_data, columns=['Category', 'Recommendation']).to_excel(
                    writer, sheet_name='Recommendations', index=False
                )
            
            print("Writing Full Analysis sheet...")
            if 'component_name' in original_df.columns:
                analysis_df = original_df.copy()
                analysis_df = analysis_df.merge(
                    results_df[['Component', 'Status', 'Risk_Level', 'Anomaly_Score']], 
                    left_on='component_name', 
                    right_on='Component',
                    how='left'
                )
                analysis_df.to_excel(writer, sheet_name='Full Analysis', index=False)
        
        print(f"\nExcel report successfully generated at:\n{excel_path}")
        return excel_path
        
    except Exception as e:
        print(f"\nError generating Excel report: {str(e)}")
        raise
        # Sheet 1: Component Analysis Results
        results_df.to_excel(writer, sheet_name='Component Analysis', index=False)
        
        # Sheet 2: Summary Statistics
        summary_data = []
        for category, items in summary.items():
            if isinstance(items, dict):
                for key, value in items.items():
                    summary_data.append([category, key, value])
        
        pd.DataFrame(summary_data, columns=['Category', 'Metric', 'Value']).to_excel(
            writer, sheet_name='Summary Statistics', index=False
        )
        
        # Sheet 3: Recommendations
        if 'Detailed Recommendations' in summary:
            recommendations_data = []
            for category, items in summary['Detailed Recommendations'].items():
                for item in items:
                    recommendations_data.append([category, item])
            
            pd.DataFrame(recommendations_data, columns=['Category', 'Recommendation']).to_excel(
                writer, sheet_name='Recommendations', index=False
            )
        
        # Sheet 4: Original Data with Risk Levels
        if 'component_name' in original_df.columns:
            analysis_df = original_df.copy()
            analysis_df = analysis_df.merge(
                results_df[['Component', 'Status', 'Risk_Level', 'Anomaly_Score']], 
                left_on='component_name', 
                right_on='Component',
                how='left'
            )
            analysis_df.to_excel(writer, sheet_name='Full Analysis', index=False)
    
    return excel_path

def main():
    try:
        print("\n--- SBOM Anomaly Detection ---")
        print(f"Loading SBOM data from: {data_path}")
        if not os.path.exists(data_path):
            raise FileNotFoundError(f"SBOM file not found: {data_path}")
            
        df = load_sbom_data(data_path)
        features = df.select_dtypes(include=['number'])
        
        if features.empty:
            raise ValueError("No numeric features found in the SBOM data")
            
        if 'true_label' in df.columns:
            print("\n--- Supervised Model Results (RandomForestClassifier) ---")
            X = features
            y = (df['true_label'] == -1).astype(int)
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
            
            clf = RandomForestClassifier(random_state=42)
            clf.fit(X_train, y_train)
            y_pred = clf.predict(X_test)
            
            # Calculate metrics
            acc = accuracy_score(y_test, y_pred)
            prec = precision_score(y_test, y_pred, zero_division=0)
            f1 = f1_score(y_test, y_pred, zero_division=0)
            
            print(f"Test set size: {len(y_test)}")
            print(f"Predicted anomalies: {sum(y_pred)} / {len(y_pred)}")
            print(f"Actual anomalies: {sum(y_test)} / {len(y_test)}")
            print(f"Supervised Accuracy: {acc:.2f}")
            print(f"Supervised Precision: {prec:.2f}")
            print(f"Supervised F1 Score: {f1:.2f}")
            
            df['anomaly'] = clf.predict(features)
            plot_confusion_matrix(y_test, y_pred)
            plot_feature_importance(clf, features.columns)
            plot_pairplot(df, label_col='anomaly')
        else:
            print("\n=== SBOM Security Analysis Report ===")
            print("\nInitializing unsupervised anomaly detection...")
            detector = SBOMAnomalyDetector()
            detector.fit(features)
            
            # Generate comprehensive analysis
            results_df, summary = detector.generate_results_summary(features, component_names=df['component_name'])
            
            # Display detailed analysis results
            print("\n1. Component Analysis")
            print("-" * 50)
            for key, value in summary['Component Analysis'].items():
                print(f"{key}: {value}")
                
            print("\n2. Risk Assessment")
            print("-" * 50)
            for key, value in summary['Risk Assessment'].items():
                print(f"{key}: {value}")
                
            print("\n3. Score Analysis")
            print("-" * 50)
            for key, value in summary['Score Analysis'].items():
                print(f"{key}: {value}")
                
            print("\n4. Priority Recommendations")
            print("-" * 50)
            for category, items in summary['Detailed Recommendations'].items():
                print(f"\n{category}:")
                for item in items:
                    print(f"- {item}")
            
            # Update dataframe with analysis results
            df['anomaly'] = results_df['Status']
            df['risk_level'] = results_df['Risk_Level']
            df['anomaly_score'] = results_df['Anomaly_Score']
            
            # Generate Excel report
            excel_path = create_excel_report(results_df, summary, df)
            print(f"\nDetailed Excel report generated: {excel_path}")
            
            print("\n=== Generating Visualizations ===")
            
        # Visualizations for both supervised and unsupervised cases
        plot_anomaly_scores(df, df.get('anomaly_score', [0]*len(df)))
        numeric_cols = features.columns.tolist()
        if len(numeric_cols) >= 2:
            plot_anomalies(df, df['anomaly'], numeric_cols[0], numeric_cols[1])
        else:
            print("Not enough numeric columns for scatter plot.")
            
    except Exception as e:
        print(f"\nError: {str(e)}")
        raise
        print("\n--- Supervised Model Results (RandomForestClassifier) ---")
        # Using supervised RandomForestClassifier for anomaly detection (1=anomaly, 0=normal)
        X = features
        y = (df['true_label'] == -1).astype(int)  # 1 for anomaly, 0 for normal
        # Split data for training and testing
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
        # For visualization, use the whole dataset
        df['anomaly'] = clf.predict(features)
        # Additional visualizations
        plot_confusion_matrix(y_test, y_pred)
        plot_feature_importance(clf, features.columns)
        plot_pairplot(df, label_col='anomaly')
    else:
        print("\n=== SBOM Security Analysis Report ===")
        print("\nInitializing unsupervised anomaly detection...")
        detector = SBOMAnomalyDetector()
        detector.fit(features)
        
        # Generate comprehensive analysis
        results_df, summary = detector.generate_results_summary(features, component_names=df['component_name'])
        
        # Display detailed analysis results
        print("\n1. Component Analysis")
        print("-" * 50)
        for key, value in summary['Component Analysis'].items():
            print(f"{key}: {value}")
            
        print("\n2. Risk Assessment")
        print("-" * 50)
        for key, value in summary['Risk Assessment'].items():
            print(f"{key}: {value}")
            
        print("\n3. Score Analysis")
        print("-" * 50)
        for key, value in summary['Score Analysis'].items():
            print(f"{key}: {value}")
            
        print("\n4. Priority Recommendations")
        print("-" * 50)
        for category, items in summary['Detailed Recommendations'].items():
            print(f"\n{category}:")
            for item in items:
                print(f"- {item}")
        
        # Update dataframe with analysis results
        df['anomaly'] = results_df['Status']
        df['risk_level'] = results_df['Risk_Level']
        df['anomaly_score'] = results_df['Anomaly_Score']
        
        # Save detailed results to CSV
        results_df.to_csv('sbom_analysis_results.csv', index=False)
        
        print("\n=== Generating Visualizations ===")

    # Visualizations
    plot_anomaly_scores(df, df.get('anomaly_score', [0]*len(df)))
    numeric_cols = features.columns.tolist()
    if len(numeric_cols) >= 2:
        plot_anomalies(df, df['anomaly'], numeric_cols[0], numeric_cols[1])
    else:
        print("Not enough numeric columns for scatter plot.")

if __name__ == "__main__":
    main()
