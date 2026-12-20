# Role-vs-Expressivity Exploration: Results and Findings

## Scope and main conclusion

This report consolidates results from all six Role-vs-Expressivity notebooks and their saved output artifacts. The study compares two ways to use a quantum circuit in the same multimodal pipeline:

- **Augmentation:** concatenate quantum branch readouts with the classical feature and use a classical linear head.
- **FusionReplacement:** use the circuit as the fusion/classification mechanism.

The strongest evidence is the matched configuration screen in Notebook 3: across the 76 measured circuit configurations, role predicts complete-modality performance substantially better than Meyer-Wallach entropy alone. Augmentation has higher average accuracy and macro-F1 than FusionReplacement in the screen and in the seeded results from Notebooks 1–2. Entropy-only grouped out-of-fold predictions are weak and its correlations with outcomes are small and statistically nonsignificant.

The robustness result is **not** that Augmentation is more robust to missing modalities. In the matched screen, the complete-minus-missing macro-F1 gap is larger for Augmentation than for FusionReplacement. A positive gap means the missing-modality score is lower; a negative gap means it is higher. The evidence supports role as a stronger predictor of classification performance than this expressivity proxy, but the missingness comparison does not show an Augmentation robustness advantage.

The evidence is mixed in quality: Notebook 3 is a single-seed, single-fold screening experiment; Notebooks 1–2 use three seeds and five folds; Notebook 4 uses diagnostic reconstructions of old circuits; Notebook 6 correctly keeps these evidence tiers separate. Results are exploratory associations, not causal effects or publication-level confirmation.

## Shared experimental setup

- 189 patients; five classes: control, CBFB_MYH11, NPM1, RUNX1_RUNX1T1, PML_RARA.
- Cached ResNet18 patient embeddings and 14-D clinical features, with the shared per-fold projection and modality-mask training harness documented in the series README.
- Five-fold patient-stratified outer CV with split seed 42. Notebooks 1–2 use seeds 42, 43, 44; screening results use one fold/seed.
- Both, image-only, and clinical-only evaluation conditions.
- Notebook 6's matched screen holds out complete circuit configurations when computing grouped OOF fit, so paired role rows from a configuration stay together.
- Expressivity is represented by Meyer-Wallach entanglement entropy. This is a proxy, not a complete measure of circuit expressivity.

## Notebook 1 — Data re-uploading

The ADRU-style circuit re-encodes input features at each of three layers, interleaved with trainable rotations and a CNOT ring. These are pooled results from three seeds and five folds:

| Role | Condition | Accuracy | Balanced accuracy | Macro-F1 | Weighted-F1 |
|---|---|---:|---:|---:|---:|
| Augmentation | Both | 0.7566 | 0.7212 | 0.7147 | 0.7516 |
| Augmentation | Clinical-only | 0.6455 | 0.5706 | 0.5731 | 0.6434 |
| Augmentation | Image-only | 0.7302 | 0.6917 | 0.6836 | 0.7220 |
| FusionReplacement | Both | 0.3757 | 0.3175 | 0.3143 | 0.3685 |
| FusionReplacement | Clinical-only | 0.5820 | 0.5178 | 0.4958 | 0.5641 |
| FusionReplacement | Image-only | 0.4709 | 0.4162 | 0.4137 | 0.4639 |

Both-modality macro-F1 is 0.4004 higher for Augmentation in this pooled evaluation. The reported FusionReplacement Meyer-Wallach entropy is 0.7130; the notebook summary does not report an Augmentation entropy value.

Saved complete-minus-missing macro-F1 gaps:

| Role | Both minus image-only | Both minus clinical-only |
|---|---:|---:|
| Augmentation | +0.0311 | +0.1417 |
| FusionReplacement | -0.0994 | -0.1814 |

The negative FusionReplacement gaps mean its single-modality pooled score exceeds its both-modality score in those comparisons; this should not be misread as a conventional positive robustness score.

Sources: [Notebook 1 summary](../../outputs/role_vs_expressivity/01_data_reuploading/01_data_reuploading_summary.json), [pooled results](../../outputs/role_vs_expressivity/01_data_reuploading/reuploading_pooled_results.csv), [robustness gaps](../../outputs/role_vs_expressivity/01_data_reuploading/reuploading_robustness_degradation.csv), [predictions](../../outputs/role_vs_expressivity/01_data_reuploading/reuploading_predictions.csv), [entropy record](../../outputs/role_vs_expressivity/01_data_reuploading/entanglement_entropy.json).

