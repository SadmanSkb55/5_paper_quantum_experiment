# Role-vs-Expressivity Study — Series Documentation

## Central hypothesis

A quantum circuit's **role** in a multimodal fusion pipeline predicts classification success and
missing-modality robustness better than its **expressivity** (qubit count, entanglement depth,
ansatz sophistication) does. Two roles are defined and tested identically across every
architecture in this series:

- **FusionReplacement** — the quantum circuit *is* the fusion mechanism and classifier, operating
  directly on the classical-projected feature (analogous in role to this project's earlier QCMM,
  QCMFM, QEMFN — all of which lost to classical baselines).
- **Augmentation** — K parallel quantum branches whose readouts are concatenated with the
  classical feature before a linear head (analogous in role to PQFA — this project's best-
  performing quantum method so far).

Every new architecture built for this series (Notebooks 1–3) is tested in **both** roles, under
**identical data, folds, training protocol, and missing-modality harness**, so role is the only
thing that varies when comparing FusionReplacement vs. Augmentation results for the same circuit
family.

## Folder structure

```
5_paper_push/
├── data_cache/
│   └── resnet18_embeddings.npz          # shared cache, built once by the original PQFA notebook
├── notebook/
│   └── RoleVsExpressivity/
│       ├── RoleVsExpressivity_01_DataReuploading.ipynb
│       ├── RoleVsExpressivity_02_QuantumKAN.ipynb
│       ├── RoleVsExpressivity_03_GateEntanglementSweep.ipynb
│       ├── RoleVsExpressivity_04_RetrofitExpressivityMetrics.ipynb
│       ├── RoleVsExpressivity_05_MissingModalityRobustness.ipynb
│       └── RoleVsExpressivity_06_MetaAnalysis.ipynb
└── outputs/
    └── role_vs_expressivity/
        ├── 01_data_reuploading/
        ├── 02_quantum_kan/
        ├── 03_gate_entanglement_sweep/
        ├── 04_retrofit_expressivity_metrics/
        ├── 05_missing_modality_robustness/
        └── 06_meta_analysis/
```

## What every notebook in the series shares

All six notebooks reuse the exact same conventions already established across this project, so
nothing in the series introduces a new data pipeline, split, or evaluation protocol:

| Shared element | Specification |
|---|---|
| Data | Cached frozen ResNet18 patient embeddings (`resnet18_embeddings.npz`, 189 patients) + 14-D raw clinical features from `metadata_with_data_dictionary.xlsx` |
| Classes | `control, CBFB_MYH11, NPM1, RUNX1_RUNX1T1, PML_RARA` (5-class) |
| Feature pipeline | Per-fold PCA-64 on image embeddings + raw-scaled 14-D clinical, projected via a shared `ClassicalProjection` (64→8 image qubits, 14→4 clinical qubits, tanh, scaled to [−π/2, π/2]) |
| Splits | 5-fold patient-stratified outer CV, `SPLIT_SEED=42`; Notebooks 1–3 use 3 exploratory seeds (42,43,44), Notebook 6's locked comparison uses the full 7-seed list `[42,43,44,123,2024,3407,7777]` |
| Missing-modality harness | `both` / `image_only` / `clinical_only` masked training, equal-frequency rotation per batch; every architecture reports accuracy/macro-F1 under all three conditions |
| Bias-leak-safe masking | Validated in `AML_5Class_GatedMoE_Fixed.ipynb` and re-verified per architecture: an absent modality must produce an exact, deterministic no-op (+1.0 Pauli-Z readout) regardless of any upstream linear-layer bias or trained circuit bias/phase term. Each notebook runs an explicit assertion-based sanity check **before training anything**. |
| Expressivity metric | Meyer-Wallach entanglement entropy (per-qubit average linear entropy of reduced single-qubit density matrices), computed on a noiseless statevector simulation of the trained circuit |
| Training discipline | 100 epochs, patience 25, Adam with separate learning-rate groups for classical (`0.03`) vs. quantum (`0.01`) parameters, class-balanced cross-entropy loss |
| Output format | Every notebook writes a `*_summary.json` with the same schema (`pooled_results`, `robustness_degradation`, `meyer_wallach_entropy...`, `n_patients`, `classes`) so Notebook 6 can load and pool all of them without per-architecture special-casing |

## Per-notebook detail

