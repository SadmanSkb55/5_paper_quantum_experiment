# CAMP-Q — Quantum/Hybrid Multimodal Fusion for AML Subtype Classification

This project compares quantum and hybrid-classical fusion methods for five-class AML subtype
classification. It combines bone-marrow cell image features (ResNet18 embeddings) with clinical
blood-count/demographic features. Experiments include patient-level cross-validation, missing-
modality tests, calibration checks, and matched comparisons against classical controls and the
published E4 reference.

The consolidated interpretation and current verdicts are in
[CAMP-Q_Quantum_Exploration_Results_Summary.md](CAMP-Q_Quantum_Exploration_Results_Summary.md).

## Experiment notebooks

Run notebooks from the `5_paper_push` directory so their relative data/output paths resolve.

| Notebook | Experiment |
|---|---|
| `notebooks/AML_5Class_PQFA_Quantum_Augmentation.ipynb` | Quantum feature augmentation versus no-augmentation and a width-matched classical MLP |
| `notebooks/AML_5Class_QCMM_BitwiseFusion.ipynb` | Bit-wise quantum evidence-fusion gate versus circuit variants and classical concatenation |
| `notebooks/AML_5Class_GMML_GradientModulation.ipynb` | Gradient modulation and parameter-drift constraint |
| `notebooks/AML_5Class_ANGA_AnchorAlignment.ipynb` | Missing-modality dropout and anchor-gradient alignment |
| `notebooks/AML_5Class_QEMFN_KernelAttention.ipynb` | Quantum state-overlap attention versus classical attention and concatenation |
| `notebooks/AML_5Class_PQFA_ANGA_on_Exp4.ipynb` | Priority-0 check of PQFA/ANGA on the higher-capacity Exp. 4 fusion pipeline |
| `notebooks/AML_5Class_OGM_GE_Fix.ipynb` | GMML follow-up adding the original OGM Gaussian-noise term |
| `notebooks/AML_5Class_DPL_DecoupledPrototypes.ipynb` | Missing-case-aware, modality-decomposed prototypes with ArcFace-style loss |
| `notebooks/AML_5Class_QCMFM_TwoStageFusion.ipynb` | Two-stage entangled quantum fusion with a qubit-count sweep |
| `notebooks/AML_5Class_mmQFL_NoOpGate.ipynb` | Skipping entangling gates for absent modalities versus zero-padding |
| `notebooks/AML_5Class_RigorMatch_PQFA_vs_E4.ipynb` | Matched-rigor PQFA comparison against E4, with bootstrap confidence intervals |
| `notebooks/AML_5Class_Calibration_vs_ClassicalControl.ipynb` | Quantum-augmented model versus classical control on accuracy and calibration |
| `notebooks/AML_5Class_GatedMoE_MaskAwareRouting.ipynb` | Mask-aware versus mask-blind gated mixture-of-experts routing |
| `notebooks/AML_5Class_GatedMoE_Fixed.ipynb` | Follow-up gated-MoE implementation/fix experiment |
| `notebooks/AML_5Class_RigorMatch_v2_K8_Ensemble.ipynb` | K=8 PQFA and PQFA+ANGA matched-rigor E4 comparison |
| `AML_5Class_Compact_E4_Normalization_Ablation_Kaggle.ipynb` | Companion E4 normalization-ablation notebook |

## Generated results

- `data_cache/`: reusable patient index and ResNet18 embeddings, created by the initial feature
  extraction run.
- `outputs/`: per-experiment raw results, summaries, predictions, and diagnostic tables:
  `anga/`, `calibration_vs_classical_control/`, `dpl/`, `gated_moe_mask_aware/`,
  `gated_moe_mask_aware_fixed/`, `gmml/`, `mmqfl/`, `ogm_ge_fix/`, `pqfa/`, `priority0/`,
  `qcmfm/`, `qcmm/`, `qemfn/`, `rigor_match_pqfa_vs_e4/`, and
  `rigor_match_v2_k8_ensemble/`.
- Newer comparison outputs include:

  | Output folder | Generated artifacts |
  |---|---|
  | `outputs/rigor_match_pqfa_vs_e4/` | `rigor_match_summary.json`, pooled seed summaries, optimizer budget, predictions, and `rigor_match_vs_e4_bootstrap.csv` |
  | `outputs/rigor_match_v2_k8_ensemble/` | `v2_summary.json`, pooled seed summaries, optimizer budget, predictions, and `v2_vs_e4_bootstrap.csv` |
  | `outputs/calibration_vs_classical_control/` | Pooled/head-to-head results, predictions, reliability-diagram data, robustness degradation, and `calibration_summary.json` |
  | `outputs/gated_moe_mask_aware/` | Pooled results, predictions, gate-weight summary, robustness degradation, and `gated_moe_summary.json` |
  | `outputs/gated_moe_mask_aware_fixed/` | Fixed-run pooled results, predictions, gate-weight summary, robustness degradation, and `gated_moe_fixed_summary.json` |
- `reports/generated/`: consolidated result CSVs, reshaped tables, cross-method metric plots,
  and method-specific diagnostic plots. The current generated set includes accuracy,
  balanced-accuracy, macro-F1, and weighted-F1 comparisons; GMML sweeps; PQFA missing-modality
  results; and QCMM-versus-Exp. 4 comparisons.
- `reports/AML_5Class_Results_Analysis.ipynb`: analysis notebook for consolidating and plotting
  the experiment outputs.

The final interpretation should distinguish valid negative results from runs flagged as broken or
inconclusive. In particular, do not treat the gated-MoE image-only results as a valid model
comparison until the image expert is repaired and re-evaluated.

## Reproducing the results

1. Start with `notebooks/AML_5Class_PQFA_Quantum_Augmentation.ipynb` to create/cache the image
   embeddings and patient index.
2. Run the experiment notebooks from this directory. The heavier experiments may take longer;
   each notebook writes its tables and JSON summary to its corresponding `outputs/` folder.
3. Run `reports/AML_5Class_Results_Analysis.ipynb` to refresh the consolidated results and plots
   under `reports/generated/`.
4. Review [CAMP-Q_Quantum_Exploration_Results_Summary.md](CAMP-Q_Quantum_Exploration_Results_Summary.md)
   for the evidence, caveats, and current project-wide verdict.
