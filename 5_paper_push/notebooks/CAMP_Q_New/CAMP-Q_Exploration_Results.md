# CAMP-Q Exploration: Results and Findings

**Coverage:** This report consolidates the CAMP-Q controller study (Phases 01–07) and the earlier quantum/multimodal architecture explorations. These are separate experiment families with different protocols and must not be pooled into one performance comparison. Detailed run-level data, figures, tables, and logs remain in the linked output folders.

**Dataset for the controller study:** 189 AML-Cytomorphology patients, five classes, patient-disjoint five-fold evaluation. The frozen representation combines 10-D image PCA and 6-D clinical PCA; image embeddings are derived from ResNet18 and the clinical modality uses blood-count/demographic features. The confirmatory study uses seeds 42, 43, 44, 123, 2024, 3407, and 7777.

## Executive findings

1. **Finite-shot uncertainty distorts pattern ranking:** at 10 shots, naive gradient-magnitude selection picks the wrong modality pattern 56% of the time; the flip rate falls to 25% at 500 shots.
2. **The main controller hypothesis was not supported:** jointly selecting a training pattern and shot count (policy E) did not measurably improve worst-pattern test loss over the strongest independent comparator (D+). At the reference budget, `E - D+ = +0.00084`, with a patient-bootstrap 95% CI of `[-0.00156, +0.00281]`.
3. **No individual adaptive subclaim survives the confirmatory comparison:** none of B, C, D, B+, or D+ significantly beat A after Holm adjustment.
4. **Classical controls have lower average worst-pattern loss than E** in the reference-budget comparison. The raw paired intervals favor both classical controls, but the Holm-adjusted comparisons are not significant.
5. **The controller and simulator passed the recorded integration checks.** Shot noise was simulated on exact gradients; no hardware-shot experiment was performed.
6. **Earlier architecture experiments are mixed:** some within-project PQFA/ANGA results were positive, but the matched-rigor comparison did not establish a win over E4. Several quantum fusion replacements lost to classical controls; some near-floor experiments are inconclusive due to suspected implementation/training failures.

## 1. CAMP-Q controller study: phases 01–07

### Phase 01 — Foundation and baseline gate

The frozen-backbone reproduction gate passed. The following are the values in the Phase 01 machine-readable summary (five-fold pooled OOF):

| Method | Accuracy | Balanced accuracy | Macro-F1 | Weighted-F1 |
|---|---:|---:|---:|---:|
| NoQ real weighted fusion | 0.7037 | 0.6347 | 0.6365 | 0.6981 |
| PQFA on 16-D fused representation | 0.7037 | 0.6528 | 0.6545 | 0.7048 |
| ANGA, no alignment | 0.6931 | 0.6398 | 0.6392 | 0.6911 |
| ANGA, alignment | 0.6720 | 0.6085 | 0.6103 | 0.6678 |

The missing-modality stress test also favors no alignment on all three reported conditions:

| Method | Condition | Accuracy | Balanced accuracy | Macro-F1 |
|---|---|---:|---:|---:|
| ANGA, alignment | Both | 0.6718 | 0.6049 | 0.6061 |
| ANGA, alignment | Clinical-only | 0.6137 | 0.5377 | 0.5251 |
| ANGA, alignment | Image-only | 0.5979 | 0.5300 | 0.5314 |
| ANGA, no alignment | Both | 0.6930 | 0.6372 | 0.6361 |
| ANGA, no alignment | Clinical-only | 0.6454 | 0.5789 | 0.5491 |
| ANGA, no alignment | Image-only | 0.6135 | 0.5463 | 0.5435 |

All four reported macro-F1 reproduction checks match their Phase 01 reference values exactly, and `gate_passed` is true. These results do **not** show an ANGA gain in this saved Phase 01 run.

**Important source discrepancy:** the Phase 01 summary and the generated Phase 07 backbone table report aligned ANGA macro-F1 as **0.6103** and no-alignment as **0.6392**. The earlier architecture summary and the generated prior-architecture evidence table contain different ANGA values (including approximately 0.653 and 0.590). Those may refer to another run or a stale aggregation; they are not interchangeable. The discrepancy needs reconciliation before using an ANGA headline claim.

Source: [Phase 01 summary](../../outputs/camp_q/01_foundation/camp_q_01_foundation_summary.json), [OOF results](../../outputs/camp_q/01_foundation/camp_q_01_foundation_results.csv), [missing-modality results](../../outputs/camp_q/01_foundation/camp_q_01_missing_modality_results.csv), [reproduction gate](../../outputs/camp_q/01_foundation/camp_q_01_gate_check.csv).

