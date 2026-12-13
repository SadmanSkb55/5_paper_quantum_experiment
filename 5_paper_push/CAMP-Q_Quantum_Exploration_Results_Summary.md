# CAMP-Q — Quantum/Hybrid Multimodal Fusion Exploration
### Consolidated Results Summary (for team review)

**Dataset:** AML-Cytomorphology_MLL_Helmholtz (189 patients, 5 classes: control, CBFB_MYH11, NPM1,
RUNX1_RUNX1T1, PML_RARA). Image modality = ResNet18 embeddings of bone-marrow cell images;
clinical modality = 14 blood-count/demographic features.

**Scope:** The initial exploration batch tested 9 papers' core ideas (5 "main" + Priority-0
gap-check + 4 "follow-up") against our fusion pipeline across two representation scales. Later
matched-rigor, calibration, and gated-MoE experiments are documented in §7–8.

- **Toy scale** ("4-D squeezed"): 2-D image PCA + 2-D clinical PCA → fed to small quantum circuits
  (2 qubits/modality).
- **Real scale** ("16-D" / "512-D+14-D full"): the actual trained ResNet18 image expert + raw
  clinical features, or a richer 16-D PCA fusion (10-D image + 6-D clinical, 4 qubits).

All numbers below are 5-fold patient-level cross-validated macro-F1 / accuracy, pooled
out-of-fold, unless marked "external reference."

---

## 1. Main 5 runs (toy 4-D scale)

| Method | Best config | Accuracy | Macro-F1 | Verdict |
|---|---|---|---|---|
| **PQFA** (quantum feature augmentation) | K=8 | 0.582 | **0.502** | Beats NoQ (0.464) and MLP-Aug (0.485) — small but real, consistent gain |
| **QCMM** (bit-wise `ccry` fusion) | Circuit-Block | 0.508 | 0.415 | All 3 quantum fusion variants (`ccry`/`block`/`all2all`) **lose to plain classical concat** (0.464) |
| **GMML** (gradient modulation) | Vanilla (no mod.) | 0.593 | 0.512 | Gradient modulation **actively hurts** — GradModOnly=GMML_full=0.472, both worse than doing nothing |
| **ANGA** (anchor gradient alignment) | τ=0.4 | 0.593 | 0.507 | Alignment beats no-alignment (0.457) — real improvement, but costs robustness (see §2) |
| **QEMFN** (quantum kernel attention) | plain concat (no quantum) | 0.587 | 0.481 | Quantum kernel attention **underperforms** plain concat and classical dot-attention |

**At the toy 4-D scale: only PQFA and ANGA showed genuine, reproducible gains. All circuit-based
fusion replacements (QCMM, QEMFN) and gradient-modulation methods (GMML) either matched or lost
to the simplest baseline.**

### ANGA robustness caveat (toy scale)
Alignment improves complete-modality macro-F1 monotonically as τ increases (0.457→0.489→0.493→0.507),
but the **complete-minus-missing degradation gap widens** with higher τ (0.027 baseline →
0.163 at τ=0.4 for image-missing). Alignment helps when both modalities are present; it does
**not** make the model more robust to losing one — if anything, slightly less so.

---

## 2. Priority 0 — closing the "toy space is too small" gap

**Question:** do PQFA/ANGA's gains hold when tested on our *actual, strong* fusion pipeline
(trained image-MLP expert on full 512-D embeddings + HistGradientBoosting on full 14-D clinical,
validation-tuned α late fusion) instead of the squeezed 4-D toy space?

| Method | Accuracy | Macro-F1 | vs. NoQ baseline |
|---|---|---|---|
| **NoQ_RealWeightedFusion** (honest baseline, this run) | 0.704 | 0.636 | — |
| **PQFA_on_16D_fused** | 0.704 | **0.655** | **+0.018 macro-F1** |
| ANGA_NoAlign_real | 0.656 | 0.590 | −0.046 (alignment-less model underperforms) |
| **ANGA_Align_real** | 0.704 | **0.653** | **+0.016 macro-F1**, recovers to match PQFA |

**This is the strongest result of the whole exploration.** Both methods now show real,
consistent gains *specifically on minority classes* (NPM1 F1: 0.45→0.57 for PQFA, →0.55 for ANGA;
RUNX1 F1: 0.44→0.48 for PQFA, →0.58 for ANGA) at a small, acceptable cost to the already-near-perfect
`PML_RARA`/`control` classes.

External references for context:
- Original Exp.4 weighted-α fusion (prior run, different exact split): macro-F1 = 0.548
- PQFA on the 4-D toy space (main run above): macro-F1 = 0.497
- ANGA τ=0.2 on the 4-D toy space (main run above): macro-F1 = 0.493

→ **The same method, same idea, same code pattern — the only thing that changed is giving the
circuit/alignment mechanism a representation with real capacity. That's the headline finding.**

