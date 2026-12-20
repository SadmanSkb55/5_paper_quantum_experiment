# CAMP-Q Research Plan
### Confidence-Aware Joint Modality-Pattern and Shot-Allocation Learning for Missing-Modality Medical Quantum Classification

**Status**: pivoting off architecture search. Everything before this document (PQFA, ANGA, QCMM,
GMML, QEMFN, RigorMatch v1/v2, Q-REPAIR, Q-PDL, RoleVsExpressivity 01-04) becomes *supporting
evidence*, not the main contribution. Read this file before writing another line of circuit code.

---

## 0. Why this pivot is correct, said once, plainly

We ran ~15 architecture variants. Two gave small real gains (PQFA, ANGA, both augmentation-role,
both on the real-scale pipeline). Everything else — every attempt to make quantum *replace*
classical fusion, every residual-correction attempt, every distributional-feature attempt —
failed or tied. That is not a wasted project. That is **evidence that architecture is not the
lever**. The original CAMP-Q proposal was never about architecture. It was about a **training
algorithm**: jointly deciding (a) which missing-modality pattern to train on next and (b) how many
quantum shots to spend, under one confidence signal, with a fixed total measurement budget. That
algorithm has never been built. Build it now.

---

## 1. The falsifiable core hypothesis (write this on page 1 of the paper)

> **Finite-shot quantum gradient uncertainty can distort which missing-modality training pattern
> looks most valuable to train on next, and a controller that jointly allocates modality-pattern
> attention and shot budget — using one shared confidence signal — achieves better worst-pattern
> robustness per quantum measurement than allocating either resource independently.**

Two sub-claims, each independently falsifiable:

- **H1 (uncertainty-distortion claim)**: at low shot counts, the *ranking* of which pattern
  (`both` / `image_only` / `clinical_only`) has the largest true gradient/robustness-gain signal
  is frequently wrong when estimated from noisy finite-shot gradients — i.e., naive
  magnitude-based selection picks the wrong pattern often enough to matter.
- **H2 (joint-allocation claim)**: a controller that selects pattern *and* shot count together,
  using an explicit estimate of gradient reliability, beats every combination of
  {random, adaptive}-pattern × {fixed, adaptive}-shots run *independently*, at matched total
  shot budgets.

If H1 is false, the whole premise collapses — say so immediately and pivot (see Fallback Ladder,
Section 7). If H1 holds but H2 fails, you still have a real, publishable negative/boundary result
("uncertainty distorts selection, but joint control doesn't help enough to matter") — which is
itself a contribution, just a smaller one. **Both outcomes are worth finishing the pipeline for.**

---

## 2. Novelty positioning — the zero-gap comparison table

Reviewers reject papers for one of two reasons: (a) it's wrong, or (b) it's not new. Close (b)
explicitly, in the paper's related-work section, with this table. Each row names the nearest
prior work and states **precisely** what differs.

| Axis | Nearest prior work | What they do | What CAMP-Q does differently |
|---|---|---|---|
| Adaptive quantum shot allocation | DDS (2025), QUIVER (2026) | Allocate shots per *parameter* or per *circuit*, based on gradient variance, within a **single fixed training task** | Allocates shots per **modality-pattern choice**, where the thing being decided isn't just "how many shots for this gradient" but "which of three structurally different training distributions to spend shots on at all" |
| Gradient-informed modality/data selection | GRAM-DTI (2026) | Selects *which data* to train on next based on gradient signal, in a **classical**, single-modality-complete setting | Selects which **missingness configuration** (not which classical sample) to train on, where the gradient signal itself is quantum and shot-noisy — GRAM-DTI's selection signal is exact; ours is itself uncertain, which is the whole point |
| Missing-modality medical learning | AUM (2026), Resilient Vision-Tabular (2026) | Handle missing modalities **architecturally** (robust fusion heads, imputation, gating) | CAMP-Q holds architecture fixed (reuses the already-validated real-scale PQFA/ANGA backbone) and intervenes only on **training-time pattern/shot scheduling** — architecturally orthogonal, could be combined with either prior work, not competing with them |
| Quantum multimodal missingness | MMA mechanism (2025) | A quantum **mechanism** (attention/fusion module) that is robust to missing modalities at inference time | CAMP-Q is a **training-time controller**, not an inference-time mechanism — it decides *how the model got trained*, not how it processes a missing-modality input at test time |

