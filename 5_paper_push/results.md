# Experiment Results

This document synthesizes results from notebooks directly under `notebooks/` and their associated
output artifacts. The nested `notebooks/CAMP_Q_New/` and `notebooks/RoleVsExpressivity/` series
are intentionally excluded. Existing experiment summaries are retained, and new direct-notebook
results are added where they were not previously covered. Unless otherwise stated, metrics are
for 189 patients and five-class AML classification; accuracy is shown as a percentage and
macro-F1 as a 0–1 value. Exact tables and predictions remain in the linked output folders.

## 1. ANGA — Anchor Gradient Alignment

**Method:** Train with modality dropout and align incomplete-modality gradients toward a
complete-modality anchor gradient.

- Best complete-modality setting: `ANGA_tau0.4`, accuracy **59.3%**, macro-F1 **0.507**,
  versus no alignment at **55.0%** and **0.457**.
- Increasing alignment strength did not improve missing-modality behavior: at `tau=0.4`,
  image-only macro-F1 was **0.344** and the complete-minus-image-only gap was **0.163**.
- **Verdict:** Improves the complete-modality toy-scale result, but not missing-modality
  robustness.

Source: [`outputs/anga/anga_summary.json`](outputs/anga/anga_summary.json)

## 2. Calibration vs Classical Control

**Method:** Compare a quantum-augmented model with a classical control on accuracy, calibration,
and modality availability (five seeds, five folds).

| Condition | Classical accuracy / macro-F1 | Quantum accuracy / macro-F1 | Classical ECE | Quantum ECE |
|---|---:|---:|---:|---:|
| Both | 78.3% / 0.748 | 74.6% / 0.701 | 0.045 | 0.051 |
| Image-only | 73.0% / 0.693 | 70.4% / 0.663 | 0.070 | 0.048 |
| Clinical-only | 66.7% / 0.594 | 65.1% / 0.586 | 0.132 | 0.092 |

- Quantum ECE is lower for the single-modality conditions, but Brier score is worse in all
  conditions and `quantum_better_calibrated` is false throughout.
- **Verdict:** Classical control wins on accuracy in every condition; no overall calibration
  advantage was established.

Source: [`outputs/calibration_vs_classical_control/calibration_summary.json`](outputs/calibration_vs_classical_control/calibration_summary.json)

## 3. DPL — Decoupled Prototypes

**Method:** Use modality-decomposed, missing-case-aware class prototypes with an ArcFace-style
margin; compare the prototype-recalibration (PRC) variant and its ablation.

- Best variant, `DPL_with_PRC`: accuracy **32.8%**, macro-F1 **0.119**. Without PRC:
  **31.7%** accuracy and **0.098** macro-F1.
- Both-modality macro-F1 is **0.113**; image-only and clinical-only are **0.139** and **0.142**.
- **Verdict:** Near-floor and inconclusive; likely implementation/training issue, not a reliable
  negative result for the method.

Source: [`outputs/dpl/dpl_summary.json`](outputs/dpl/dpl_summary.json)

## 4. Gated MoE — Mask-Aware Routing

**Method:** Compare a router conditioned on modality-presence masks with a mask-blind router,
mixing image and clinical experts (five seeds, five folds).

- Mask-aware, both modalities: **66.1%** accuracy, **0.579** macro-F1; mask-blind:
  **64.0%**, **0.553**.
- Image-only performance collapses for both routers: **19.0%** accuracy and **0.064** macro-F1.
  Yet image gate weights rise to **0.91** (mask-aware) and **0.96** (mask-blind).
- **Verdict:** Inconclusive/broken image expert. Routing responds to the mask, but image-only
  classification is not usable.

Source: [`outputs/gated_moe_mask_aware/gated_moe_summary.json`](outputs/gated_moe_mask_aware/gated_moe_summary.json)

## 5. Gated MoE — Fixed Follow-up

**Method:** Follow-up implementation intended to address the original gated-MoE failure.

- Mask-aware: both and clinical-only are exactly **67.7%** accuracy / **0.590** macro-F1;
  image-only falls to **19.0%** / **0.064**.
- Mask-blind: both and clinical-only are exactly **67.2%** / **0.592**; image-only is
  **21.7%** / **0.111**.
