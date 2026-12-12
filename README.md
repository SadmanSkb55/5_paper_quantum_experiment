# CAMP-Q — Quantum/Hybrid Multimodal Fusion for AML Subtype Classification

Exploration of quantum and hybrid-classical fusion/augmentation methods on a 5-class AML
(acute myeloid leukemia) subtype classification task, fusing bone-marrow cell imaging
(ResNet18 embeddings) with clinical/blood-count features. Each notebook re-implements the core
idea of one published paper, tests it against our own fusion pipeline, and reports a controlled
comparison against a matched classical/no-augmentation baseline.

Full results write-up: `reports/CAMP-Q_Quantum_Exploration_Results_Summary.md`

## Notebooks

| Notebook | What it does |
|---|---|
| `AML_5Class_PQFA_Quantum_Augmentation.ipynb` | Augments a classical fused image+clinical vector with K parallel shallow quantum circuits, compared against no-augmentation and a width-matched classical MLP baseline |
| `AML_5Class_QCMM_BitwiseFusion.ipynb` | Replaces late fusion with a trainable bit-wise quantum evidence-fusion gate, compared against two alternative entanglement topologies and plain classical concatenation |
| `AML_5Class_GMML_GradientModulation.ipynb` | Applies tanh-based per-modality gradient modulation plus a parameter-drift constraint to counter image/clinical modality imbalance during training |
| `AML_5Class_ANGA_AnchorAlignment.ipynb` | Trains a random-modality-dropout fusion model and aligns single-modality gradients toward a complete-modality anchor gradient to stabilize learning |
| `AML_5Class_QEMFN_KernelAttention.ipynb` | Fuses modalities via a quantum state-overlap (swap-test) attention mechanism, compared against classical dot-product attention and plain concatenation |
| `AML_5Class_PQFA_ANGA_on_Exp4.ipynb` | **Priority-0 gap check:** re-runs PQFA and ANGA on the real, high-capacity fusion pipeline (full ResNet18 expert + full clinical expert + tuned late fusion) instead of the squeezed toy representation |
| `AML_5Class_OGM_GE_Fix.ipynb` | Re-tests gradient modulation with the original paper's Gaussian-noise "Generalization Enhancement" term added back in, to check if that was missing from the GMML run |
| `AML_5Class_DPL_DecoupledPrototypes.ipynb` | Non-gradient alternative: missing-case-aware, modality-decomposed class prototypes trained with an ArcFace-style margin loss |
| `AML_5Class_QCMFM_TwoStageFusion.ipynb` | A two-stage entangled quantum fusion circuit (qubit-count and entanglement-stride sweep) run on the richer 16-D fused representation |
| `AML_5Class_mmQFL_NoOpGate.ipynb` | Tests skipping entangling gates for a missing modality (structural no-op) instead of zero-padding it, as a more principled missing-modality mechanism |

## File structure

```
5_paper_push
├── data              # raw dataset (not versioned — see data/ for source)
├── data_cache        # cached ResNet18 embeddings + patient index, built on first notebook run
├── notebooks         # all 10 experiment notebooks (see table above)
├── outputs           # per-notebook results: CSVs + a summary.json for each run
│   ├── anga/ dpl/ gmml/ mmqfl/ ogm_ge_fix/ pqfa/ priority0/ qcmfm/ qcmm/ qemfn/
└── reports
    ├── AML_5Class_Results_Analysis.ipynb   # loads outputs/*, produces the tables/plots below
    └── generated
        ├── tables/            # per-method CSVs copied/reshaped for reporting
        ├── comparison_*.png   # cross-method bar charts (accuracy, macro-F1, etc.)
        ├── gmml_*.png, pqfa_*.png, qcmm_*.png   # method-specific diagnostic plots
        └── consolidated_main_results.csv        # single table, every method, same columns
```

## Getting results

1. Run `AML_5Class_PQFA_Quantum_Augmentation.ipynb` first — it builds `data_cache/` (ResNet18
   embeddings + patient index), which every other notebook reuses.
2. Run the remaining notebooks in any order (see the results summary's recommended run order if
   runtime matters — `mmQFL` and `QEMFN` are the slowest).
3. Each notebook writes its own `outputs/<name>/*.csv` + `*_summary.json` — these are the raw
   per-method numbers.
4. Run `reports/AML_5Class_Results_Analysis.ipynb` to pull every `outputs/*/summary.json` into
   `reports/generated/consolidated_main_results.csv` and the comparison plots.
5. For the narrative verdict on every method (what worked, what didn't, what's still unverified),
   read `reports/CAMP-Q_Quantum_Exploration_Results_Summary.md`.