### Phase 02 — Gradient uncertainty diagnostic (H1)

The diagnostic used 10, 50, 100, and 500 shots, 5,000-shot gradients as the reference, 20 repeats, and a sample of 10 patients. Mean gradient-estimation error falls as shots increase:

| Pattern | 10 shots | 50 shots | 100 shots | 500 shots |
|---|---:|---:|---:|---:|
| Both | 0.6346 | 0.2872 | 0.1999 | 0.0934 |
| Clinical-only | 0.6329 | 0.2852 | 0.2027 | 0.0944 |
| Image-only | 0.6240 | 0.2830 | 0.2070 | 0.0943 |

| Shots | Naive-selection flip rate |
|---:|---:|
| 10 | 0.560 |
| 50 | 0.415 |
| 100 | 0.350 |
| 500 | 0.250 |

The saved one-step ground-truth best-pattern counts were clinical-only: 20, both: 16, image-only: 4. The Phase 02 summary marks H1 as holding. This supports the claim that the noisy selection signal can be unreliable at low shot counts; it does not by itself establish that the proposed controller improves final model performance.

Source: [Phase 02 summary](../../outputs/camp_q/02_diagnostic/camp_q_02_diagnostic_summary.json), [gradient error table](../../outputs/camp_q/02_diagnostic/camp_q_02_gradient_error_summary.csv), [flip-rate table](../../outputs/camp_q/02_diagnostic/camp_q_02_flip_rate_summary.csv), [raw repeats](../../outputs/camp_q/02_diagnostic/camp_q_02_gradient_noise_raw.csv).

### Phase 03 — Controller design

The reliability model used the Phase 02 calibration and shot grid `[10, 50, 100, 500]`. Fitted free slopes of log gradient error versus log shots were approximately `-0.49` for all three patterns; calibrated scale factors `c_p` were 2.031 (both), 2.039 (image-only), and 2.039 (clinical-only). The default exploration form was UCB.

All seven controller unit tests passed: recovery, calibration, allocation monotonicity, precision weighting, miscalibration, amortized lookahead, and overhead. Decision latency in the design test was 0.0253 ms per decision.

On the synthetic bandit, recovery declined as noise increased. UCB recovery at noise scales 0.25, 0.5, 1, and 2 was 1.00, 1.00, 0.96, and 0.79; Thompson recovery was 1.00, 0.84, 0.77, and 0.693. This is a design-stage toy result, not evidence of clinical-task benefit. Cost-exponent sweeps also showed tradeoffs at higher costs; for example, at noise 0.5 recovery was 0.873 with exponent 0.5 and 0.563 with exponent 1.0.

Source: [Phase 03 summary](../../outputs/camp_q/03_controller/camp_q_03_controller_summary.json), [unit-test table](../../outputs/camp_q/07_paper/tables/table_controller_unit_tests.md), [UCB/Thompson sweep](../../outputs/camp_q/03_controller/camp_q_03_ucb_vs_thompson.csv), [cost sweep](../../outputs/camp_q/03_controller/camp_q_03_cost_exponent_sweep.csv).

### Phase 04 — Integration

All eight recorded integration checks passed: simulator/PennyLane agreement, parameter flatten/assignment, shot-noise magnitude, update paths, budget accounting, decision logging, stable training, and controller-overhead measurement. The simulator matched PennyLane within maximum absolute error `3.89e-16`; logged and spent shot budgets matched at 30,000.

The single-seed, single-fold integration run used a 30,000-shot budget. ROT completed 180 steps; E completed 240. Their both-modality macro-F1 values were 0.6621 and 0.6591, respectively. E had worst-pattern macro-F1 0.5477 versus ROT 0.5368; this one-fold pilot is not a confirmatory comparison. E allocated 29,200 shot units to clinical-only, 600 to image-only, and 200 to both. The logged pilot calibration cost was 26,400 shot units and was not charged in this integration run.

Controller overhead was approximately 0.2% for the bandit and 22.85% for lookahead in the integration measurement. The Phase 04 summary reports E bandit decision/step times of about 0.072/36.214 ms and E lookahead times of about 10.506/45.972 ms.