### 1 — `RoleVsExpressivity_01_DataReuploading.ipynb`
**Built, done.** ADRU-style (Pérez-Salinas et al., 2020) circuits: the same classical feature is
re-encoded via `AngleEmbedding` at every one of `L=3` layers, interleaved with trainable
`(RX,RY,RZ)` rotations and a CNOT ring. Tests both roles. The "expressivity lever" this notebook
isolates is **re-encoding depth** (same linear-in-data angle, repeated).

### 2 — `RoleVsExpressivity_02_QuantumKAN.ipynb`
**Built, done.** Kolmogorov-Arnold-inspired circuits: each qubit's rotation angle is a trainable
*nonlinear* function of its input dimension, `phi(x) = Σ_k w_k·sin(freq_k·x + phase_k)` (3 basis
terms, 2 layers by default), rather than a linear re-encoding. The "expressivity lever" this
notebook isolates is **per-edge nonlinearity** (fewer layers, richer per-qubit function). Required
a KAN-specific fix: because `phi(0)` is not guaranteed to be zero (trained phase terms can make it
nonzero even at zero input), the presence mask must be applied **after** the nonlinearity
(`phi(x) * presence`), not before — verified by its own dedicated sanity check distinct from
Notebook 1's.

### 3 — `RoleVsExpressivity_03_GateEntanglementSweep.ipynb` (not yet built)
Will systematically sweep: qubit count (2–10), gate set (combinations of H/RX/RY/RZ as the
single-qubit layer), entanglement topology (linear chain, ring, all-to-all, CNOT with stride
k=1..3), under both roles. This is the "pure expressivity axis" control — no re-encoding depth
or edge-nonlinearity trick, just raw circuit capacity, to give Notebook 6 a clean baseline of
"expressivity alone, role held constant."

### 4 — `RoleVsExpressivity_04_RetrofitExpressivityMetrics.ipynb` (not yet built)
Goes back through every quantum architecture **already run earlier in this project**
(QCMM, PQFA, QEMFN, QCMFM, Q-REPAIR's quantum residual, mmQFL, the gated-MoE variants) and computes
the same Meyer-Wallach entanglement entropy + effective dimension for each of their trained
circuits, so every one of those 9+ prior results gets a comparable expressivity score it didn't
have before. This is what lets Notebook 6 include the project's *entire* quantum history in one
pooled dataset, not just the three new architectures built for this series.

### 5 — `RoleVsExpressivity_05_MissingModalityRobustness.ipynb` (not yet built)
Pulls the `robustness_degradation` tables from every one of Notebooks 1–4's outputs (new
architectures *and* retrofitted prior ones) into one pooled table, and tests the specific
sub-hypothesis: does **role** (not expressivity) predict the complete-minus-missing macro-F1 gap?
This is where missing-modality stops being "one more reported metric" and becomes a primary,
separately-tested claim of the paper.

### 6 — `RoleVsExpressivity_06_MetaAnalysis.ipynb` (not yet built)
The paper's central result. Pools every architecture × role × fold × seed data point from
Notebooks 1–5 into one dataset with columns `(architecture, role, expressivity_metric,
accuracy, macro_f1, missing_modality_degradation)`, then runs the regression/correlation test:
does a model predicting `outcome ~ role` fit better (lower residual, higher R²) than
`outcome ~ expressivity_metric`, and does a combined model show role dominating once
expressivity is controlled for? Produces the final summary table and figure for the paper.

## Next step after the Role-vs-Expressivity series

Once Notebook 6 delivers a verdict (role dominates, expressivity dominates, or neither
predicts anything cleanly), the natural follow-on is one of:

- **If role dominates (expected, per the project's prior pattern)**: write this up as the
  paper's main contribution — a general design principle for applying quantum circuits to small-N
  multimodal clinical fusion ("augment, don't replace"), with the full 9+ prior architectures and
  3 new ones as corroborating evidence. This closes the project at publication-ready scope without
  needing further new architectures.
- **If expressivity dominates or the picture is mixed**: the natural next notebook would be a
  **role × expressivity interaction study** — e.g., does increasing expressivity help more in the
  Augmentation role than in FusionReplacement, suggesting the two factors interact rather than one
  simply dominating. This would be a 7th notebook, built only if Notebook 6's result calls for it.
- **Either way**, a short `RoleVsExpressivity_07_PaperFigures.ipynb` to produce publication-quality
  plots/tables from Notebook 6's pooled dataset is a reasonable final step before write-up.
