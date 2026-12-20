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