- Image gate weights still rise under image-only input (**0.90–0.95**), while clinical-only
  results are byte-identical to both-modality results for each router.
- **Verdict:** Still broken/inconclusive; do not use as a valid gated-MoE performance result.

Source: [`outputs/gated_moe_mask_aware_fixed/gated_moe_fixed_summary.json`](outputs/gated_moe_mask_aware_fixed/gated_moe_fixed_summary.json)

## 6. GMML — Gradient Modulation

**Method:** Modulate modality gradients and constrain parameter drift to address modality
imbalance.

- Vanilla baseline: **59.3%** accuracy, **0.512** macro-F1.
- Gradient modulation and full GMML: **55.6%**, **0.472** macro-F1. Parameter-constraint-only
  exactly matches vanilla.
- Best alpha sweep (`alpha=0.1`) reaches **0.494** macro-F1, still below vanilla.
- **Verdict:** Gradient modulation did not help; the unmodified baseline is stronger.

Source: [`outputs/gmml/gmml_summary.json`](outputs/gmml/gmml_summary.json)

## 7. mmQFL — No-Op Gate

**Method:** Skip entangling gates for an absent modality instead of zero-padding its input.

- Both circuits reach **31.2%** accuracy / **0.251** macro-F1 with both modalities.
- With a missing modality, ZeroPad macro-F1 is **0.171** (image-only) and **0.176**
  (clinical-only); NoOpGate is lower at **0.108** and **0.140**.
- **Verdict:** No-OpGate did not improve robustness. Scores remain near floor, so interpret as
  inconclusive rather than a definitive test of the method.

Source: [`outputs/mmqfl/mmqfl_summary.json`](outputs/mmqfl/mmqfl_summary.json)

## 8. OGM-GE Fix

**Method:** Re-test gradient modulation with the original OGM Gaussian-noise generalization
enhancement term and sweep its noise scale.

- Vanilla baseline: **59.3%** accuracy, **0.512** macro-F1.
- Gradient modulation with OGM-GE: **56.1%**, **0.478** macro-F1. Best GE scale (`0.2`) scores
  **0.503** macro-F1, still below vanilla.
- **Verdict:** Adding the noise term did not recover the baseline or establish a gain.

Source: [`outputs/ogm_ge_fix/ogm_ge_fix_summary.json`](outputs/ogm_ge_fix/ogm_ge_fix_summary.json)

## 9. PQFA — Quantum Feature Augmentation

**Method:** Add parallel shallow quantum-circuit features to the fused representation; compare
against no quantum augmentation and a parameter-matched MLP.

| K | Method | Accuracy | Macro-F1 |
|---:|---|---:|---:|
| 2 | NoQ | 56.6% | 0.464 |
| 2 | MLP-Aug | 57.7% | 0.494 |
| 2 | PQFA | 59.3% | 0.496 |
| 4 | PQFA | 58.2% | 0.498 |
| 8 | PQFA | 58.2% | **0.502** |

- Best macro-F1 is PQFA K=8, a modest gain over NoQ. In the saved missing-modality comparison,
  PQFA both-modality macro-F1 is **0.497**, versus **0.456** for NoQ; missing-modality scores
  remain lower.
- **Verdict:** Positive but modest toy-scale augmentation result; it does not show that quantum
  fusion should replace classical fusion.

Source: [`outputs/pqfa/pqfa_summary.json`](outputs/pqfa/pqfa_summary.json)

## 10. Priority-0 — PQFA/ANGA on the Real-Scale Pipeline

**Method:** Test PQFA and ANGA using the richer 16-D fused representation and higher-capacity
real-scale pipeline instead of the squeezed toy representation.

- NoQ real weighted fusion: **70.4%** accuracy, **0.636** macro-F1.
- PQFA on 16-D fusion: **70.4%**, **0.655** macro-F1 (**+0.018**).
- ANGA with alignment: **70.4%**, **0.653** macro-F1 (**+0.016**); ANGA without alignment:
  **65.6%**, **0.590**.
- In the saved ANGA missing-modality table, aligned clinical-only macro-F1 is **0.512**, below
  no-alignment at **0.535**.
- **Verdict:** Strongest within-project positive result: modest macro-F1 gains at real scale,
  especially for PQFA; this does not establish a win over E4 under matched rigor.