## Notebook 2 — Quantum KAN

The Quantum KAN circuit uses two layers and three sinusoidal basis terms to make each rotation angle a trainable nonlinear function of its input. These are pooled results from three seeds and five folds:

| Role | Condition | Accuracy | Balanced accuracy | Macro-F1 | Weighted-F1 |
|---|---|---:|---:|---:|---:|
| Augmentation | Both | 0.7672 | 0.7322 | 0.7273 | 0.7644 |
| Augmentation | Clinical-only | 0.6402 | 0.5618 | 0.5572 | 0.6349 |
| Augmentation | Image-only | 0.6243 | 0.5711 | 0.5636 | 0.6165 |
| FusionReplacement | Both | 0.4709 | 0.4343 | 0.4304 | 0.4758 |
| FusionReplacement | Clinical-only | 0.3069 | 0.2978 | 0.2942 | 0.3171 |
| FusionReplacement | Image-only | 0.4815 | 0.4375 | 0.4343 | 0.4856 |

Both-modality macro-F1 is 0.2969 higher for Augmentation in this pooled evaluation. The reported FusionReplacement entropy is 0.7544; an Augmentation entropy value is not present in the notebook summary.

Saved complete-minus-missing macro-F1 gaps:

| Role | Both minus image-only | Both minus clinical-only |
|---|---:|---:|
| Augmentation | +0.1637 | +0.1701 |
| FusionReplacement | -0.0039 | +0.1362 |

The KAN-specific masking check applies the presence mask after the nonlinear angle function, because a trained phase term can make the nonlinear function nonzero at zero input.

Sources: [Notebook 2 summary](../../outputs/role_vs_expressivity/02_quantum_kan/02_quantum_kan_summary.json), [pooled results](../../outputs/role_vs_expressivity/02_quantum_kan/qkan_pooled_results.csv), [robustness gaps](../../outputs/role_vs_expressivity/02_quantum_kan/qkan_robustness_degradation.csv), [predictions](../../outputs/role_vs_expressivity/02_quantum_kan/qkan_predictions.csv), [entropy record](../../outputs/role_vs_expressivity/02_quantum_kan/entanglement_entropy.json).

## Notebook 3 — Gate and entanglement sweep

The sweep varied 2, 4, 6, 8, or 10 qubits; four gate sets; four entanglement topologies; and both roles. It produced 76 matched configurations (152 role rows), measured on one screening fold/seed. The role-level summaries are:

| Role | Both accuracy mean (SD) | Both macro-F1 mean (SD) | Image-only macro-F1 mean | Clinical-only macro-F1 mean | Entropy mean (SD) |
|---|---:|---:|---:|---:|---:|
| Augmentation | 0.7133 (0.0595) | 0.6702 (0.0702) | 0.6141 | 0.6345 | 0.6048 (0.2454) |
| FusionReplacement | 0.4907 (0.1060) | 0.4035 (0.1103) | 0.4166 | 0.5170 | 0.5039 (0.2966) |

Best observed configurations in this screening fold:

| Role | Qubits / gates / topology | Parameters | Both accuracy / macro-F1 | Image-only macro-F1 | Clinical-only macro-F1 | Entropy |
|---|---|---:|---:|---:|---:|---:|
| Augmentation | 2 / RY-only / linear | 797 | 0.8421 / 0.8169 | 0.5892 | 0.5944 | 0.5839 |
| FusionReplacement | 8 / RX-RY / linear | 693 | 0.6842 / 0.6566 | 0.6119 | 0.6529 | 0.6865 |

Role-level mean complete-minus-missing gaps in the sweep:

| Role | Image-only gap | Clinical-only gap |
|---|---:|---:|
| Augmentation | +0.0562 | +0.0357 |
| FusionReplacement | -0.0131 | -0.1136 |

The sweep's average performance favors Augmentation, and its best observed complete-modality configuration also belongs to Augmentation. These are screening results; the best configuration numbers are maxima selected from the grid and are not an unbiased estimate of expected performance.

