"""
Comprehensive SBOM Anomaly Detection Experiment
Trains and evaluates all supervised and unsupervised models
"""

import os
import sys
import pandas as pd
import numpy as np
from data_generator import generate_synthetic_sbom
from models_extended import run_extended_experiments, results_to_dataframe

# Generate synthetic SBOM dataset
print("Generating synthetic SBOM dataset (10,000 samples)...")
print("="*70)
synthetic_df = generate_synthetic_sbom(n=10000, anomaly_fraction=0.1, seed=42)
print(f"Dataset shape: {synthetic_df.shape}")
print(f"Anomalies: {(synthetic_df['true_label']==1).sum()} ({100*synthetic_df['true_label'].mean():.1f}%)")

# Prepare features and labels
X = synthetic_df.select_dtypes(include=['int64', 'float64']).drop(columns=['true_label'], errors='ignore')
y = synthetic_df['true_label'].values

print(f"\nFeatures shape: {X.shape}")
print(f"Features: {list(X.columns)}")

# =========================================================================
# RUN COMPREHENSIVE EXPERIMENTS
# =========================================================================
print("\n" + "="*70)
print("COMPREHENSIVE MODEL COMPARISON: SBOM ANOMALY DETECTION")
print("="*70)

results = run_extended_experiments(X.values, y, use_supervised=True, use_unsupervised=True)

# =========================================================================
# DISPLAY RESULTS
# =========================================================================
print("\n" + "="*70)
print("SUMMARY RESULTS TABLE")
print("="*70)

results_df = results_to_dataframe(results)
print(results_df.to_string(index=False))

# Save to CSV
output_file = 'comprehensive_experiment_results.csv'
results_df.to_csv(output_file, index=False)
print(f"\n✓ Results saved to: {output_file}")

# =========================================================================
# DETAILED ANALYSIS
# =========================================================================
print("\n" + "="*70)
print("DETAILED ANALYSIS BY MODEL TYPE")
print("="*70)

supervised_results = [r for r in results if r['model_type'] == 'Supervised']
unsupervised_results = [r for r in results if r['model_type'] == 'Unsupervised']

if supervised_results:
    print("\n--- SUPERVISED MODELS ---")
    print(f"Count: {len(supervised_results)}")
    sup_df = results_to_dataframe(supervised_results)
    print(sup_df.to_string(index=False))
    
    best_sup = max(supervised_results, key=lambda r: r['average_precision'])
    print(f"\n✓ Best Supervised: {best_sup['model']} (AUPRC: {best_sup['average_precision']:.4f})")

if unsupervised_results:
    print("\n--- UNSUPERVISED MODELS ---")
    print(f"Count: {len(unsupervised_results)}")
    unsup_df = results_to_dataframe(unsupervised_results)
    print(unsup_df.to_string(index=False))
    
    best_unsup = max(unsupervised_results, key=lambda r: r['average_precision'])
    print(f"\n✓ Best Unsupervised: {best_unsup['model']} (AUPRC: {best_unsup['average_precision']:.4f})")

# =========================================================================
# RANKING
# =========================================================================
print("\n" + "="*70)
print("OVERALL RANKING (by AUPRC)")
print("="*70)

sorted_results = sorted(results, key=lambda r: r['average_precision'], reverse=True)
for rank, result in enumerate(sorted_results, 1):
    print(f"{rank:2d}. {result['model']:35s} | AUPRC: {result['average_precision']:.4f} | ROC-AUC: {result['roc_auc']:.4f} | Time: {result['time_s']:.2f}s")

# =========================================================================
# KEY INSIGHTS
# =========================================================================
print("\n" + "="*70)
print("KEY INSIGHTS")
print("="*70)

# Best overall
best_overall = max(results, key=lambda r: r['average_precision'])
print(f"\n✓ Best Overall Model: {best_overall['model']}")
print(f"   - AUPRC: {best_overall['average_precision']:.4f}")
print(f"   - ROC-AUC: {best_overall['roc_auc']:.4f}")
print(f"   - Training Time: {best_overall['time_s']:.4f}s")

# Fastest model
fastest = min(results, key=lambda r: r['time_s'])
print(f"\n⚡ Fastest Model: {fastest['model']} ({fastest['time_s']:.4f}s)")

# Supervised vs Unsupervised comparison
avg_sup_auprc = np.mean([r['average_precision'] for r in supervised_results]) if supervised_results else 0
avg_unsup_auprc = np.mean([r['average_precision'] for r in unsupervised_results]) if unsupervised_results else 0
print(f"\n📊 Supervised Models Average AUPRC: {avg_sup_auprc:.4f}")
print(f"📊 Unsupervised Models Average AUPRC: {avg_unsup_auprc:.4f}")

if avg_sup_auprc > avg_unsup_auprc:
    print(f"   → Supervised models perform {100*(avg_sup_auprc-avg_unsup_auprc)/avg_unsup_auprc:.1f}% better on average")
else:
    print(f"   → Unsupervised models perform {100*(avg_unsup_auprc-avg_sup_auprc)/avg_sup_auprc:.1f}% better on average")

print("\n" + "="*70)