Source: [`outputs/priority0/priority0_summary.json`](outputs/priority0/priority0_summary.json)

## 11. QCMFM — Two-Stage Quantum Fusion

**Method:** Test a two-stage entangled quantum fusion circuit across qubit counts and entanglement
strides, against classical logistic regression on the same 16-D input.

- Best quantum setting: five qubits, stride 1; **49.7%** accuracy, **0.393** macro-F1.
- Classical logistic regression reference: **69.3%** accuracy, **0.641** macro-F1.
- **Verdict:** Quantum configurations substantially underperform the same-input classical
  baseline.

Source: [`outputs/qcmfm/qcmfm_summary.json`](outputs/qcmfm/qcmfm_summary.json)

## 12. QCMM — Bit-Wise Quantum Fusion

**Method:** Replace classical feature concatenation with a trainable bit-wise quantum evidence
fusion circuit; compare entanglement patterns and classical fusion.

- Best quantum variant, `block`: **50.8%** accuracy, **0.415** macro-F1.
- `ccry`: **48.7%**, **0.386**; `all2all`: **46.6%**, **0.359**.
- Classical baseline: **56.6%**, **0.464** macro-F1.
- **Verdict:** All tested quantum fusion variants lose to the classical baseline.

Source: [`outputs/qcmm/qcmm_summary.json`](outputs/qcmm/qcmm_summary.json)

## 13. QEMFN — Quantum Kernel Attention

**Method:** Use quantum state-overlap attention to combine modalities, compared with classical
attention and simple concatenation.

- Quantum attention: **49.2%** accuracy, **0.331** macro-F1.
- Classical attention: **54.5%**, **0.424**; concatenation: **58.7%**, **0.481**.
- **Verdict:** Simple concatenation performs best; quantum attention is the weakest variant.

Source: [`outputs/qemfn/qemfn_summary.json`](outputs/qemfn/qemfn_summary.json)

## 14. RigorMatch — PQFA vs E4

**Method:** Compare PQFA with the E4 reference under matched rigor using seven seeds, five
patient-level folds, and bootstrap confidence intervals.

- Complete-modality bootstrap comparison: **76.7%** accuracy / **72.8%** macro-F1 for our
  model versus E4 references of **78.0%** / **74.7%**.
- E4 falls inside our 95% bootstrap interval for every reported condition/metric row; no row
  records a beat.
- **Verdict:** Statistically indistinguishable from E4 under this comparison, not a demonstrated
  win.

Source: [`outputs/rigor_match_pqfa_vs_e4/rigor_match_summary.json`](outputs/rigor_match_pqfa_vs_e4/rigor_match_summary.json)

## 15. RigorMatch v2 — K=8 PQFA and PQFA+ANGA

**Method:** Extend the matched-rigor E4 comparison to K=8 PQFA and K=8 PQFA with ANGA alignment.

- Complete-condition pooled means: PQFA K=8 **71.7%** accuracy / **0.668** macro-F1;
  PQFA+ANGA **72.9%** / **0.683**.
- In the separate bootstrap comparison, complete-condition PQFA K=8 is **76.7%** /
  **73.2%**, and PQFA+ANGA is **76.1%** / **71.9%**, versus E4 at **78.0%** / **74.7%**.
  E4 is inside the confidence interval in all 12 model/condition/metric rows; neither variant
  records a beat.
- **Verdict:** Increasing K and adding ANGA did not establish an E4 win or improve the
  matched-rigor conclusion.

Source: [`outputs/rigor_match_v2_k8_ensemble/v2_summary.json`](outputs/rigor_match_v2_k8_ensemble/v2_summary.json)

## 16. E4 Normalization Ablation

**Method:** Compare four 2,814-parameter E4 variants, changing only normalization before the
expert hypernetwork projection: original LayerNorm (E4), no normalization (E4-A), masked
LayerNorm (E4-B), and separate modality LayerNorm (E4-C). Runs use the same patient folds and
seven training seeds.