Sources: [Notebook 3 summary](../../outputs/role_vs_expressivity/03_gate_entanglement_sweep/03_gate_entanglement_sweep_summary.json), [role summary](../../outputs/role_vs_expressivity/03_gate_entanglement_sweep/sweep_role_summary.csv), [best configurations](../../outputs/role_vs_expressivity/03_gate_entanglement_sweep/sweep_best_per_role.csv), [role degradation](../../outputs/role_vs_expressivity/03_gate_entanglement_sweep/sweep_degradation_by_role.csv), [raw sweep](../../outputs/role_vs_expressivity/03_gate_entanglement_sweep/sweep_results_raw.csv), [entropies](../../outputs/role_vs_expressivity/03_gate_entanglement_sweep/sweep_entanglement_entropy.csv), [merged sweep](../../outputs/role_vs_expressivity/03_gate_entanglement_sweep/sweep_final_merged.csv).

## Notebook 4 — Retrofitted expressivity metrics

Eight prior architecture circuits were briefly retrained for 30 epochs on the full cohort to estimate entropy. These are diagnostic reconstructions, not the original trained checkpoints; original macro-F1 values are copied from each architecture's prior summary and were not regenerated by this notebook.

| Architecture | Role | Qubits | Parameters | Meyer-Wallach entropy | Referenced original both macro-F1 |
|---|---|---:|---:|---:|---:|
| QCMM_ccry | FusionReplacement | 4 | 193 | 0.0014 | 0.386 |
| PQFA_K8 | Augmentation | 4 | 313 | 0.8845 | 0.502 |
| QEMFN | FusionReplacement | 2 | 77 | 0.0011 | 0.331 |
| QCMFM | FusionReplacement | 5 | 75 | 0.8804 | 0.393 |
| QRepair_E4Equivalent | FusionReplacement | 8 | 669 | 0.3201 | 0.433 |
| QRepair_QuantumResidual | Residual/Correction | 6 | Not available | Not available | Not available |
| mmQFL_NoOpGate | FusionReplacement | 4 | 29 | 0.0959 | 0.251 |
| GatedMoE_Fixed | Augmentation | 8 | 581 | 0.4956 | 0.579 |

The quantum-residual model is a fidelity-kernel circuit; its entropy was not treated as directly comparable to the variational-circuit entries. The retrofitted entropies cannot be used to claim a relationship with original model performance because they were measured on diagnostic retrainings rather than original checkpoints.

Sources: [Notebook 4 summary](../../outputs/role_vs_expressivity/04_retrofit_expressivity_metrics/04_retrofit_expressivity_summary.json), [retrofit table](../../outputs/role_vs_expressivity/04_retrofit_expressivity_metrics/retrofit_expressivity_table.csv).

## Notebook 5 — Missing-modality robustness aggregation

Notebook 5 assembled robustness rows from the earlier notebooks and prior architecture diagnostics:

- 437 complete-minus-missing condition rows in `missing_modality_robustness.csv`.
- 221 architecture/configuration/role rows in `role_expressivity_dataset.csv`.
- The row designs are not exchangeable: the 437 robustness rows combine two missing conditions per relevant record; the 221 analysis rows are retained separately with their evidence-tier labels.
- Seeded CV contributes 120 robustness condition rows (60 analysis rows), the one-fold screen contributes 304 condition rows (152 analysis rows), and historical diagnostics contribute 13 robustness rows (9 analysis rows).

For the matched screen, Augmentation's mean gaps are positive for both missing conditions (+0.0562 image-only, +0.0357 clinical-only); FusionReplacement's are negative (-0.0131, -0.1136). Under the documented complete-minus-missing definition, smaller gaps mean less degradation. Thus this screen does **not** support the sub-hypothesis that Augmentation has better missing-modality robustness.

Source: [Notebook 5 summary](../../outputs/role_vs_expressivity/05_missing_modality_robustness/05_missing_modality_robustness_summary.json), [robustness rows](../../outputs/role_vs_expressivity/05_missing_modality_robustness/missing_modality_robustness.csv), [analysis dataset](../../outputs/role_vs_expressivity/05_missing_modality_robustness/role_expressivity_dataset.csv), [degradation figure](../../outputs/role_vs_expressivity/05_missing_modality_robustness/missing_modality_degradation_by_role.png).

