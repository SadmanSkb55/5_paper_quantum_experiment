# AML Multimodal Classification and Quantum Exploration

This repository studies five-class AML subtype classification from bone-marrow cell images and
clinical blood-count/demographic features. The image pipeline uses frozen ResNet18 embeddings;
experiments compare classical fusion, quantum feature augmentation and fusion, missing-modality
training, residual correction, calibration, and training-time allocation strategies.

The cohort has 189 patients and five labels: `control`, `CBFB_MYH11`, `NPM1`,
`RUNX1_RUNX1T1`, and `PML_RARA`. Evaluation protocols vary between studies, so metrics from
different notebooks are not automatically comparable. See each report for the exact split,
seed, and evidence-tier details.

## Start here

| Document | Scope |
|---|---|
| [results.md](results.md) | Consolidated findings from notebooks directly under `notebooks/`, including Q-PDL and Q-REPAIR Phase 3b. It intentionally excludes the nested CAMP-Q and Role-vs-Expressivity series. |
| [CAMP-Q exploration results](notebooks/CAMP_Q_New/CAMP-Q_Exploration_Results.md) | Full results and caveats for the seven-phase CAMP-Q controller study and the earlier architecture experiments it references. |
| [Role-vs-Expressivity results](notebooks/RoleVsExpressivity/RoleVsExpressivity_Exploration_Results.md) | Results from all six Role-vs-Expressivity notebooks, with screen, seeded-CV, and historical evidence kept separate. |
| [CAMP-Q historical exploration summary](CAMP-Q_Quantum_Exploration_Results_Summary.md) | Earlier broad quantum/multimodal exploration and cross-method comparisons. For current CAMP-Q controller conclusions, use the newer report above. |
| [Results analysis notebook](reports/AML_5Class_Results_Analysis.ipynb) | Consolidation and plots for the earlier experiment outputs. |
| [Training loop guide](TRAINING_LOOP_GUIDE.md) | Training and evaluation workflow notes. |

## Current project findings

- **Quantum augmentation is more promising than replacing classical fusion, but no universal
  quantum advantage is established.** Earlier PQFA/ANGA experiments reported within-project
  improvements in some settings. Under matched-rigor comparison, PQFA was statistically
  indistinguishable from the E4 reference rather than a demonstrated win. Tested quantum fusion
  replacements (including QCMM, QCMFM, and QEMFN) underperformed their classical references.
- **E4 normalization:** the no-pre-projection-normalization variant (E4-A) was the strongest
  tested normalization ablation, with paired improvements of about 1.44 percentage points in
  accuracy and 1.58 points in macro-F1 on the both-modality condition.
- **Residual correction:** the original nested E4 benchmark found no significant benefit from
  the classical RBF residual. A separate Q-REPAIR run found no significant quantum residual
  benefit, but its reconstructed E4-equivalent baseline scores substantially below the original
  E4 benchmark; reconcile that baseline before treating the runs as directly comparable.
- **Q-PDL Phase 1:** distributional-only and combined cell-embedding features underperformed
  mean-pooled features overall. The notebook did not test a quantum distribution kernel; its
  staged result does not justify proceeding to one without a stronger classical distributional
  control.
- **CAMP-Q controller:** the low-shot diagnostic supports H1 (naive gradient-magnitude
  selection flips 56% of the time at 10 shots, falling to 25% at 500). The confirmatory study
  found no measurable benefit from jointly choosing modality pattern and shot count over the
  strongest independent comparator (`E - D+ = +0.00084`, patient-bootstrap 95% CI
  `[-0.00156, +0.00281]`). Shot noise was simulated; no hardware-shot validation was run.
- **Role-vs-Expressivity:** in the matched single-fold screen, role predicted performance better
  than Meyer-Wallach entropy alone; augmentation outperformed fusion replacement on mean
  both-modality accuracy and macro-F1. This was exploratory, and augmentation did not show a
  missing-modality robustness advantage in that screen.
- **Treat flagged results cautiously.** DPL, mmQFL, and both gated-MoE image-only evaluations
  have near-floor or suspected implementation/path issues and are inconclusive rather than clean
  negative replications. The saved ANGA summaries also contain conflicting aggregated values;
  consult the linked reports before citing an ANGA result.

## Experiment notebooks

### Directly under `notebooks/`

These are the notebooks summarized in [results.md](results.md), except that details for the
nested CAMP-Q and Role-vs-Expressivity work are reported separately below.

