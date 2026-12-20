# CAMP-Q: Confidence-Aware Joint Modality-Pattern and Shot-Allocation Learning for Missing-Modality Medical Quantum Classification

> **PAPER-READY INPUTS** — generated 2026-12-20 by CAMP-Q_07. Verdict: `NULL_LEANS_D`. Blockers: none

**Authors:** [[TODO:authors]]  |  **Venue/template:** [[TODO:venue]]

## Abstract
[[TODO:abstract_motivation]]
We study a training-time controller for a frozen quantum-augmented multimodal classifier (16-D fused representation, 4-qubit PQFA branches, ANGA anchor-gradient alignment) on 189 patients and 5 classes.
At the real-scale backbone, naive gradient-magnitude pattern selection is unreliable when shots are scarce: it picks the wrong pattern with probability 56% at the lowest shot count falling to 25% at the highest.
We find no measurable benefit of coupling pattern and shot decisions: E - D+ = +0.0008 (95% CI [-0.0016, +0.0028]). B does not beat A, C does not beat A, D does not beat A, B+ does not beat A, D+ does not beat A.
Evaluation uses 7 seeds x 5 patient-disjoint folds, patient-level stratified bootstrap CIs, sensitivity analysis, and parameter-matched classical controls.

## 1. Introduction
[[TODO:intro_prose]]

**Hypotheses.** H1 (uncertainty distortion): at low shot counts the ranking of patterns by naive gradient magnitude is frequently wrong. H2 (joint allocation): a controller choosing (pattern, shots) jointly from one confidence signal beats every combination of {random, adaptive} pattern x {fixed, adaptive} shots run independently at matched shot budget.

**Contributions.** (i) A measurement of shot-noise-induced selection flips at real scale (Fig. 1). (ii) A confidence-aware controller with a noise-weighted Gaussian posterior and joint (pattern, shots) selection (Fig. 2). (iii) A matched-budget comparison with a strongest-independent baseline (D+) and classical controls (Table 3). (iv) An honest, fully-reported confirmatory evaluation outcome: `NULL_LEANS_D`.

## 2. Related work
**Positioning against the nearest prior work**

| axis | nearest prior work | what they do | what CAMP-Q does differently |
|---|---|---|---|
| Adaptive quantum shot allocation | DDS (2025), QUIVER (2026) | allocate shots per parameter/circuit from gradient variance within one fixed training task | allocates shots per modality-pattern choice; decides which of three structurally different training distributions to spend shots on at all |
| Gradient-informed data selection | GRAM-DTI (2026) | classical gradient-based selection of which data to train on next, exact signal | selects a missingness configuration where the selection signal is itself quantum and shot-noisy |
| Missing-modality medical learning | AUM (2026), Resilient Vision-Tabular (2026) | architectural handling (robust fusion, imputation, gating) | architecture held fixed; intervenes only on training-time pattern/shot scheduling (orthogonal, combinable) |
| Quantum multimodal missingness | MMA mechanism (2025) | inference-time quantum mechanism robust to missing modalities | training-time controller; decides how the model got trained, not how it processes a missing input |

[[TODO:related_prose]]

## 3. Method
**Backbone (frozen).** 512-D ResNet18 embeddings -> PCA-10 image + 6-D clinical PCA = 16-D, amplitude-encoded into 4 qubits; K=4 PQFA branches (alternating BasicEntangler / StronglyEntangling, 2 layers) with a linear head; ANGA anchor-gradient alignment (tau=0.2) on non-`both` steps. Reproduction of the prior numbers is Table 1.

**Controller.** Gradient Reliability Estimator sigma_hat(p,s)=c_p/sqrt(s) (calibrated on Phase 02); per-pattern Gaussian posterior over worst-pattern robustness gain with heteroscedastic noise sqrt(floor^2 + (k sigma_hat)^2); UCB (default) or Thompson exploration; joint selection of the pattern and the smallest grid shot count meeting the trust constraint k sigma_hat <= rho x gap. Hyper-parameters: Table in `tables/table_controller_hparams`. The expensive lookahead variant (probe cost charged to the budget) is an ablation.

![Figure 2. CAMP-Q controller and its isolated validation on a synthetic 3-armed bandit.](figures/fig2_controller.png)

*Figure 2. CAMP-Q controller and its isolated validation on a synthetic 3-armed bandit.*


## 4. Experimental setup
Policies (matched total shot budget; one unit = shots for one gradient estimate; aligned steps cost 2x; lookahead probes charged): A random/fixed; B gradient-magnitude/fixed; C random/adaptive; D B+C independent; **B+, D+** same reward posterior as E but independent shot rule (the real opponent); **E** CAMP-Q joint; FIXED rotation; CL_LIN and CL_MLP (parameter-matched, classical). Seeds [42, 43, 44, 123, 2024, 3407, 7777]; budgets x[0.33, 1.0, 3.0]; primary endpoint pooled worst-pattern loss, E - D+, reference budget x1.0, pre-specified before any Phase 06 number existed.