| Variant | Normalization | Both accuracy / macro-F1 | Image-only accuracy / macro-F1 | Clinical-only accuracy / macro-F1 |
|---|---|---:|---:|---:|
| E4 | Original | 73.17% / 0.691 | 65.08% / 0.598 | 65.68% / 0.582 |
| E4-A | None | **74.60% / 0.707** | **67.12% / 0.621** | 65.99% / 0.588 |
| E4-B | Masked | 73.77% / 0.696 | 65.46% / 0.602 | 66.52% / 0.592 |
| E4-C | Separate modality | 74.38% / 0.703 | 65.61% / 0.604 | **66.59% / 0.590** |

- E4-A vs E4 paired bootstrap differences are **+1.44 pp accuracy** and **+1.58 pp macro-F1**
  with 95% CIs of **[+0.23, +2.80]** and **[+0.17, +3.10]** for both modalities. Image-only
  also improves; the clinical-only intervals include zero.
- Masked and separate normalization show smaller gains; their complete-modality intervals
  include zero.
- **Verdict:** Removing the pre-projection normalization (E4-A) is the strongest ablation here,
  with a modest paired improvement on the complete-modality condition. This is an E4
  normalization result, not a quantum-residual result.

Sources: [`normalization_summary.csv`](../outputs/aml_compact_hyperq_efficiency/e4_normalization_ablation/real_data/normalization_summary.csv),
[`paired_normalization_bootstrap.csv`](../outputs/aml_compact_hyperq_efficiency/e4_normalization_ablation/real_data/paired_normalization_bootstrap.csv),
and [AML_5Class_Local_Compact_E4_Normalization_Ablation.ipynb](notebooks/AML_5Class_Local_Compact_E4_Normalization_Ablation.ipynb).

## 17. E4 Diagnostics and Residual Screening

**Methods:** Notebook 01 audits E4 out-of-fold predictions and creates residual-intelligence
features from E4 probabilities, image/clinical expert probabilities, confidence, entropy, and
expert disagreement. Notebook 02 screens logistic-gated, classical RBF-kernel, and quantum
fidelity-kernel residual learners on a grouped patient holdout (141 training / 48 test patients).

### E4 diagnostic baseline

Across seven seeds, the E4 OOF output reports mean accuracy / macro-F1 of **73.17% / 0.691**
with both modalities, **65.68% / 0.582** clinical-only, and **65.08% / 0.598** image-only.
These diagnostics motivate residual modeling but do not by themselves establish that errors are
correctable.

### Exploratory residual screening

| Screened model | Accuracy | Macro-F1 | Log loss |
|---|---:|---:|---:|
| E4 base | 60.71% | 0.600 | 0.960 |
| Logistic gate, gamma 0.5 | **63.39%** | **0.623** | 0.893 |
| RBF KRR, gamma 0.5 | 62.80% | 0.617 | 1.245 |
| Quantum fidelity KRR, gamma 0.1 | 61.01% | 0.602 | 0.970 |
| Quantum fidelity KRR, gamma 0.25 | 60.42% | 0.597 | 1.120 |
| Quantum fidelity KRR, gamma 0.5 | 59.82% | 0.590 | 1.485 |

- The quantum fidelity kernel slightly exceeds the E4 base on this one exploratory holdout at
  gamma 0.1, but trails the best classical logistic-gate and RBF models. Its larger gamma
  settings are worse than E4.
- **Verdict:** Screening only; the holdout is not the final estimate and does not support a
  quantum advantage. Hyperparameters were intended to be frozen before the nested evaluation.

Sources: [`residual_screening_results.csv`](notebooks/outputs/experiments/residual_screening_results.csv),
[`01_E4_Diagnostics.ipynb`](notebooks/01_E4_Diagnostics.ipynb), and
[`02_Residual_Experiments.ipynb`](notebooks/02_Residual_Experiments.ipynb).

## 18. Nested E4 Residual Benchmark

**Method:** Evaluate a classical RBF kernel-ridge residual learner with nested patient-level
splits: inner out-of-fold predictions for outer-training patients train the residual learner;
untouched outer-test patients evaluate it. The saved benchmark has seven seeds, five outer folds,
and 189 patients.

| Model | Accuracy | Macro-F1 | Log loss |
|---|---:|---:|---:|
| E4 | **72.68%** | **0.677** | 0.700 |
| E4 + RBF residual | 72.07% | 0.670 | **0.695** |