Source: [Phase 04 summary](../../outputs/camp_q/04_integration/camp_q_04_integration_summary.json), [integration results](../../outputs/camp_q/04_integration/camp_q_04_integration_results.csv), [integration checks](../../outputs/camp_q/07_paper/tables/table2_integration_checks.md), [pilot calibration](../../outputs/camp_q/07_paper/tables/table2b_pilot_calibration.md).

### Phase 05 — Baselines and ablations (exploratory)

This was a development run with three seeds, one fold, and three budget multipliers; Phase 06 was planned and run as the confirmatory 7-seed × 5-fold study. Phase 05 reported E versus D+ as exactly zero at the reference budget and pooled across its nine comparisons. Its literal E-versus-D comparison had mean delta `-0.0521` with CI `[-0.1303, +0.0006]`. The saved exploratory summary labelled the overall result `D_LEANS_BETTER_INCONCLUSIVE`.

Phase 05 also recorded loss deltas versus A for the secondary policies: B `-0.0543` (CI `[-0.0808, -0.0195]`), C `+0.0240` (`[-0.0251, +0.0834]`), D `+0.0462` (`[+0.0181, +0.0695]`), B+ `-0.0438` (`[-0.0932, +0.0016]`), and D+ `-0.0031` (`[-0.0448, +0.0382]`). These preliminary estimates are superseded by the larger Phase 06 evaluation and its multiplicity-adjusted tests.

Source: [Phase 05 summary](../../outputs/camp_q/05_baselines/camp_q_05_baselines_summary.json), [paired pooled comparisons](../../outputs/camp_q/05_baselines/camp_q_05_paired_comparisons_pooled.csv), [paired budget comparisons](../../outputs/camp_q/05_baselines/camp_q_05_paired_comparisons_by_budget.csv), [main run table](../../outputs/camp_q/05_baselines/camp_q_05_runs_main.csv).

### Phase 06 — Confirmatory statistical validation (H2)

Phase 06 used seven seeds, five patient-disjoint folds, 189 patients, three shot budgets (`x0.33`, `x1`, `x3`), 5,000 patient-bootstrap replicates, and worst-pattern test loss as the primary endpoint. Negative `E - D+` favors E.

**Primary result at the reference budget:**

| Endpoint | E | D+ | E - D+ | 95% CI |
|---|---:|---:|---:|---:|
| Worst-pattern test loss | 1.10691 | 1.10607 | +0.00084 | [-0.00156, +0.00281] |
| Worst-pattern macro-F1 | 0.48016 | 0.48113 | -0.00097 | [-0.00742, +0.00370] |

The patient-bootstrap p-value for worst-pattern loss was 0.4936; the crossed fold × seed estimate was `+0.00085` (95% CI `[-0.00378, +0.00726]`, p=0.8216). The seed-level sign-flip p-value was 0.75; E had lower loss in three of seven seeds. None of the pre-specified robustness criteria passed. Final verdict: `NULL_LEANS_D`—no measurable benefit from coupling the pattern and shot decisions.

**Reference-budget policy results** (means across seeds and folds):

| Policy | Meaning | Worst loss | Worst macro-F1 | Worst balanced accuracy | ECE | Brier | Shot units |
|---|---|---:|---:|---:|---:|---:|---:|
| A | Random pattern, fixed shots | 1.1180 | 0.4978 | 0.5123 | 0.1462 | 0.4583 | 30,000 |
| B | Gradient magnitude, fixed shots | 1.1112 | 0.4934 | 0.5078 | 0.1467 | 0.4602 | 30,000 |
| C | Random pattern, adaptive shots | 1.1291 | 0.4764 | 0.4967 | 0.1515 | 0.4665 | 29,996 |
| D | Gradient magnitude + adaptive shots, independent | 1.1851 | 0.4898 | 0.5075 | 0.1522 | 0.4735 | 29,996 |
| B+ | Reward-bandit pattern, fixed shots | 1.1604 | 0.4884 | 0.5075 | 0.1521 | 0.4686 | 30,000 |
| D+ | Reward-bandit pattern + adaptive shots, independent | 1.1459 | 0.4811 | 0.5003 | 0.1601 | 0.4664 | 29,998 |
| E | CAMP-Q joint pattern/shot selection | 1.1467 | 0.4802 | 0.4995 | 0.1606 | 0.4664 | 29,999 |
| FIXED | Fixed rotation and fixed shots | 1.1085 | 0.4915 | 0.5093 | 0.1503 | 0.4591 | 30,000 |
| CL_LIN | Classical linear control | 1.0782 | 0.5145 | 0.5369 | 0.1499 | 0.4454 | 0 |
| CL_MLP | Parameter-matched classical MLP | 1.0435 | 0.4983 | 0.5244 | 0.1482 | 0.4435 | 0 |