**Frozen backbone reproduction, 5-fold pooled OOF, both-modality (Phase 01)**

| method | accuracy | balanced_accuracy | macro_f1 | weighted_f1 |
|---|---|---|---|---|
| NoQ_RealWeightedFusion | 0.7037 | 0.6347 | 0.6365 | 0.6981 |
| PQFA_on_16D_fused | 0.7037 | 0.6528 | 0.6545 | 0.7048 |
| ANGA_NoAlign_real | 0.6931 | 0.6398 | 0.6392 | 0.6911 |
| ANGA_Align_real | 0.6720 | 0.6085 | 0.6103 | 0.6678 |


## 5. Results
### 5.1 H1 - finite-shot noise distorts naive selection
At the real-scale backbone, naive gradient-magnitude pattern selection is unreliable when shots are scarce: it picks the wrong pattern with probability 56% at the lowest shot count falling to 25% at the highest.

![Figure 1. Gradient error and naive-selection flip rate vs shots.](figures/fig1_h1_flip_rate.png)

*Figure 1. Gradient error and naive-selection flip rate vs shots.*


### 5.2 H2 - joint vs independent allocation (primary)
We find no measurable benefit of coupling pattern and shot decisions: E - D+ = +0.0008 (95% CI [-0.0016, +0.0028]). B does not beat A, C does not beat A, D does not beat A, B+ does not beat A, D+ does not beat A.

Patient-level bootstrap CI [-0.0016, +0.0028]; crossed fold x seed CI [-0.0038, +0.0073]; exact sign-flip p (seeds) 0.7500.

![Figure 3. Primary comparison, per-seed breakdown, and budget regime.](figures/fig3_main_result.png)

*Figure 3. Primary comparison, per-seed breakdown, and budget regime.*


**Comparison matrix at the reference shot budget (means over 5 folds x seeds, Phase 06)**

| method | test_worst_loss | test_worst_f1 | test_worst_ba | test_mean_ece | test_mean_brier | shots_spent | oracle_acc |
|---|---|---|---|---|---|---|---|
| A  random / fixed | 1.1180 | 0.4978 | 0.5123 | 0.1462 | 0.4583 | 30000.0000 | 0.3127 |
| B  grad-mag / fixed | 1.1112 | 0.4934 | 0.5078 | 0.1467 | 0.4602 | 30000.0000 | 0.3373 |
| C  random / adaptive | 1.1291 | 0.4764 | 0.4967 | 0.1515 | 0.4665 | 29996.0000 | 0.2917 |
| D  grad-mag + adaptive (indep.) | 1.1851 | 0.4898 | 0.5075 | 0.1522 | 0.4735 | 29996.2857 | 0.3073 |
| B+ reward-bandit / fixed | 1.1604 | 0.4884 | 0.5075 | 0.1521 | 0.4686 | 30000.0000 | 0.2330 |
| D+ reward-bandit + adaptive (indep.) | 1.1459 | 0.4811 | 0.5003 | 0.1601 | 0.4664 | 29998.2857 | 0.2890 |
| E  CAMP-Q joint | 1.1467 | 0.4802 | 0.4995 | 0.1606 | 0.4664 | 29998.5714 | 0.2840 |
| FIXED rotation / fixed shots | 1.1085 | 0.4915 | 0.5093 | 0.1503 | 0.4591 | 30000.0000 | 0.3127 |
| Classical linear (control) | 1.0782 | 0.5145 | 0.5369 | 0.1499 | 0.4454 | 0.0000 | nan |
| Classical MLP, param-matched (control) | 1.0435 | 0.4983 | 0.5244 | 0.1482 | 0.4435 | 0.0000 | nan |


**Per-seed pooled worst-pattern loss and E - D+ (Phase 06)**