## Notebook 6 — Meta-analysis

### Evidence tiers retained separately

| Evidence tier | Role | Analysis rows | Accuracy mean | Macro-F1 mean | Image-only degradation mean | Clinical-only degradation mean |
|---|---|---:|---:|---:|---:|---:|
| Screen-only | Augmentation | 76 | 0.7133 | 0.6702 | +0.0562 | +0.0357 |
| Screen-only | FusionReplacement | 76 | 0.4907 | 0.4035 | -0.0131 | -0.1136 |
| Seeded CV | Augmentation | 30 | 0.7092 | 0.6546 | +0.0898 | +0.1450 |
| Seeded CV | FusionReplacement | 30 | 0.3156 | 0.2486 | -0.0213 | -0.0544 |
| Historical diagnostic | Augmentation | 3 | 0.6440 | 0.5597 | +0.4109 | +0.0616 |
| Historical diagnostic | FusionReplacement | 5 | 0.3122 | 0.3589 | +0.1435 | +0.1110 |
| Historical diagnostic | Residual/Correction | 0 | — | — | — | — |

The 76 screen configurations are paired across roles. The seeded-CV tier contains 30 rows per role but no Augmentation entropy values in the source summaries; the historical tier has only a handful of heterogeneous records. Do not combine these tiers into a single inferential estimate.

### Paired role effects on the matched screen

Bootstrap intervals resample complete circuit configurations, preserving paired Augmentation/FusionReplacement rows. Positive performance deltas favor Augmentation. For degradation, a positive Augmentation-minus-Replacement delta means Augmentation has the larger complete-minus-missing gap and is therefore **less** robust by this measure.

| Outcome | Paired configurations | Augmentation minus FusionReplacement | 95% bootstrap CI |
|---|---:|---:|---:|
| Both-modality macro-F1 | 76 | +0.2668 | [+0.2379, +0.2977] |
| Both-modality accuracy | 76 | +0.2226 | [+0.1967, +0.2490] |
| Image-only degradation | 76 | +0.0693 | [+0.0439, +0.0950] |
| Clinical-only degradation | 76 | +0.1493 | [+0.1158, +0.1838] |

The screen has a clear paired performance advantage for Augmentation, but its complete-minus-missing gaps are also larger. Report those as separate conclusions.

### Grouped out-of-fold model comparison

Models predict outcomes from role, entropy, or both, using held-out circuit configurations. These are predictive fits on the screen, not causal estimates.

| Outcome | Predictors | Grouped OOF R² | Grouped OOF RMSE |
|---|---|---:|---:|
| Both macro-F1 | Role only | 0.6687 | 0.0932 |
| Both macro-F1 | Entropy only | 0.0031 | 0.1617 |
| Both macro-F1 | Role + entropy | 0.6683 | 0.0933 |
| Both accuracy | Role only | 0.6207 | 0.0864 |
| Both accuracy | Entropy only | -0.0072 | 0.1408 |
| Both accuracy | Role + entropy | 0.6397 | 0.0842 |
| Image-only degradation | Role only | 0.1243 | 0.0835 |
| Image-only degradation | Entropy only | -0.0146 | 0.0899 |
| Image-only degradation | Role + entropy | 0.1209 | 0.0836 |
| Clinical-only degradation | Role only | 0.3167 | 0.1079 |
| Clinical-only degradation | Entropy only | -0.0066 | 0.1309 |
| Clinical-only degradation | Role + entropy | 0.3466 | 0.1055 |

Role-only fit is substantially better than entropy-only for all four outcomes. Adding entropy barely changes the macro-F1 or image-degradation fit, while it modestly raises R² for accuracy and clinical-degradation prediction. This supports the narrower conclusion that role is more predictive than Meyer-Wallach entropy alone in this screen—not that expressivity has no possible effect.

### Correlations between entropy and outcomes