No individual adaptive subclaim (B, C, D, B+, D+) beat A after Holm adjustment. Raw paired loss comparisons versus A were B `+0.0038` (CI `[-0.0190, +0.0281]`, Holm p=0.8296), C `+0.0267` (`[-0.0078, +0.0615]`, Holm p=0.2440), D `+0.0566` (`[-0.0033, +0.1239]`, Holm p=0.2124), B+ `+0.0472` (`[+0.0072, +0.0761]`, Holm p=0.0704), and D+ `+0.0477` (`[+0.0106, +0.0809]`, Holm p=0.0540). All five Holm-adjusted comparisons were nonsignificant.

E's mean loss was higher than both classical controls: E−CL_LIN `+0.0733` (raw 95% CI `[+0.0184, +0.1077]`) and E−CL_MLP `+0.1054` (`[+0.0144, +0.2625]`). These are unfavorable to E; neither secondary comparison was significant after Holm adjustment. E and D+ were also indistinguishable on worst-pattern balanced accuracy, ECE, Brier score, simulated depolarizing-noise loss, oracle accuracy, and regret; the corresponding paired CIs include zero.

**Budget sensitivity for E versus D+:**

| Budget | E - D+ loss delta | 95% CI | Interpretation |
|---|---:|---:|---|
| x0.33 | +0.00037 | [-0.00094, +0.00178] | No supported difference |
| x1 | +0.00084 | [-0.00156, +0.00281] | No supported difference |
| x3 | -0.00466 | [-0.01092, +0.00308] | Point estimate favors E; CI includes zero |
| x3, pilot cost charged | -0.00342 | [-0.01090, +0.00309] | Point estimate favors E; CI includes zero |

Per-seed primary loss deltas were mixed:

| Seed | E - D+ worst-loss delta | E - D+ worst-F1 delta | Lower E loss? |
|---:|---:|---:|:---:|
| 42 | -0.00473 | -0.00022 | Yes |
| 43 | 0.00000 | 0.00000 | No |
| 44 | 0.00000 | 0.00000 | No |
| 123 | -0.00127 | +0.00721 | Yes |
| 2024 | +0.01138 | +0.00136 | No |
| 3407 | -0.00217 | -0.02293 | Yes |
| 7777 | +0.00267 | -0.00467 | No |

Other E-minus-D+ paired metrics also had intervals containing zero: worst-pattern balanced-accuracy delta `-0.00080` (95% CI `[-0.01194, +0.00810]`), ECE delta `+0.00052` (`[-0.00337, +0.00483]`), Brier delta `+0.00005` (`[-0.00131, +0.00154]`), simulated-noise loss deltas `+0.00087` at noise 0.01 and `+0.00103` at noise 0.1, oracle-accuracy delta `-0.00496` (`[-0.03118, +0.01031]`), and oracle-regret delta `+0.0000069` (`[-0.0000736, +0.0001055]`).

Across the one-at-a-time sensitivity sweep, 53.3% of point estimates favored E, but **0%** had a confidence interval excluding zero in E's favor. Every sensitivity confidence interval included zero:

| Setting | Joint variant | Loss delta vs D+ | 95% CI | p |
|---|---|---:|---:|---:|
| Default | E | -0.0016 | [-0.0047, +0.0015] | 0.3168 |
| Default lookahead, every 10 | E_la | -0.0243 | [-0.0548, +0.0368] | 0.5688 |
| Beta=0.5 | E | +0.0007 | [-0.0010, +0.0024] | 0.3440 |
| Beta=2.0 | E | +0.0001 | [-0.0056, +0.0163] | 0.6196 |
| Rho=0.25 | E | -0.0028 | [-0.0054, +0.0020] | 0.1320 |
| Rho=1.0 | E | +0.0003 | [-0.0021, +0.0025] | 0.7724 |
| Gap floor=0.05 | E | -0.0016 | [-0.0047, +0.0015] | 0.3012 |
| Gap floor=0.2 | E | -0.0016 | [-0.0047, +0.0014] | 0.2748 |
| Shot grid [20,100,500] | E | 0.0000 | [0.0000, 0.0000] | 1.0000 |
| Shot grid [10,50,100,500,1000] | E | +0.0003 | [-0.0003, +0.0011] | 0.3276 |
| Thompson exploration | E | +0.0029 | [-0.0012, +0.0079] | 0.1676 |
| Cost exponent=0.5 | E | -0.0076 | [-0.0299, +0.0266] | 0.7812 |
| Noise multiplier=0.5 | E | +0.0005 | [-0.0004, +0.0014] | 0.4436 |
| Noise multiplier=2.0 | E | -0.0014 | [-0.0080, +0.0122] | 0.8748 |
| Alignment off | E | -0.0003 | [-0.0066, +0.0061] | 0.9600 |
| Lookahead every 5 | E_la | -0.0341 | [-0.0807, +0.0140] | 0.2252 |
| Lookahead every 20 | E_la | -0.0151 | [-0.0413, +0.0167] | 0.4824 |

