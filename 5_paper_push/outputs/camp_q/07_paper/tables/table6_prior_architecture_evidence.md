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