- Paired patient-bootstrap change for the residual model vs E4: accuracy **−0.528 pp**
  (95% CI **[−2.116, +1.058]**); macro-F1 **−0.733 pp** (95% CI
  **[−2.853, +1.102]**).
- Correction accounting: **1** E4 error recovered, **2** new errors introduced; net **one fewer
  correct patient out of 189** after pooling seed predictions.
- Log loss is slightly lower, but accuracy and macro-F1 point estimates are lower and intervals
  include zero.
- **Important scope:** Notebook 03's nested benchmark evaluates the original E4 and the
  **classical RBF residual only**. A later direct notebook,
  `03b_Final_Benchmark_Quantum_Residual.ipynb`, does run a nested quantum-residual benchmark, but
  against its own lower-scoring "E4-equivalent" reconstruction. Its result and the unresolved
  baseline mismatch are documented separately in §20; it is not a verified quantum-residual
  result on the exact E4 baseline shown here.
- **Verdict:** The tested RBF residual does not improve classification over E4. Do not describe
  it as a quantum gain.

Sources: [`nested_fold_metrics.csv`](notebooks/outputs/final_results/nested_fold_metrics.csv),
[`nested_patient_predictions.csv`](notebooks/outputs/final_results/nested_patient_predictions.csv),
and [`03_Final_Benchmark.ipynb`](notebooks/03_Final_Benchmark.ipynb).

## 19. Q-PDL — Distributional Features vs. Mean-Pooled Features

**Method:** The direct-child notebook `Q-PDL_01_Distributional_Features.ipynb` compares a
mean-pooled image representation, distributional cell-embedding features, and their combination
under five-fold patient-level cross-validation. This is the classical Phase 1 representation
screen; it does not evaluate a quantum distribution kernel.

| Representation | Accuracy | Balanced accuracy | Macro-F1 | Weighted-F1 | Macro precision | Macro recall |
|---|---:|---:|---:|---:|---:|---:|
| Mean-pooled only | 66.14% | 0.608 | 0.615 | 0.656 | 0.637 | 0.608 |
| Distributional only | 58.73% | 0.522 | 0.513 | 0.579 | 0.506 | 0.522 |
| Combined (mean + distributional) | 62.43% | 0.565 | 0.560 | 0.616 | 0.562 | 0.565 |

- Mean-pooled features are best overall. Distributional-only and combined representations both
  reduce macro-F1 relative to mean pooling.
- Per-class F1 (mean-pooled / distributional-only / combined): control
  **0.43 / 0.41 / 0.39**; CBFB_MYH11 **0.52 / 0.55 / 0.58**; NPM1
  **0.65 / 0.47 / 0.57**; RUNX1_RUNX1T1 **0.52 / 0.18 / 0.30**; PML_RARA
  **0.95 / 0.96 / 0.97**. Some individual classes improve with the new features, but
  performance on NPM1 and RUNX1_RUNX1T1 declines versus mean pooling.
- The full-cohort permutation-importance check ranked `mean_pca_0` first (mean importance
  0.0743, SD 0.0131); none of the top 15 features were new distributional features.
- **Verdict:** The representation-level screen does not show a general benefit from the
  distributional features. Under the notebook's staged go/no-go rule, do not proceed directly to
  a quantum distribution kernel without first establishing a useful signal with a classical
  distributional control.

Sources: [Q-PDL notebook](notebooks/Q-PDL_01_Distributional_Features.ipynb),
[`qpdl_phase1_summary.json`](outputs/qpdl/phase1_distributional_features/qpdl_phase1_summary.json),
[`qpdl_representation_comparison.csv`](outputs/qpdl/phase1_distributional_features/qpdl_representation_comparison.csv),
and [`qpdl_feature_importance.csv`](outputs/qpdl/phase1_distributional_features/qpdl_feature_importance.csv).

## 20. Q-REPAIR Phase 3b — Nested Quantum Residual Benchmark

**Method:** `03b_Final_Benchmark_Quantum_Residual.ipynb` compares an E4-equivalent model, that
model plus a classical RBF residual, and that model plus a six-qubit angle-encoded quantum
fidelity-kernel residual. It uses seven seeds, five outer folds, patient-level paired bootstrap
comparisons, and nested inner-OOF residual training.

**Mean ± SD across folds and seeds:**

