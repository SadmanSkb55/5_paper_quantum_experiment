# CAMP-Q_07 placeholders (33 open) - PAPER-READY INPUTS

Re-run CAMP-Q_07 after the upstream phase completes; data-driven placeholders resolve automatically. Prose placeholders need a human.

- **[[TODO:prior_qcmm_setting]]** - Quantum cross-modal model: final CI-backed result and one-line verdict. Take from its saved summary.
- **[[TODO:prior_qcmm_result]]** - Quantum cross-modal model: final CI-backed result and one-line verdict. Take from its saved summary.
- **[[TODO:prior_qcmm_verdict]]** - Quantum cross-modal model: final CI-backed result and one-line verdict. Take from its saved summary.
- **[[TODO:prior_gmml_setting]]** - Final result and verdict; note it is the closest 'adaptive-but-not-joint' idea to CAMP-Q baselines.
- **[[TODO:prior_gmml_result]]** - Final result and verdict; note it is the closest 'adaptive-but-not-joint' idea to CAMP-Q baselines.
- **[[TODO:prior_gmml_verdict]]** - Final result and verdict; note it is the closest 'adaptive-but-not-joint' idea to CAMP-Q baselines.
- **[[TODO:prior_qemfn_setting]]** - Final result and verdict.
- **[[TODO:prior_qemfn_result]]** - Final result and verdict.
- **[[TODO:prior_qemfn_verdict]]** - Final result and verdict.
- **[[TODO:prior_qpdl_setting]]** - Final result and verdict (the distributional-feature attempt).
- **[[TODO:prior_qpdl_result]]** - Final result and verdict (the distributional-feature attempt).
- **[[TODO:prior_qpdl_verdict]]** - Final result and verdict (the distributional-feature attempt).
- **[[TODO:prior_role_setting]]** - Augmentation-role vs fusion-replacement-role findings; also the optional H1 'flip rate by role' exploration from Phase 02.
- **[[TODO:prior_role_result]]** - Augmentation-role vs fusion-replacement-role findings; also the optional H1 'flip rate by role' exploration from Phase 02.
- **[[TODO:prior_role_verdict]]** - Augmentation-role vs fusion-replacement-role findings; also the optional H1 'flip rate by role' exploration from Phase 02.
- **[[TODO:prior_calib_setting]]** - ECE/Brier of quantum vs classical backbone; supports the 'classical control' sentence in the paper.
- **[[TODO:prior_calib_result]]** - ECE/Brier of quantum vs classical backbone; supports the 'classical control' sentence in the paper.
- **[[TODO:prior_calib_verdict]]** - ECE/Brier of quantum vs classical backbone; supports the 'classical control' sentence in the paper.
- **[[TODO:related_work_verify]]** - Verify every citation in Table 7 (DDS 2025, QUIVER 2026, GRAM-DTI 2026, AUM 2026, Resilient Vision-Tabular 2026, MMA 2025) against the actual papers before submission, and run a fresh literature search for newer overlapping work.
- **[[TODO:headline_claim]]** - Headline claim; depends on Phase 06 verdict.
- **[[TODO:external_validation]]** - Optional PAD-UFES-20 external check: include ONLY if its modalities and missingness structure are genuinely comparable (plan Section 4); otherwise state explicitly that no external validation was done.
- **[[TODO:authors]]** - Author list and affiliations.
- **[[TODO:venue]]** - Target venue and its page/format limits; the draft below is venue-agnostic Markdown.
- **[[TODO:abstract_motivation]]** - Two sentences: why missing modalities matter in clinical AML cytomorphology (blood images + blood counts) and why finite-shot quantum gradient estimates make training-time decisions noisy.
- **[[TODO:intro_prose]]** - Motivation -> gap -> contribution. Cover: missing modalities in clinical practice; quantum circuits as feature augmenters with a finite measurement budget; the interaction question: does knowing a gradient estimate is unreliable change which pattern you should train on? Keep the novelty sentence: Nobody has coupled shot-budget uncertainty to missing-modality-pattern selection as one joint decision; the contribution is the interaction term.
- **[[TODO:related_prose]]** - Short prose around Table 7; add classical missing-modality / modality-dropout literature and quantum multimodal work that the table does not cover.
- **[[TODO:budget_prose]]** - State whether the E-vs-D+ gap is larger under tight budgets (the planned secondary hypothesis); read Figure 3(c) and table by_budget. Say "not supported" if it is not.
- **[[TODO:sensitivity_prose]]** - Name which settings flip the sign or widen the CI; report fragility transparently (plan: honest fragility is still publishable).
- **[[TODO:narrative_claim]]** - Only write a sentence like "the controller allocates more shots to X early" if Figure 6 actually shows it.
- **[[TODO:ablation_prose]]** - UCB vs Thompson; lookahead (E_la) vs bandit; controller overhead fraction (Phase 04/06). If the cheap bandit captures most of the benefit, say so.
- **[[TODO:arch_prose]]** - One paragraph: ~15 variants tried; two small real gains (PQFA, ANGA, both augmentation-role); every attempt to replace classical fusion or to correct residuals tied or failed under matched rigor. This motivates holding architecture fixed.
- **[[TODO:conclusion]]** - Restate the claim at exactly the strength of the verdict: NULL_LEANS_D. Branch guidance from Phase 06: No joint benefit detectable -> honest negative branch: 'adaptivity helps alone (if the sub-claims hold), joint coupling does not add measurably'. Proceed to CAMP-Q_07 with that framing.
- **[[TODO:availability]]** - Repository link, license, and data-use statement for the TCIA AML-Cytomorphology cohort.
