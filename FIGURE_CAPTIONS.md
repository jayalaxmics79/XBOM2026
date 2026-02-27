# SBOM Anomaly Detection - Figure Captions and File Names

## Generated Figure Files

All figures are saved in the `sbom_figures/` directory with high resolution (300 DPI) for publication-ready quality.

### Main Figures (1-11)

#### Figure 1: Feature Distributions (Histograms)
- **File:** `Figure_1_Feature_Distributions.png`
- **Caption:** "Distribution of key SBOM features (num_direct_deps, num_transitive_deps, binary_size_kb, vulnerability_score, etc.) with anomalies overlaid. The plots show that injected anomalies correspond to extreme tails (very large dependency counts and binary sizes, and high vulnerability scores), motivating detectors that capture tail behavior and multivariate interactions."

#### Figure 2: Feature Correlation Heatmap
- **File:** `Figure_2_Feature_Correlation_Matrix.png`
- **Caption:** "Correlation matrix for numeric SBOM features. Strong positive correlations between dependency counts and transitive dependencies and between binary size and vulnerability score indicate joint patterns that reconstruction-based and ensemble methods can exploit."

#### Figure 3: Dependency Graph Visualization (PageRank / Betweenness)
- **File:** `Figure_3_Dependency_Graph_PageRank.png`
- **Caption:** "Sample dependency graph with node size/color encoding PageRank and betweenness centrality. Components with high PageRank or centrality often occupy critical positions in the supply chain and, when combined with abnormal feature values, are prioritized by graph-aware anomaly scoring."

#### Figure 4: Model Training Time Comparison
- **File:** `Figure_4_Model_Training_Times.png`
- **Caption:** "Per-model training times. One‑Class SVM is the slowest for our feature dimensionality and dataset sizes, while tree-based (RandomForest) and IsolationForest train quickly; Autoencoder training time is moderate but increases with dataset size and network depth."

#### Figure 5: ROC Curves (Multi-Model)
- **File:** `Figure_5_ROC_Curves.png`
- **Caption:** "ROC curves for each detector (higher area indicates better separability). IsolationForest and the Autoencoder achieve high ROC-AUC on synthetic anomalies (separable by feature patterns), whereas One‑Class SVM underperforms, reflecting sensitivity to kernel/hyperparameter choices."

#### Figure 6: Precision–Recall Curves (Multi-Model)
- **File:** `Figure_6_Precision_Recall_Curves.png`
- **Caption:** "Precision–Recall curves (AUPRC) highlighting model performance under severe class imbalance. Average precision emphasizes practical detection quality: IsolationForest and the Autoencoder attain high AUPRC, while One‑Class SVM shows poor precision at useful recall levels."

#### Figure 7: Per-Model Score Distributions
- **File:** `Figure_7_Score_Distributions.png`
- **Caption:** "Anomaly score distributions per model with true anomalies highlighted. IsolationForest and Autoencoder produce well-separated score modes for injected anomalies (anomalies in right tail), LOF shows broader separation for local-density anomalies, and One‑Class SVM scores overlap strongly with normal samples."

#### Figure 8: 2D PCA Projection (Colored by Model Predictions)
- **File:** `Figure_8_PCA_2D_Scatter.png`
- **Caption:** "Two-dimensional PCA projection of SBOM features colored by model predictions (normal/anomaly). Clusters of anomalous points coincide with extreme feature values and central graph positions; models that capture multivariate structure (Autoencoder, IsolationForest) flag these clusters more consistently."

#### Figure 9: Top Anomalies Feature Profiles
- **File:** `Figure_9_Top_Anomalies_Features.png`
- **Caption:** "Average feature profiles for the top-N anomalies detected by each model. IsolationForest and Autoencoder top lists show exaggerated dependency counts and binary sizes, while LOF top anomalies show atypical local-degree patterns, illustrating method-specific detection modes."

#### Figure 10: Ensemble Score Distribution (Normalized Average)
- **File:** `Figure_10_Ensemble_Score_Distribution.png`
- **Caption:** "Ensemble (normalized score-average) distribution showing aggregated detector agreement. The ensemble reduces outlier model-specific noise and concentrates scores where multiple detectors concur, improving robustness for ensemble-high candidates."

#### Figure 11: Top Ensemble Anomalies (Table)
- **File:** `Figure_11_Top_Ensemble_Anomalies.png`
- **Caption:** "Top ensemble-flagged anomalies with key feature values. These candidates are those with concordant high scores across detectors (e.g., large transitive dependency counts + elevated vulnerability score + high PageRank), making them high-priority for manual review."

---

### Supplementary Figures (S1-S2)

#### Figure S1: RandomForest Feature Importance (Supervised)
- **File:** `Figure_S1_RandomForest_Feature_Importance.png`
- **Caption:** "RandomForest feature importances (supervised run on synthetic labels). Binary size, vulnerability score, and transitive dependency count are dominant predictors — consistent with injected anomaly construction and the high supervised accuracy observed."

#### Figure S2: Confusion Matrix (Supervised)
- **File:** `Figure_S2_Confusion_Matrix.png`
- **Caption:** "Confusion matrix for RandomForest (test split). The supervised classifier achieves near-perfect separation on synthetic labels, emphasizing that synthetic-label experiments should be interpreted as an upper-bound for real-world performance."

---

## Quick Reference: All File Names

```
sbom_figures/Figure_1_Feature_Distributions.png
sbom_figures/Figure_2_Feature_Correlation_Matrix.png
sbom_figures/Figure_3_Dependency_Graph_PageRank.png
sbom_figures/Figure_4_Model_Training_Times.png
sbom_figures/Figure_5_ROC_Curves.png
sbom_figures/Figure_6_Precision_Recall_Curves.png
sbom_figures/Figure_7_Score_Distributions.png
sbom_figures/Figure_8_PCA_2D_Scatter.png
sbom_figures/Figure_9_Top_Anomalies_Features.png
sbom_figures/Figure_10_Ensemble_Score_Distribution.png
sbom_figures/Figure_11_Top_Ensemble_Anomalies.png
sbom_figures/Figure_S1_RandomForest_Feature_Importance.png
sbom_figures/Figure_S2_Confusion_Matrix.png
```

---

## How to Generate All Figures

Run the final cell in the notebook (`sbom_analysis.ipynb`). The cell automatically:

1. Creates the `sbom_figures/` directory
2. Generates all 13 figures with high-resolution output (300 DPI)
3. Saves each figure as a PNG file
4. Prints a summary table of all generated files with file sizes

**Execution time:** ~5-10 minutes (depending on system resources)

---

## Usage in Your Paper

1. **Copy captions** from this document directly into your figure captions in LaTeX/Word.
2. **Reference figures** by number: "See Figure 1", "As shown in Figure 5", etc.
3. **Include file names** in supplementary materials section if required by the journal.
4. **Adjust figure widths** in your document to fit your publication template (typically 3-6 inches wide).

---

## Notes

- All figures are publication-ready (300 DPI, vector-compatible fonts).
- Captions include technical context linking model behavior to SBOM features.
- Supplementary figures (S1-S2) are optional but recommended for full transparency on supervised model performance.
- The notebook can be re-executed with different datasets or parameters to regenerate figures with updated values.