| seed | A | A_f1 | FIXED | FIXED_f1 | D | D_f1 | D+ | D+_f1 | E | E_f1 | CL_LIN | CL_LIN_f1 | CL_MLP | CL_MLP_f1 | E - D+ | E - D+ (F1) | E wins |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 42 | 1.0709 | 0.5565 | 1.0394 | 0.5249 | 1.1562 | 0.5294 | 1.0900 | 0.5584 | 1.0853 | 0.5582 | 1.0564 | 0.5501 | 0.9961 | 0.5629 | -0.0047 | -0.0002 | True |
| 43 | 1.0394 | 0.5295 | 1.0512 | 0.5415 | 1.0972 | 0.5135 | 1.0874 | 0.5144 | 1.0874 | 0.5144 | 1.0563 | 0.5603 | 0.9904 | 0.5603 | 0.0000 | 0.0000 | False |
| 44 | 1.0588 | 0.4943 | 1.0395 | 0.4651 | 1.1452 | 0.5374 | 1.0852 | 0.5399 | 1.0852 | 0.5399 | 1.0122 | 0.5472 | 0.9716 | 0.5147 | 0.0000 | 0.0000 | False |
| 123 | 1.0481 | 0.4845 | 1.0535 | 0.4865 | 1.0814 | 0.4960 | 1.1450 | 0.4501 | 1.1438 | 0.4573 | 1.0111 | 0.5591 | 1.0520 | 0.5498 | -0.0013 | 0.0072 | True |
| 2024 | 1.0775 | 0.5219 | 1.0649 | 0.5696 | 1.1297 | 0.5273 | 1.1571 | 0.4926 | 1.1685 | 0.4940 | 1.0340 | 0.5603 | 0.9425 | 0.5254 | 0.0114 | 0.0014 | False |
| 3407 | 1.0172 | 0.5369 | 0.9996 | 0.5159 | 1.1000 | 0.5311 | 1.0290 | 0.5443 | 1.0268 | 0.5214 | 1.0230 | 0.5659 | 0.9749 | 0.5293 | -0.0022 | -0.0229 | True |
| 7777 | 1.0968 | 0.5472 | 1.0926 | 0.4985 | 1.0957 | 0.5395 | 1.1487 | 0.5201 | 1.1514 | 0.5154 | 1.0423 | 0.5237 | 1.0831 | 0.5198 | 0.0027 | -0.0047 | False |


### 5.3 Does adaptivity on one axis help? (sub-claims) and quantum vs classical
B does not beat A, C does not beat A, D does not beat A, B+ does not beat A, D+ does not beat A. Quantum E vs classical controls (loss delta, negative = quantum better): vs CL_LIN: +0.0733; vs CL_MLP: +0.1054.

![Figure 5. Sub-claims (blue) and controls/secondary comparisons (gray), Holm-adjusted in the table.](figures/fig5_subclaims_controls.png)

*Figure 5. Sub-claims (blue) and controls/secondary comparisons (gray), Holm-adjusted in the table.*


### 5.4 Budget regime
[[TODO:budget_prose]]

### 5.5 Sensitivity and robustness
![Figure 4. Sensitivity of the joint-vs-independent effect.](figures/fig4_sensitivity.png)

*Figure 4. Sensitivity of the joint-vs-independent effect.*

[[TODO:sensitivity_prose]]

### 5.6 What did the controller do?
![Figure 6. Controller decisions and posterior (one seed/fold).](figures/fig6_controller_narrative.png)

*Figure 6. Controller decisions and posterior (one seed/fold).*

Descriptive statistics: {"shots_share": {"both": 0.033, "clinical_only": 0.9, "image_only": 0.067}, "median_shots_by_pattern": {"both": 500.0, "clinical_only": 10.0, "image_only": 500.0}}. [[TODO:narrative_claim]]

### 5.7 Controller ablations and cost
[[TODO:ablation_prose]]

## 6. Architecture is not the lever (supporting evidence)
**Supporting evidence: architecture is not the primary lever (prior project phases)**