| Model | Accuracy | Macro-F1 |
|---|---:|---:|
| E4-equivalent reconstruction | 56.85% ± 7.88 pp | 0.4334 ± 0.0974 |
| E4-equivalent + RBF residual | 57.15% ± 7.10 pp | 0.4299 ± 0.0894 |
| E4-equivalent + quantum residual | 56.33% ± 7.78 pp | 0.4321 ± 0.0937 |

**Paired patient-bootstrap changes (percentage points; interval includes zero in every case):**

| Comparison | Accuracy delta (95% CI) | Macro-F1 delta (95% CI) |
|---|---:|---:|
| RBF residual − E4-equivalent | +0.569 [-2.646, +3.704] | +0.511 [-3.795, +4.686] |
| Quantum residual − E4-equivalent | -1.053 [-5.291, +2.646] | +0.372 [-4.830, +5.488] |
| Quantum residual − RBF residual | -1.621 [-6.349, +3.175] | -0.139 [-6.073, +6.148] |

The quantum residual recovered 7 baseline errors but introduced 9 new errors (net **2 fewer
correct patients** among 189). The RBF residual recovered 5 and introduced 4 (net **1 more
correct**). Neither strict confidence-interval comparison reports a quantum beat over the
E4-equivalent model or over RBF.

- **Verdict:** This run does not support a quantum residual-correction advantage. Its point
  estimates do not show a reliable improvement over the E4-equivalent reconstruction or the RBF
  residual.
- **Baseline comparability warning:** The E4-equivalent baseline in this notebook averages
  56.85% accuracy / 0.4334 macro-F1, far below the separately reported original-E4 nested
  benchmark in §18 (72.68% / 0.677). Despite the notebook's shared split/training-protocol
  description, the baseline metrics do not reproduce the §18 E4 result. Treat §20 as a
  separate reconstructed-baseline experiment until this discrepancy is resolved; do not combine
  its means with §18 or describe it as a confirmed comparison on the exact original E4.

Sources: [Q-REPAIR Phase 3b notebook](notebooks/03b_Final_Benchmark_Quantum_Residual.ipynb),
[`phase3b_final_summary.json`](outputs/qrepair/phase3b_quantum_residual_final/phase3b_final_summary.json),
[`paired_bootstrap_results.json`](outputs/qrepair/phase3b_quantum_residual_final/paired_bootstrap_results.json),
[`quantum_vs_rbf_bootstrap.json`](outputs/qrepair/phase3b_quantum_residual_final/quantum_vs_rbf_bootstrap.json),
[`error_accounting.json`](outputs/qrepair/phase3b_quantum_residual_final/error_accounting.json),
[`summary_table.csv`](outputs/qrepair/phase3b_quantum_residual_final/summary_table.csv),
and [`training_budget.csv`](outputs/qrepair/phase3b_quantum_residual_final/training_budget.csv).

## Overall Summary

- **Best within-project result:** real-scale PQFA and ANGA add roughly **0.016–0.018 macro-F1**
  over the saved NoQ real-fusion result.
- **Latest E4 ablation:** E4-A (no pre-projection normalization) improves both-modality accuracy
  and macro-F1 by about **1.4–1.6 pp** over the original E4 in the paired bootstrap.
- **Residual-learning result:** the original nested E4 benchmark found no significant benefit
  from the RBF residual. A separate nested Q-REPAIR run found no significant quantum residual
  benefit against its reconstructed E4-equivalent baseline or the RBF residual; its baseline
  does not reproduce the original E4 metrics and requires reconciliation.
- **Q-PDL representation result:** distributional-only and combined features underperform
  mean-pooled features overall; no quantum distribution-kernel result is available from the
  direct notebook.
- **PQFA-vs-E4 matched-rigor comparison:** statistical tie; no demonstrated beat.
- **Classical controls:** outperform the quantum-augmented calibration model on accuracy in
  every condition; classical fusion also beats the tested QCMM, QCMFM, and QEMFN quantum
  replacements.
- **Inconclusive runs:** DPL, mmQFL, and both gated-MoE runs should not be treated as reliable
  method verdicts; gated-MoE image-only performance is especially clearly broken.
- **Scope:** Results from the nested CAMP-Q and Role-vs-Expressivity notebook series are
  intentionally not included in this document.