### Missing-modality check at real scale
ANGA_Align's robustness-vs-complete tradeoff persists: clinical_only macro-F1 is *slightly worse*
with alignment (0.512) than without (0.535). **Conclusion: ANGA's benefit is specifically a
complete-modality minority-class fix, not a missing-modality robustness fix — report it that way.**

---

## 3. Follow-up 4 runs — testing fixes/extensions suggested by the above

| Notebook | What it tested | Result | Verdict |
|---|---|---|---|
| **OGM-GE Fix** | Does adding back the Gaussian-noise term from the original OGM paper fix GMML's no-op problem? | No — GradMod_OGM_GE (0.478) ≈ GradModOnly (0.472) ≈ GMML_full (0.472), all still worse than Vanilla (0.512). Noise-scale sweep found no config that beat Vanilla. | **Negative, conclusive.** Gradient modulation is a dead end for this data/architecture — drop this line entirely. |
| **DPL** (decoupled prototypes) | Non-gradient alternative using missing-case-aware prototypes + ArcFace loss | Macro-F1 = 0.12 (near-random; 5-class floor ≈ 0.20) | **Broken, not just weak.** Needs a debug pass (likely the internal case-naming mapping or ArcFace margin/scale miscalibration flagged in the notebook itself) before any real verdict. Do not cite this number. |
| **QCMFM** (two-stage entangled circuit, 16-D input) | Does a richer two-stage ansatz help, now that we know capacity matters (per Priority-0)? | Best quantum config (5 qubits): macro-F1 = 0.393. Plain classical LogisticRegression on the *same* 16-D input: macro-F1 = 0.641. | **Negative, conclusive.** Even with more qubits and the capacity fix from Priority-0, this specific two-stage ansatz is far worse than a linear baseline on the same features. Qubit-count non-monotonicity (5>6>4 qubits) replicates the source paper's "sweet spot" pattern, but the absolute level is bad. |
| **mmQFL No-Op-Gate** | Does skipping entangling gates for missing modalities (vs. zero-padding) improve robustness? | Both circuits collapse to near-random (~0.25 macro-F1). No-Op-Gate's missing-modality degradation (0.14) is actually **worse** than zero-padding's (0.08) — opposite of intended effect. | **Likely broken** (tiny 4-param fusion circuit, only 25 training epochs, near-floor performance suggests the model never learned anything real) — not a trustworthy negative result either way. |

---

## 4. Key takeaways

1. **What actually works:** PQFA (quantum post-fusion augmentation) and ANGA (anchor-gradient
   alignment) — both give real, reproducible macro-F1 gains over the real-pipeline baseline
   (+0.016 to +0.018), concentrated specifically on the hardest minority classes (NPM1, RUNX1,
   CBFB_MYH11).
2. **The core methodological finding:** quantum/alignment augmentation only shows a measurable
   benefit when stacked on top of a representation with real capacity (16-D+ real experts), not
   when tested on a squeezed 4-D toy space. Several methods (QCMFM) that failed badly even *with*
   more capacity suggest it's not capacity alone — circuit/method design still matters a lot.
3. **What doesn't transfer to this data:** gradient modulation (GMML, with or without OGM's noise
   term) consistently hurts rather than helps — a clean, conclusive negative result, worth
   reporting as-is rather than chasing further variants.
4. **Quantum fusion as a *replacement* for classical fusion consistently loses** (QCMM, QEMFN,
   QCMFM all underperform plain classical concat/logistic-regression on the identical input).
   Quantum only helps as an *augmentation* on top of classical fusion (PQFA), never as a
   replacement for it.
5. **ANGA's actual effect is narrower than hoped:** it fixes minority-class performance when both
   modalities are present, but does not improve — and may slightly worsen — missing-modality
   robustness. Don't oversell the robustness angle in the writeup.

## 5. Unresolved / needs debugging before further use