| Outcome | Spearman rho (p) | Pearson r (p) |
|---|---:|---:|
| Both macro-F1 | +0.0789 (0.3337) | +0.1120 (0.1695) |
| Both accuracy | +0.0053 (0.9487) | +0.0037 (0.9639) |
| Image-only degradation | +0.0496 (0.5437) | +0.0381 (0.6410) |
| Clinical-only degradation | -0.0823 (0.3132) | -0.0762 (0.3509) |

None of these correlations is statistically significant in the screen.

Sources: [Notebook 6 summary](../../outputs/role_vs_expressivity/06_meta_analysis/06_meta_analysis_summary.json), [model comparisons](../../outputs/role_vs_expressivity/06_meta_analysis/role_vs_expressivity_model_comparison.csv), [paired role effects](../../outputs/role_vs_expressivity/06_meta_analysis/paired_role_effects.csv), [entropy correlations](../../outputs/role_vs_expressivity/06_meta_analysis/expressivity_correlations.csv), [evidence-tier summaries](../../outputs/role_vs_expressivity/06_meta_analysis/meta_analysis_by_evidence_tier.csv), [architecture summaries](../../outputs/role_vs_expressivity/06_meta_analysis/meta_analysis_descriptive_by_architecture.csv), [paired-effects figure](../../outputs/role_vs_expressivity/06_meta_analysis/paired_role_effects.png), [model-comparison figure](../../outputs/role_vs_expressivity/06_meta_analysis/role_vs_expressivity_grouped_oof_r2.png).

## Overall findings and caveats

1. **Role is the strongest signal in the matched screen.** Augmentation substantially outperforms FusionReplacement in both-modality accuracy and macro-F1, and role-only grouped OOF models fit much better than entropy-only models.
2. **The expressivity proxy does not show a reliable linear/rank association with outcomes.** All four Pearson and Spearman tests are nonsignificant. Meyer-Wallach entropy is only one proxy and cannot rule out other circuit properties.
3. **Augmentation's performance advantage is not a missing-modality robustness advantage.** Its complete-minus-missing gaps are larger than FusionReplacement's in the matched screen; negative gaps for FusionReplacement mean some missing-condition scores exceed the both-modality score.
4. **Do not overstate the screen.** Notebook 3 uses one fold/seed and selects best configurations from a grid. The apparent best scores are screening maxima; lock configurations and re-evaluate them under the full five-fold, seven-seed protocol before making a confirmatory claim.
5. **Do not treat the retrofitted historical entropy values as original-model measurements.** Original checkpoints were unavailable; the notebook used 30-epoch full-cohort diagnostic reconstructions.
6. **Keep the evidence tiers separate.** Seeded CV, single-fold screen, and historical diagnostic records have different sampling designs and are not exchangeable.
7. **The series README is stale about notebook status.** It labels Notebooks 3–6 as "not yet built," but all six notebook files and output directories are present. This report follows the saved notebooks and outputs.

## Artifact index

All generated results are under [`outputs/role_vs_expressivity/`](../../outputs/role_vs_expressivity/), organized by notebook number:

- `01_data_reuploading/` — pooled metrics, robustness gaps, predictions, and entropy.
- `02_quantum_kan/` — pooled metrics, robustness gaps, predictions, and entropy.
- `03_gate_entanglement_sweep/` — raw and merged grid, role summaries, best configurations, degradation, and entropy.
- `04_retrofit_expressivity_metrics/` — summary and diagnostic entropy table for prior architectures.
- `05_missing_modality_robustness/` — 437 robustness rows, 221 analysis rows, summary, and figure.
- `06_meta_analysis/` — evidence-tier and architecture summaries, grouped-OOF comparisons, paired effects, correlations, summary, and figures.

Notebook sources: [01 Data Re-uploading](RoleVsExpressivity_01_DataReuploading.ipynb), [02 Quantum KAN](RoleVsExpressivity_02_QuantumKAN.ipynb), [03 Gate/Entanglement Sweep](RoleVsExpressivity_03_GateEntanglementSweep.ipynb), [04 Retrofit Metrics](RoleVsExpressivity_04_RetrofitExpressivityMetrics.ipynb), [05 Missing-Modality Robustness](RoleVsExpressivity_05_MissingModalityRobustness.ipynb), [06 Meta-Analysis](RoleVsExpressivity_06_MetaAnalysis.ipynb), and the [series README](RoleVsExpressivity_README.md).