Source: [Phase 06 summary](../../outputs/camp_q/06_validation/camp_q_06_validation_summary.json), [main policy table](../../outputs/camp_q/06_validation/camp_q_06_main_summary_table.csv), [budget comparisons](../../outputs/camp_q/06_validation/camp_q_06_by_budget.csv), [per-seed results](../../outputs/camp_q/06_validation/camp_q_06_per_seed.csv), [secondary paired metrics](../../outputs/camp_q/06_validation/camp_q_06_secondary_metrics_E_vs_Dplus.csv), [sensitivity table](../../outputs/camp_q/06_validation/camp_q_06_sensitivity_table.csv), [subclaims](../../outputs/camp_q/06_validation/camp_q_06_subclaims.csv), [all runs](../../outputs/camp_q/06_validation/camp_q_06_all_runs.csv), [patient predictions](../../outputs/camp_q/06_validation/camp_q_06_patient_main.csv).

### Phase 07 — Paper inputs and controller narrative

The paper-generation step reports `PAPER-READY INPUTS`, `NULL_LEANS_D`, no blocking errors, and 18/18 evidence-checklist entries available. It still records **33 open prose/data placeholders**; "no blockers" does not mean the manuscript text is complete.

The Figure 6 descriptive decision log is one seed/fold only: shot shares were both 3.3%, clinical-only 90.0%, and image-only 6.7%; median shots were 500 for both, 10 for clinical-only, and 500 for image-only. Treat this as a descriptive example, not a population-wide controller behavior claim.

The generated draft's main claim—that H1 holds but joint allocation has no measurable gain—is consistent with Phase 06. Its prior-architecture table contains placeholders and the ANGA discrepancy described above; fill/reconcile these before using the draft as a final paper.

Source: [Phase 07 summary](../../outputs/camp_q/07_paper/camp_q_07_summary.json), [generated paper draft](../../outputs/camp_q/07_paper/paper_draft.md), [evidence checklist](../../outputs/camp_q/07_paper/tables/table8_evidence_checklist.md), [controller decision logs](../../outputs/camp_q/04_integration/camp_q_04_decision_log_E.csv).

## 2. Earlier quantum/multimodal architecture explorations

The following are historical experiments from the broader exploration; their datasets, folds, representations, and baselines differ from the Phase 01–07 controller study. Do not compare their scores directly with the controller-study results.