| study | setting | result | verdict | source |
|---|---|---|---|---|
| Priority-0: weighted fusion (NoQ) | 16-D fused, 5-fold pooled | macro-F1 0.6365 | classical reference | [from notebook] CAMP-Q_01 fallback table |
| Priority-0: PQFA augmentation | same | macro-F1 0.6545 | small gain (augmentation role) | [from notebook] CAMP-Q_01 |
| Priority-0: ANGA alignment | same | macro-F1 0.6525 (no-align 0.5901) | small gain (training role) | [from notebook] CAMP-Q_01 |
| RigorMatch v2: PQFA K=8 | E4-matched, 5 folds x 7 seeds, both-modality | acc 76.69, macro-F1 73.16 (CI 66.72-79.28) vs E4 78.00 / 74.70 | tie (E4 inside CI) | [from notebook] RigorMatch_v2 |
| RigorMatch v2: PQFA K=8 + ANGA | same | acc 76.11, macro-F1 71.87 (CI 64.94-78.44) | tie (E4 inside CI) | [from notebook] RigorMatch_v2 |
| Q-REPAIR 3b: E4-equivalent alone | nested leak-safe, 5x7 | acc 56.85, macro-F1 43.34 | base model (a reconstruction, NOT the real E4) | [from notebook] Q-REPAIR 03b |
| Q-REPAIR 3b: + classical RBF residual | same | paired d acc +0.57pp CI(-2.65,3.70); d F1 +0.51pp CI(-3.79,4.69); net corrected +1 | no gain | [from notebook] Q-REPAIR 03b |
| Q-REPAIR 3b: + quantum fidelity-kernel residual | 6 qubits, angle encoding | paired d acc -1.05pp CI(-5.29,2.65); d F1 +0.37pp CI(-4.83,5.49); net corrected -2 | no gain; no better than RBF (acc -1.62pp, F1 -0.14pp) | [from notebook] Q-REPAIR 03b |
| QCMM | [[TODO:prior_qcmm_setting]] | [[TODO:prior_qcmm_result]] | [[TODO:prior_qcmm_verdict]] | [placeholder] |
| GMML (gradient modulation) | [[TODO:prior_gmml_setting]] | [[TODO:prior_gmml_result]] | [[TODO:prior_gmml_verdict]] | [placeholder] |
| QEMFN | [[TODO:prior_qemfn_setting]] | [[TODO:prior_qemfn_result]] | [[TODO:prior_qemfn_verdict]] | [placeholder] |
| Q-PDL (distributional features) | [[TODO:prior_qpdl_setting]] | [[TODO:prior_qpdl_result]] | [[TODO:prior_qpdl_verdict]] | [placeholder] |
| RoleVsExpressivity 01-04 (+06 meta-analysis if built) | [[TODO:prior_role_setting]] | [[TODO:prior_role_result]] | [[TODO:prior_role_verdict]] | [placeholder] |
| Calibration vs classical control | [[TODO:prior_calib_setting]] | [[TODO:prior_calib_result]] | [[TODO:prior_calib_verdict]] | [placeholder] |

[[TODO:arch_prose]]

## 7. Limitations
- Shot noise is simulated by injecting Gaussian noise of RMS sigma_hat (calibrated in Phase 02) into exact gradients; no hardware shots were used.
- Single dataset (AML-Cytomorphology, 189 patients, 5 classes); folds partition patients but seeds reuse them, so seed-level uncertainty understates cohort-level uncertainty.
- The oracle used to score pattern-selection accuracy is one-step greedy, not a multi-step optimum.
- E and D+ share the same estimator and calibration; the comparison isolates coupling, not the quality of the estimator.
- The calibration pilot is treated as an offline cost in the headline accounting; the charged-pilot sensitivity is reported separately.
- [[TODO:external_validation]]

## 8. Conclusion
[[TODO:conclusion]]

## Appendix A. Reproducibility
Seeds [42, 43, 44, 123, 2024, 3407, 7777]; all summaries: `01_foundation`..`06_validation` JSON; checkpointed run tables; the controller module `camp_q_controller.py` is auto-generated from the Phase-03 tested classes. Code/data availability: [[TODO:availability]]

## Appendix B. Evidence checklist
**Evaluation checklist resolved against available artifacts**

| item | phase | artifact | available |
|---|---|---|---|
| Macro-F1 / balanced accuracy per pattern, every method | 06 | camp_q_06_main_summary_table.csv | True |
| Worst-pattern loss (primary metric) | 06 | validation_summary.primary | True |
| ECE and Brier | 06 | main_summary_table.csv | True |
| Gradient-estimation error vs shots, by pattern | 02 | gradient_error_summary | True |
| Naive-selection flip rate vs shots (H1) | 02 | flip_rate_summary | True |
| Pattern-selection accuracy vs full-information oracle | 06 | main_summary_table.csv:oracle_acc | True |
| Total shots / circuit evaluations per method | 05/06 | runs csv: shots_spent, param_shift_execs | True |
| Wall-clock incl. controller overhead | 04/06 | overhead_frac, wall_s | True |
| Performance under simulated depolarizing noise (2-3 levels) | 06 | all_runs.csv: noise*_worst_loss | True |
| Performance across total shot budgets (tight vs generous) | 06 | by_budget | True |
| Bootstrap 95% CIs on every headline comparison | 06 | primary / secondary_family | True |
| Per-seed breakdown of the headline E-vs-D comparison | 06 | camp_q_06_per_seed.csv | True |
| Hyper-parameter sensitivity table for controller knobs | 06 | sensitivity.table | True |
| Classical (no-quantum) control with identical masked training | 06 | E_vs_classical_controls | True |
| Fixed-shot quantum baseline | 06 | policy FIXED | True |
| Controller unit tests on a toy bandit | 03 | unit_tests | True |
| Backbone reproduces prior numbers (gate) | 01 | gate_passed | True |
| Controller decision log (what did the controller do?) | 06 | decision_logs_*/log_E_*.csv | True |