**The one-sentence novelty claim**: *nobody has coupled shot-budget uncertainty to
missing-modality-pattern selection as one joint decision* — every prior work picks one axis
(data/pattern selection *or* shot allocation) and treats the other as fixed or irrelevant. CAMP-Q's
contribution is specifically the **interaction term**: does knowing a gradient estimate is
unreliable change which pattern you'd otherwise have picked, and does fixing that change the
model you end up with.

---

## 3. Phase-by-phase plan

Each phase below states: **Design** (what gets built), **Expectancy** (what we expect to find and
why), **Fallback** (what to do if the expected result doesn't materialize), **Exploration**
(optional side-investigations worth a quick look if time allows), **Notebook(s)**, **What to
look at for ideas/code**, **Evaluation** (what specifically gets measured and reported).

---

### Phase: Foundation — rebuild the exact real-scale baseline, cleanly, once

**Design**: One canonical, locked implementation of the real-scale pipeline (full ResNet18
512-D image embeddings → PCA-64, raw 14-D clinical, `ClassicalProjection` 64→8/14→4 qubits,
PQFA-style augmentation on top — reuse the exact architecture from
`AML_5Class_PQFA_ANGA_on_Exp4.ipynb` / `AML_5Class_RigorMatch_PQFA_vs_E4.ipynb`, since that's
already the best-validated backbone in the whole project). This is deliberately **not** a new
architecture search — pick the known-good one and freeze it. Everything downstream (gradient
uncertainty measurement, pattern selection, shot allocation) needs one stable circuit to measure
against; if the circuit itself changes between phases, you can't attribute effects cleanly to the
controller.

**Expectancy**: Reproduces numbers already seen in Priority-0 (≈0.65 macro-F1, both-modality) —
this phase is a sanity re-check, not a new result.

**Fallback**: If the frozen backbone doesn't reproduce prior numbers within noise, **stop** —
something about the re-implementation is wrong, and every later phase's "uncertainty changes
decisions" claim is unfalsifiable on a broken baseline. Fix this before proceeding, no exceptions.

**Exploration**: None needed — this phase should be boring and short. Resist the urge to tweak
the architecture here.

**Notebook**: `CAMP-Q_01_Foundation_Baseline.ipynb`

**Look at**: `AML_5Class_PQFA_ANGA_on_Exp4.ipynb`, `AML_5Class_RigorMatch_PQFA_vs_E4.ipynb`
(classical projection + PQFA augmentation code, training loop, masked-condition rotation),
`priority0_summary.json` (the numbers to match).

**Evaluation**: Accuracy/macro-F1/balanced-accuracy per condition (`both`/`image_only`/
`clinical_only`), compared against the Priority-0 saved numbers within a reasonable CI — this
phase passes/fails on reproduction, nothing else.

---

### Phase: Diagnostic — measure whether finite-shot uncertainty actually distorts pattern selection (H1)

**Design**: For each of the three patterns, at each of several shot counts (e.g.
`{10, 50, 100, 500, 5000(reference)}`), estimate the gradient of the pattern-specific loss with
respect to the quantum circuit parameters, repeated `N` times per shot count to get a
distribution. Compute: (a) estimation error vs. the high-shot reference gradient (reusing the
methodology from the project's **very first** quantum-report notebook — `Gradient error to
ground truth` / `Naive-selection flip rate` tables already exist for exactly this measurement at
the toy scale); (b) the **naive-selection flip rate**: how often does "pick the pattern with the
largest observed gradient norm" choose a different pattern than the true (high-shot) ranking
would, as a function of shot count. This is literally re-running that original diagnostic, but now
at the real-scale PQFA/ANGA-backbone circuit from the Foundation phase, with three *patterns*
being ranked (not three *modality-ablation configs* as in the original toy experiment) — the
closest piece of prior work already done in this project is the single most directly reusable
piece of code you have.

**Expectancy**: Given the original toy-scale result (flip rates of 48-60% at 10 shots, dropping to
0-20% at 500 shots), expect a similar qualitative pattern here: low-shot naive selection is
unreliable, converging to reliable as shots increase. This is the load-bearing result for the
whole paper — if it reproduces at real scale, H1 is supported and everything downstream is
justified.

**Fallback (if flip rate is already low even at low shots)**: H1 is weak or false at this scale.
**Do not force it.** Two honest options: (a) report this as a boundary finding — "uncertainty
matters at toy scale but not at the real-scale backbone's gradient landscape, because X" (still
publishable as a scope-defining negative result, and cheap to write up), or (b) check whether a
*harder* pattern-selection signal (not raw gradient norm, but the robustness-gain estimate from
the Controller phase) is more sensitive to shot noise than raw gradient magnitude is — if so,
pivot the paper's framing from "gradient magnitude is unreliable" to "robustness-gain estimates
are unreliable," which is actually a *more* interesting and specific claim.

**Exploration**: Measure flip rate separately for the Augmentation-role circuit (PQFA-style) vs.
a FusionReplacement-role circuit (reuse Notebook 1/2/3's architectures from RoleVsExpressivity) —
if flip rate differs by role, that's a second finding worth a subsection, connecting this series
back to the RoleVsExpressivity work explicitly.

**Notebook**: `CAMP-Q_02_GradientUncertainty_Diagnostic.ipynb`

**Look at**: the project's original quantum-circuits report (the very first deliverable —
"Gradient error to ground truth" / "Naive-selection flip rate" tables, BasicEntangler vs.
StronglyEntangling ansätze) for the exact measurement methodology; `RoleVsExpressivity_01/02/03`
for the circuit definitions to plug into this diagnostic at real scale.

**Evaluation**: Gradient-error-vs-shots table, flip-rate-vs-shots table, both per pattern and
pooled; a plot of flip rate vs. shot count is the single most important figure in this phase and
probably in the paper's introduction.

---

### Phase: Controller Design — confidence-aware robustness-gain estimation + joint action selection

**Design**: Build the actual CAMP-Q controller, as two coupled pieces:

1. **Gradient Reliability Estimator**: for a candidate pattern `p` and a candidate shot count `s`,
   estimate `sigma_hat(p, s)` — the expected gradient-norm estimation error — either analytically
   (shot noise scales as `1/sqrt(s)` for a fixed circuit, calibrated once per pattern using the
   Diagnostic phase's own measured error-vs-shots curve) or empirically (a small lookup/regression
   fit to the Diagnostic phase's data, reused directly — don't re-derive from scratch, reuse
   Phase: Diagnostic's own output as the calibration data for this estimator).
2. **Robustness-Gain Estimator**: for pattern `p`, estimate the expected improvement to the
   **worst-performing pattern's** validation loss if the next training step is spent on `p` —
   not just "which pattern has the highest loss right now" (that's naive and already known to be
   a weak heuristic in the modality-dropout literature), but an actual expected-improvement
   estimate, e.g. via a short lookahead (one or a few gradient steps on `p`, measure worst-pattern
   val-loss delta) amortized across training, or a simpler UCB/Thompson-sampling-style bandit
   formulation where each pattern is an "arm" and the reward is worst-pattern robustness
   improvement, with the arm's *uncertainty* (from the Reliability Estimator) inflating its
   exploration bonus.

Then: **Joint Action Selection** — at each training step, pick `(pattern, shot_count)` jointly by
maximizing `expected_robustness_gain(p) / cost(s)` subject to `sigma_hat(p, s)` being low enough
to trust the gain estimate — i.e., a pattern with a *promising but uncertain* gain estimate gets
**more shots allocated to it before the controller commits to training on it heavily**, which is
precisely the "coupling" that doesn't exist in any prior independent-selection or
independent-shot-allocation method.

**Expectancy**: A working, well-defined, implementable controller — this phase is about getting
the math and code right, not about a result yet. Expect several design iterations; budget time
for this phase accordingly, it's the intellectual core of the paper.

**Fallback (if the lookahead-based robustness-gain estimate is too expensive/noisy to be
practical)**: Fall back to the simpler bandit formulation (UCB over worst-pattern loss reduction,
with exploration bonus scaled by `sigma_hat`) — it's a legitimate, still-novel simplification, and
far cheaper to compute per step. Document both formulations in the paper; present the lookahead
version as the "full" method and the bandit version as a cheap, practical approximation, and
test whether the cheap version loses much relative to the expensive one (if it doesn't, that's
itself worth reporting — "a simple confidence-weighted bandit captures most of the benefit").

**Exploration**: Try at least two different mathematical forms for the exploration bonus (UCB-style
additive bonus vs. Thompson-sampling posterior-variance-based sampling) and note which one the
Evaluation phase prefers — small thing, cheap to check, adds robustness to the "which exact
formula" worry a reviewer might raise.

**Notebook**: `CAMP-Q_03_Controller_Design.ipynb` (math + unit tests on synthetic/toy data
before wiring into the real pipeline — verify the controller's logic in isolation first, e.g. with
a toy 3-armed-bandit simulation where you *know* the ground-truth reward and can check the
controller recovers it, before trusting it on the real quantum training loop)

**Look at**: any standard multi-armed-bandit/UCB reference implementation for the exploration-bonus
math (this part is *not* quantum-specific and shouldn't be reinvented from scratch — reuse a
well-known formula, e.g. UCB1 or Bayesian UCB, and cite it); the Diagnostic phase's own
error-vs-shots curve as the calibration data for `sigma_hat`.

**Evaluation**: No real-data evaluation yet — this phase's "evaluation" is a unit-test suite:
does the controller recover the correct arm on a synthetic 3-pattern bandit with known rewards and
known noise levels, across a range of noise settings? Do not proceed to the next phase until this
passes.

---

### Phase: Integration — wire the controller into the real-scale training loop

**Design**: Replace the Foundation phase's fixed equal-frequency pattern rotation with the Phase:
Controller's joint action selection, inside the same training loop (same backbone, same
optimizer, same epoch/patience budget) — the controller now decides, at each training step,
which pattern to train on and how many shots to spend estimating that step's quantum gradient
(simulated shot noise added deliberately at the chosen shot count, rather than always using exact
expectation values, so the shot-budget decision actually matters).

**Expectancy**: A trainable, stable system — again, largely an engineering-correctness phase. The
main risk is that the controller's own overhead (extra forward/backward passes for lookahead, or
bandit bookkeeping) makes training materially slower — track this explicitly as "controller
overhead" from the start, since it has to be accounted for in the matched-total-shot-budget
comparisons later.

**Fallback (if controller overhead dominates training time)**: Simplify the robustness-gain
estimate (drop the lookahead, use the bandit-only fallback from Phase: Controller) and re-measure;
if that's still too slow, reduce lookahead frequency (e.g., re-estimate gain every K steps instead
of every step) — document this as a practical efficiency trade-off, not a failure.

**Exploration**: Log every controller decision (pattern chosen, shots allocated, reliability
estimate, gain estimate) across training — this log is valuable later for a qualitative "what did
the controller actually learn to do" figure/table in the paper (e.g., "the controller allocates
more shots to `clinical_only` early in training, when its gradient is noisiest, then shifts
toward `image_only` once `clinical_only`'s reliability stabilizes" — a narrative like this, if
true, is excellent paper material).

**Notebook**: `CAMP-Q_04_Controller_Integration.ipynb`

**Look at**: Foundation phase's training loop as the base to modify; ANGA's anchor-gradient
training loop for an example of a training loop that already does something per-batch
non-trivial (mixed-condition batches, gradient manipulation) as a structural template, since
CAMP-Q's controller has a similar "decide something non-trivial every batch" shape.

**Evaluation**: Training stability (does it converge, same as Foundation phase's baseline did),
controller-decision logs saved for later analysis, wall-clock overhead measured and reported.

---

### Phase: Baselines and Ablations — the comparison matrix that makes the paper bulletproof

**Design**: Implement every row of the comparison matrix below, at matched total quantum-shot
budgets (including pilot measurements, gradient evaluations, and controller overhead counted
*in* the budget, not as free extras):

| Method | Pattern selection | Shot allocation |
|---|---|---|
| A | Random | Fixed |
| B | Adaptive (gradient-magnitude-only, no uncertainty) | Fixed |
| C | Random | Adaptive (uncertainty-based, no pattern coupling) |
| D | Adaptive (B) | Adaptive (C), run independently | 
| **E (CAMP-Q)** | **Adaptive, confidence-aware** | **Jointly optimized with pattern choice** |

Plus required controls: a **classical** model trained with missing-modality masking (no quantum
component at all — directly reuses the Calibration-vs-Classical-Control notebook's classical
backbone) to make sure any "quantum advantage" claim survives a classical comparison; a
**fixed-shot quantum baseline** (every pattern, every step, same shot count, no adaptivity at
all) as the simplest possible reference point.

**Expectancy**: E should beat D (the strongest independent-policy baseline) on worst-pattern
robustness per shot — this is H2, the paper's second core claim. B and C should each beat A
individually (adaptivity on one axis alone should help somewhat), setting up E to show the
*joint* benefit is bigger than either alone.

**Fallback (if E doesn't beat D)**: This is the single most important fallback branch in the whole
project. Per the Go/No-Go table (Section 7 below): if gains disappear, **do not force the
joint-novelty claim.** Report the comparison honestly — "adaptive pattern selection and adaptive
shot allocation each individually improve over random/fixed baselines, but joint optimization does
not measurably improve over running them independently at matched budget" is still a complete,
honest, defensible paper (a boundary/scope-finding result), just with a different headline claim
than hoped. This would not be a failed project — it would directly answer the proposal's own
stated "Most Important Experiment" question, which explicitly anticipates this exact outcome as a
valid result ("If finite-shot uncertainty does not affect selection, reconsider the proposed
algorithmic direction").

**Exploration**: Vary the total shot budget itself (not just which policy spends it) across a
range (e.g., very tight budget vs. generous budget) — the hypothesis that joint allocation matters
*more* under tight budgets (where every shot's allocation decision matters more) and *less* under
generous budgets (where even naive allocation has enough shots to go around) is a nice, clean,
checkable secondary finding that strengthens the paper even if the headline E-vs-D result is
marginal.

**Notebook**: `CAMP-Q_05_Baselines_and_Ablations.ipynb`

**Look at**: `AML_5Class_Calibration_vs_ClassicalControl.ipynb` for the classical-control backbone
and its calibration-metric code (ECE/Brier — reuse directly, this phase needs those metrics too);
`AML_5Class_ANGA_AnchorAlignment.ipynb` and `AML_5Class_GMML_GradientModulation.ipynb` for examples
of "adaptive-but-not-joint" baselines already partially built in this project (GMML's gradient
modulation is architecturally close to a "shot-allocation-adjacent" idea even though it's not
literally about shots — worth reviewing for baseline-design inspiration, not for reuse of its
actual negative result).

**Evaluation**: The full metrics list from the proposal's Section 7, computed for every method in
the matrix: macro-F1 and balanced accuracy per pattern, **worst-pattern loss** (the single most
important number, since the whole framing is about worst-case robustness, not average accuracy),
ECE/Brier calibration, total shots and circuit evaluations consumed, wall-clock runtime,
performance under simulated depolarizing noise at a couple of noise levels (reuse the noise-model
code from `AML_5Class_QCMFM_TwoStageFusion.ipynb`'s noise-robustness section), and
pattern-selection decision accuracy (how often did each adaptive method's chosen pattern match
what a full-information oracle would have chosen, measured retrospectively).

---

### Phase: Validation — statistics, sensitivity, and making sure it survives scrutiny

**Design**: Patient-disjoint 5-fold CV (same split discipline as every other notebook in this
project), multiple seeds (start with 3-5 for this phase's exploratory runs; lock to the project's
standard 7-seed list — `[42,43,44,123,2024,3407,7777]` — for the final numbers reported in the
paper), stratified bootstrap CIs on every headline comparison (reuse the bootstrap helper from
`AML_5Class_RigorMatch_v2_K8_Ensemble.ipynb` / the Q-REPAIR notebooks directly — this code already
exists and is validated). Run a sensitivity analysis over the controller's own hyperparameters
(exploration-bonus weight, lookahead frequency, shot-count grid) to show the result isn't a lucky
single configuration.

**Expectancy**: The Baselines phase's headline comparison (E vs. D) should survive bootstrap CIs
and hold up across at least most of the seeds/sensitivity settings, if H2 is genuinely true and
not a one-seed artifact.

**Fallback (if the effect is real but fragile — e.g., only significant for 4 of 7 seeds, or only
for one hyperparameter setting)**: Report it exactly as that — a real but seed/hyperparameter-
sensitive effect — with the full sensitivity table shown, not hidden. Reviewers respect honest
fragility analysis far more than a cherry-picked single run; this is *more* publishable than it
sounds, provided the Validation section itself is rigorous and transparent about the fragility.

**Exploration**: If time allows, a small theoretical note (even informal) on *why* joint allocation
should help in the cases where it does — e.g., a simple confidence-bound argument bounding when a
pattern's true gain exceeds another's even after accounting for estimation uncertainty — this is
"Level 2: theoretical novelty" from the other AI's framing, and doesn't need to be a full proof,
just a clearly-stated, falsifiable informal argument with its assumptions listed.

**Notebook**: `CAMP-Q_06_Statistical_Validation.ipynb`

**Look at**: `AML_5Class_RigorMatch_v2_K8_Ensemble.ipynb` and the Q-REPAIR `03b` notebook for the
bootstrap-CI and seed-management code to reuse verbatim; `RoleVsExpressivity_06_MetaAnalysis.ipynb`
(once built) for pooled-regression-style sensitivity-analysis code patterns, if useful.

**Evaluation**: Bootstrap CIs on every headline number, a seed-by-seed breakdown table (not just
means), a hyperparameter-sensitivity table/heatmap, and an explicit statement of which findings
are robust vs. fragile.

---

### Phase: Write-Up — the paper itself

**Design**: Structure per Section 2's novelty table and Section 1's two-claim hypothesis
framing. Lead with the Diagnostic phase's flip-rate finding (H1) as motivation, present the
Controller's design as the algorithmic contribution, present the Baselines/Validation phases'
comparison matrix as the empirical core, and explicitly fold in the prior architecture work
(PQFA/ANGA as the backbone; QCMM/GMML/QEMFN/Q-REPAIR/Q-PDL/RoleVsExpressivity as "we first
systematically ruled out architecture as the primary lever" supporting evidence, exactly as the
other AI suggested) as a dedicated short section, not scattered throughout.

**Expectancy**: A complete, internally consistent paper regardless of which fallback branch was
taken in Baselines/Validation — the honesty of the fallback framing is itself part of what makes
this strong.

**Fallback**: None needed at this stage if every prior phase's fallback was followed honestly —
by construction, every branch of the Go/No-Go ladder (Section 7) ends in a paper-shaped result.

**Notebook**: `CAMP-Q_07_Paper_Figures_and_Tables.ipynb`

**Look at**: every `*_summary.json` produced across all prior phases — this notebook's main job
is aggregation and figure generation, not new experiments.

**Evaluation**: N/A — this is the deliverable, not an experiment.

---

## 4. Datasets

- **Primary**: AML-Cytomorphology (TCIA), already fully integrated into this project's pipeline
  (189 patients, 81,214 cell images, blood-cell images + blood-count measurements, 5 classes) —
  no new data work needed, reuse the existing cache (`resnet18_embeddings.npz`) and clinical
  feature table exactly as-is.
- **External validation (only if a genuinely comparable missing-modality task can be established,
  per the other AI's explicit caution)**: PAD-UFES-20 (skin-lesion classification) — **do not**
  treat this as required for the core paper; only pursue it once the primary-dataset results are
  locked, as a generalization check, and only present it if the missingness framing transfers
  cleanly (PAD-UFES-20's modalities and missingness structure need to be checked for genuine
  comparability before claiming this as validation, not just "another dataset that runs").

## 5. What to reuse vs. what's genuinely new

| Reused as-is | New in this series |
|---|---|
| Real-scale `ClassicalProjection` + PQFA augmentation backbone | Gradient Reliability Estimator |
| Masked both/image_only/clinical_only training harness | Robustness-Gain Estimator |
| Bootstrap-CI, calibration (ECE/Brier), patient-disjoint CV code | Joint Action Selection (pattern + shots together) |
| Gradient-error-vs-shots / flip-rate diagnostic methodology (from the project's original quantum report) | The full comparison matrix (A-E) at matched shot budgets |
| Noise-robustness simulation code (from QCMFM) | Sensitivity analysis over controller hyperparameters |

## 6. Evaluation checklist (copy this into the paper's experiments section header)

- [ ] Macro-F1 and balanced accuracy, every pattern, every method in the comparison matrix
- [ ] **Worst-pattern loss** (the primary metric — not average accuracy)
- [ ] ECE and Brier score
- [ ] Gradient-estimation error vs. high-shot reference, by pattern and shot count
- [ ] Naive-selection flip rate vs. shot count (H1's core evidence)
- [ ] Pattern-selection decision accuracy vs. a full-information oracle
- [ ] Total shots and circuit evaluations consumed, per method
- [ ] Wall-clock runtime, including controller overhead
- [ ] Performance under simulated quantum noise, at 2-3 noise levels
- [ ] Performance across a range of total shot budgets (tight vs. generous)
- [ ] Bootstrap 95% CIs on every headline comparison
- [ ] Per-seed breakdown (not just pooled means) for the headline E-vs-D comparison
- [ ] Hyperparameter sensitivity table for the controller's own knobs

## 7. Go/No-Go Fallback Ladder (the whole project's decision tree in one place)

```
Foundation reproduces prior numbers?
├── NO  → fix the re-implementation, do not proceed
└── YES → continue to Diagnostic

Diagnostic: does flip rate show real uncertainty-driven distortion (H1)?
├── NO  → report as a scope-defining negative result (publishable, smaller paper);
│         OR check whether robustness-gain estimates (not raw gradient magnitude)
│         are where the sensitivity actually shows up, and reframe around that instead
└── YES → continue to Controller / Integration / Baselines

Baselines: does joint policy (E) beat best independent policy (D) at matched budget (H2)?
├── NO  → report the honest negative: "adaptivity helps individually, joint coupling doesn't
│         add enough to matter here" — still answers the proposal's own stated question
└── YES → continue to Validation

Validation: does the effect survive bootstrap CIs, multiple seeds, hyperparameter sensitivity?
├── FRAGILE → report fragility transparently with full sensitivity tables — honest fragility
│             is still a publishable, respected result
└── ROBUST  → full positive result — write up as the headline contribution
```

Every leaf of this tree ends in something worth writing up. There is no branch where the project
has "failed" — only branches where the headline claim gets smaller or reframed. That's the
actual strength of this plan: it was designed so that stopping anywhere past the Diagnostic phase
still produces a defensible paper.