| Method / experiment | Reported result | Finding |
|---|---|---|
| Toy-scale PQFA | Best reported macro-F1 0.502 (K=8), versus NoQ 0.464 and MLP-Aug 0.485 | Modest positive augmentation result in that toy setup |
| Toy-scale ANGA | Macro-F1 0.507 at tau=0.4 versus 0.457 without alignment | Better complete-modality score in that run; missing-modality degradation gap widened |
| QCMM quantum fusion | Best quantum macro-F1 0.415 versus classical concat 0.464 | Quantum fusion replacement lost to classical concat |
| GMML gradient modulation | Vanilla 0.512 versus modulation/full-GMML 0.472 | Modulation hurt; OGM-GE follow-up also remained below vanilla (best reported GE scale 0.503) |
| QEMFN quantum kernel attention | Quantum 0.331; classical attention 0.424; concat 0.481 | Concat performed best |
| Priority-0 real-scale PQFA/ANGA | Prior summary reports NoQ 0.636, PQFA 0.655, ANGA aligned 0.653 | Positive within-project result in that run, but ANGA conflicts with the saved Phase 01 result above; reconcile before citing |
| RigorMatch PQFA vs E4 | E4 reference fell inside the 95% intervals across reported conditions/metrics | No demonstrated E4 beat; describe as statistically indistinguishable under that comparison |
| RigorMatch v2 K=8 PQFA / PQFA+ANGA | Complete-condition bootstrap means 0.767/0.732 and 0.761/0.719 accuracy/macro-F1 versus E4 0.780/0.747; E4 inside all 12 reported intervals | No E4 beat; increasing K and adding ANGA did not change the conclusion |
| DPL | Best reported macro-F1 0.119 | Near-floor and suspected implementation/training issue; inconclusive, not a reliable negative method verdict |
| QCMFM two-stage fusion | Best quantum macro-F1 0.393 versus same-input logistic regression 0.641 | Quantum ansatz substantially underperformed its classical reference |
| mmQFL No-Op Gate | Both variants near macro-F1 0.251; NoOpGate was worse than ZeroPad for missing modalities | No demonstrated robustness benefit; near-floor results make the run inconclusive |
| Calibration vs classical control | Classical accuracy 78.3%, 73.0%, 66.7% vs quantum 74.6%, 70.4%, 65.1% for both, image-only, clinical-only | Classical accuracy won in all conditions; quantum was not better calibrated overall |
| Gated MoE, original and fixed | Image-only accuracy 19.0% / 21.7%, macro-F1 0.064 / 0.111; fixed runs also had identical both/clinical-only metrics per router | Broken or unresolved image-expert/modality path; do not make a valid performance claim |
| Nested classical RBF residual benchmark | E4 0.7268 accuracy / 0.677 macro-F1; E4+RBF 0.7207 / 0.670; paired CIs included zero | No classification improvement; final nested benchmark was classical RBF, not a nested quantum-residual test |

The detailed historical report, including additional method-level context and sources, is [CAMP-Q_Quantum_Exploration_Results_Summary.md](../../CAMP-Q_Quantum_Exploration_Results_Summary.md).

## 3. Overall interpretation and limitations

- The strongest new controller-study result is the **H1 diagnostic**, not H2: low-shot gradient noise measurably corrupts pattern ranking, but the tested joint policy did not convert that finding into improved final worst-pattern performance.
- Report the primary result as **no measurable benefit of joint coupling**, not as evidence that all forms of adaptivity are ineffective. The study also does not establish that the classical controls are statistically superior after multiple-comparison correction.
- Earlier PQFA results support further study as an augmentation in their specific evaluation settings; they do not establish superiority over E4 under matched rigor. The ANGA result is especially affected by conflicting saved aggregations.
- Shot noise was modeled by Gaussian perturbations calibrated from Phase 02 and applied to exact quantum gradients. There was no hardware-shot validation.
- This is one 189-patient cohort. Folds partition patients, but seeds reuse the same patients; seed-level variation is not independent cohort replication. The crossed fold × seed analysis is therefore important.
- The oracle is one-step greedy, not a multi-step optimum. E and D+ share the estimator and calibration, so their comparison isolates joint coupling rather than estimator quality.
- Sensitivity analysis is one-at-a-time and uses a subset of seeds; it is not a full factorial search.
- Treat DPL, mmQFL, and gated-MoE results as inconclusive where implementation/training failures are suspected. Do not present them as clean negative replications.

## 4. Result artifact index

All current CAMP-Q controller-study artifacts are under [`outputs/camp_q/`](../../outputs/camp_q/):

- `01_foundation/`: baseline, gate, and missing-modality results.
- `02_diagnostic/`: raw gradient-noise measurements, error/flip-rate summaries, and figure.
- `03_controller/`: controller summary, toy policy matrix, UCB/Thompson and cost sweeps.
- `04_integration/`: integration summary, results, figures, and decision logs.
- `05_baselines/`: run tables, paired comparisons, figures, and main decision logs.
- `06_validation/`: confirmatory summary, paired/bootstrap tables, per-seed and patient-level predictions, sensitivity, budget, and noise analyses.
- `07_paper/`: paper inputs, figures, generated tables, placeholders, and evidence checklist.

Notebook sources: [CAMP-Q 01](CAMP-Q_01_Foundation_Baseline.ipynb), [02](CAMP-Q_02_GradientUncertainty_Diagnostic.ipynb), [03](CAMP-Q_03_Controller_Design.ipynb), [04](CAMP-Q_04_Controller_Integration.ipynb), [05](CAMP-Q_05_Baselines_and_Ablations.ipynb), [06](CAMP-Q_06_Statistical_Validation.ipynb), and [07](CAMP-Q_07_Paper_Figures_and_Tables.ipynb).