- **DPL**: near-random performance strongly suggests an implementation bug (case-naming mismatch
  between internal `img_missing`/`clin_missing` convention and the external `modality=` argument
  is the most likely culprit, as flagged in the notebook's own markdown).
- **mmQFL**: near-random performance on both circuit variants suggests the fusion circuit/training
  loop never converged — too few epochs, too few trainable parameters (only 4), or a per-sample
  training-loop issue similar in spirit to DPL's.

**Recommendation:** Do not include DPL or mmQFL's numbers in any report as if they were valid
negative results for their respective papers' claims — they need a fix-and-rerun first, or should
be explicitly labeled "inconclusive (implementation issue suspected)."

## 6. Suggested next step (historical)

The original recommendation was to pause new paper exploration and either write up PQFA + ANGA
on the real pipeline or debug DPL and mmQFL. Subsequent matched-rigor, calibration, and gated-MoE
experiments below supersede that recommendation for the current project conclusion.

---

## 7. Later comparisons: matched rigor, calibration, and gated MoE

These later runs extend the earlier exploration. The detailed saved outputs are under
`outputs/rigor_match_pqfa_vs_e4/`, `outputs/rigor_match_v2_k8_ensemble/`,
`outputs/calibration_vs_classical_control/`, `outputs/gated_moe_mask_aware/`, and
`outputs/gated_moe_mask_aware_fixed/`.

### 7.1 RigorMatch PQFA vs E4

The first matched-rigor comparison used seven seeds and five patient-level folds. On the complete
(`both`) condition, the bootstrap point estimate was 76.7% accuracy versus E4's 78.0%; the E4
reference also fell inside the 95% bootstrap interval. E4's reference was inside our interval in
every condition/metric comparison, including image-only and clinical-only accuracy and macro-F1.
There is no statistically supported beat or clean loss in these comparisons: the defensible
description is **statistically indistinguishable from E4 under matched rigor**, not "better than
E4."

### 7.2 RigorMatch v2: K=8 and PQFA+ANGA

The v2 notebook tested both K=8 PQFA and K=8 PQFA+ANGA. For the complete condition, the saved
bootstrap means were 76.7% accuracy / 73.2% macro-F1 for PQFA K=8 and 76.1% / 71.9% for
PQFA+ANGA, versus E4 references of 78.0% / 74.7%. The bootstrap output reports the E4 and best-E4
variant references inside the 95% interval in all 12 comparisons (two models across six
condition/metric rows); neither model beats either reference. Adding ANGA and increasing K did
not improve the matched-rigor result. **Conclusion: no E4 beat; the matched-rigor evidence
supports a statistical tie, and further scaling this architecture family is not currently
justified.**

### 7.3 Calibration against a classical control

The classical control outperformed the quantum-augmented model on accuracy in all three
conditions:

| Condition | Classical accuracy | Quantum accuracy | Classical ECE | Quantum ECE | Quantum better calibrated? |
|---|---:|---:|---:|---:|---|
| Both | 78.3% | 74.6% | 0.045 | 0.051 | No |
| Image-only | 73.0% | 70.4% | 0.070 | 0.048 | No |
| Clinical-only | 66.7% | 65.1% | 0.132 | 0.092 | No |

Although quantum ECE is lower in the two single-modality conditions, its Brier score is worse in
all three conditions, and the saved `quantum_better_calibrated` field is `False` everywhere.
Accordingly, the proposed calibration advantage did not materialize: **the classical control is
the stronger overall model in this comparison.**

### 7.4 Gated MoE: unresolved image-expert failure

The original mask-aware/mask-blind run routed toward the image expert under image-only input
(image gate weight about 0.91 / 0.96), but both image-only models collapsed to 19.0% accuracy and
0.064 macro-F1. This is not a trustworthy performance result: the router responds to the modality
mask, while the image expert's classification output appears unusable.

The fixed follow-up remains broken, with additional evidence of a modality-path issue:

| Router | Both accuracy / macro-F1 | Clinical-only accuracy / macro-F1 | Image-only accuracy / macro-F1 |
|---|---:|---:|---:|
| Mask-aware | 67.7% / 0.590 | 67.7% / 0.590 | 19.0% / 0.064 |
| Mask-blind | 67.2% / 0.592 | 67.2% / 0.592 | 21.7% / 0.111 |

For both routers, the `both` and `clinical_only` metrics are exactly identical and the
complete-minus-clinical-only degradation is exactly zero. Yet the image gate weight rises to
about 0.95 for mask-aware and 0.90 for mask-blind under image-only input, where classification
still collapses. This suggests the routing decision is being made but does not establish that the
image expert contributes a valid signal. A likely failure point is the 8-qubit image expert or
how its output is combined with the clinical expert; this has not been isolated, so the specific
cause remains unconfirmed. **Do not cite these runs as evidence for or against gated MoE. Stop
iterating on this path unless a focused image-expert diagnosis is warranted.**

## 8. Current overall verdict

- **No clean beat over E4 or the classical control was established.**
- **Best defensible comparison claim:** PQFA under matched rigor is statistically
  indistinguishable from E4; the K=8/PQFA+ANGA follow-up does not improve that result.
- **Calibration claim:** not supported. The classical control wins on accuracy in every condition,
  and quantum calibration is not better overall.
- **Gated-MoE claim:** inconclusive because the image-only expert collapses and the fixed run
  produces identical complete/clinical-only results. Do not trust or over-interpret it.
- **Earlier Priority-0 result:** PQFA/ANGA gains on the real-scale pipeline remain a useful
  within-project finding, but they do not amount to a demonstrated win against the mature E4
  reference under matched rigor.

The final write-up should report the real-scale PQFA/ANGA result with its scope, state the
matched-rigor E4 tie plainly, present the classical-control comparison as a negative result, and
exclude the broken gated-MoE runs from performance claims. No new gated-MoE tuning is recommended
without a targeted diagnosis of the image expert and combination head.