| Notebook | Experiment |
|---|---|
| [Q-PDL Phase 1](notebooks/Q-PDL_01_Distributional_Features.ipynb) | Cell-embedding distributional features versus mean pooling and combined representations |
| [01 E4 Diagnostics](notebooks/01_E4_Diagnostics.ipynb) | E4 out-of-fold diagnostics and residual-intelligence features |
| [02 Residual Experiments](notebooks/02_Residual_Experiments.ipynb) | Exploratory classical and quantum-kernel residual screening |
| [03 Final Benchmark](notebooks/03_Final_Benchmark.ipynb) | Nested patient-level E4 versus classical RBF residual benchmark |
| [03b Quantum Residual Benchmark](notebooks/03b_Final_Benchmark_Quantum_Residual.ipynb) | Nested Q-REPAIR comparison with quantum residual; reconstructed-baseline mismatch is documented |
| [PQFA Quantum Augmentation](notebooks/AML_5Class_PQFA_Quantum_Augmentation.ipynb) | Quantum feature augmentation versus no-quantum and MLP controls |
| [QCMM Bitwise Fusion](notebooks/AML_5Class_QCMM_BitwiseFusion.ipynb) | Bit-wise quantum evidence-fusion gate |
| [GMML Gradient Modulation](notebooks/AML_5Class_GMML_GradientModulation.ipynb) | Gradient modulation and parameter-drift constraint |
| [ANGA Anchor Alignment](notebooks/AML_5Class_ANGA_AnchorAlignment.ipynb) | Missing-modality training and anchor-gradient alignment |
| [QEMFN Kernel Attention](notebooks/AML_5Class_QEMFN_KernelAttention.ipynb) | Quantum state-overlap attention versus classical alternatives |
| [PQFA + ANGA on Exp. 4](notebooks/AML_5Class_PQFA_ANGA_on_Exp4.ipynb) | Higher-capacity real-scale PQFA/ANGA check |
| [OGM-GE Fix](notebooks/AML_5Class_OGM_GE_Fix.ipynb) | Gradient-modulation follow-up with the OGM Gaussian-noise term |
| [DPL Decoupled Prototypes](notebooks/AML_5Class_DPL_DecoupledPrototypes.ipynb) | Missing-case-aware prototypes and ArcFace-style loss |
| [QCMFM Two-Stage Fusion](notebooks/AML_5Class_QCMFM_TwoStageFusion.ipynb) | Two-stage entangled fusion and qubit-count sweep |
| [mmQFL No-Op Gate](notebooks/AML_5Class_mmQFL_NoOpGate.ipynb) | No-op entangling gates versus zero-padding for missing modalities |
| [RigorMatch PQFA vs E4](notebooks/AML_5Class_RigorMatch_PQFA_vs_E4.ipynb) | Matched-rigor PQFA/E4 comparison |
| [Calibration vs Classical Control](notebooks/AML_5Class_Calibration_vs_ClassicalControl.ipynb) | Accuracy and calibration comparison against a classical control |
| [Gated MoE Mask-Aware Routing](notebooks/AML_5Class_GatedMoE_MaskAwareRouting.ipynb) | Mask-aware versus mask-blind mixture-of-experts routing |
| [Gated MoE Fixed Follow-up](notebooks/AML_5Class_GatedMoE_Fixed.ipynb) | Gated-MoE implementation/fix follow-up |
| [RigorMatch v2 K=8](notebooks/AML_5Class_RigorMatch_v2_K8_Ensemble.ipynb) | K=8 PQFA and PQFA+ANGA matched-rigor E4 comparison |
| [Local Compact E4 Nested Export](notebooks/AML_5Class_Local_Compact_E4_Nested_Export.ipynb) | E4 fold/checkpoint export and nested-evaluation support |
| [Local Compact E4 Normalization Ablation](notebooks/AML_5Class_Local_Compact_E4_Normalization_Ablation.ipynb) | E4 normalization variants under matched folds and seeds |

The root-level [compact E4 normalization notebook](AML_5Class_Compact_E4_Normalization_Ablation_Kaggle.ipynb)
is a companion version of the normalization experiment.

### CAMP-Q controller study

The seven notebooks in [`notebooks/CAMP_Q_New/`](notebooks/CAMP_Q_New/) are run in order:

1. [Foundation baseline](notebooks/CAMP_Q_New/CAMP-Q_01_Foundation_Baseline.ipynb)
2. [Gradient uncertainty diagnostic](notebooks/CAMP_Q_New/CAMP-Q_02_GradientUncertainty_Diagnostic.ipynb)
3. [Controller design](notebooks/CAMP_Q_New/CAMP-Q_03_Controller_Design.ipynb)
4. [Controller integration](notebooks/CAMP_Q_New/CAMP-Q_04_Controller_Integration.ipynb)
5. [Baselines and ablations](notebooks/CAMP_Q_New/CAMP-Q_05_Baselines_and_Ablations.ipynb)
6. [Statistical validation](notebooks/CAMP_Q_New/CAMP-Q_06_Statistical_Validation.ipynb)
7. [Paper figures and tables](notebooks/CAMP_Q_New/CAMP-Q_07_Paper_Figures_and_Tables.ipynb)

The shared controller code is [camp_q_controller.py](notebooks/CAMP_Q_New/camp_q_controller.py).
Outputs, decision logs, figures, tables, and paper inputs are in [`outputs/camp_q/`](outputs/camp_q/).

### Role-vs-Expressivity study

The six notebooks in [`notebooks/RoleVsExpressivity/`](notebooks/RoleVsExpressivity/) compare
quantum-circuit **role** (augmentation versus fusion replacement) with a Meyer-Wallach
expressivity proxy:

1. [Data re-uploading](notebooks/RoleVsExpressivity/RoleVsExpressivity_01_DataReuploading.ipynb)
2. [Quantum KAN](notebooks/RoleVsExpressivity/RoleVsExpressivity_02_QuantumKAN.ipynb)
3. [Gate/entanglement sweep](notebooks/RoleVsExpressivity/RoleVsExpressivity_03_GateEntanglementSweep.ipynb)
4. [Retrofit expressivity metrics](notebooks/RoleVsExpressivity/RoleVsExpressivity_04_RetrofitExpressivityMetrics.ipynb)
5. [Missing-modality robustness](notebooks/RoleVsExpressivity/RoleVsExpressivity_05_MissingModalityRobustness.ipynb)
6. [Meta-analysis](notebooks/RoleVsExpressivity/RoleVsExpressivity_06_MetaAnalysis.ipynb)

Outputs are in [`outputs/role_vs_expressivity/`](outputs/role_vs_expressivity/).

## Data and generated artifacts

- [`data/`](data/) — project data and metadata.
- [`data_cache/`](data_cache/) — reusable patient index, ResNet18 embeddings, and cached
  distributional features.
- [`outputs/`](outputs/) — per-experiment summaries, raw runs, predictions, figures, and
  diagnostics. Major folders include `anga/`, `calibration_vs_classical_control/`, `dpl/`,
  `gated_moe_mask_aware/`, `gated_moe_mask_aware_fixed/`, `gmml/`, `mmqfl/`, `ogm_ge_fix/`,
  `pqfa/`, `priority0/`, `qcmfm/`, `qcmm/`, `qemfn/`, `qpdl/`, `qrepair/`,
  `rigor_match_pqfa_vs_e4/`, `rigor_match_v2_k8_ensemble/`, `camp_q/`, and
  `role_vs_expressivity/`.
- [`reports/generated/`](reports/generated/) — consolidated CSVs, comparison plots, and
  method-specific diagnostics.

## Reproducing and interpreting results

1. Work from the repository root (`5_paper_push`) so notebook-relative paths resolve.
2. Confirm required source data and cached embeddings exist before starting a run. The initial
   PQFA notebook can build the shared image-embedding cache when needed.
3. Run only the notebook series needed for the analysis. CAMP-Q and Role-vs-Expressivity have
   explicit phase ordering; their outputs and summaries are kept in separate folders.
4. Refresh the earlier consolidated plots with
   [AML_5Class_Results_Analysis.ipynb](reports/AML_5Class_Results_Analysis.ipynb).
5. Compare results only when representation, data split, seed count, and evaluation protocol
   match. Distinguish exploratory screens from confirmatory nested evaluation.

Do not treat the following as clean, general method verdicts without additional diagnosis:

- DPL, mmQFL, and gated-MoE image-only runs flagged as near-floor or implementation/path issues.
- Retrofitted expressivity measurements, which use diagnostic reconstructions rather than the
  original trained checkpoints.
- Q-REPAIR Phase 3b as a direct reproduction of the original E4 benchmark until its baseline
  discrepancy is resolved.
- CAMP-Q as hardware-validated: its shot noise is simulated and its confirmatory result did not
  show a joint-allocation benefit.
- Role-vs-Expressivity screening maxima as final performance estimates: the broad gate sweep is
  single-seed/single-fold and hypothesis-generating.
