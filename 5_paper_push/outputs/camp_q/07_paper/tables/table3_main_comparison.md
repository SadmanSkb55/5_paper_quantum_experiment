**Comparison matrix at the reference shot budget (means over 5 folds x seeds, Phase 06)**

| method | test_worst_loss | test_worst_f1 | test_worst_ba | test_mean_ece | test_mean_brier | shots_spent | oracle_acc |
|---|---|---|---|---|---|---|---|
| A  random / fixed | 1.1180 | 0.4978 | 0.5123 | 0.1462 | 0.4583 | 30000.0000 | 0.3127 |
| B  grad-mag / fixed | 1.1112 | 0.4934 | 0.5078 | 0.1467 | 0.4602 | 30000.0000 | 0.3373 |
| C  random / adaptive | 1.1291 | 0.4764 | 0.4967 | 0.1515 | 0.4665 | 29996.0000 | 0.2917 |
| D  grad-mag + adaptive (indep.) | 1.1851 | 0.4898 | 0.5075 | 0.1522 | 0.4735 | 29996.2857 | 0.3073 |
| B+ reward-bandit / fixed | 1.1604 | 0.4884 | 0.5075 | 0.1521 | 0.4686 | 30000.0000 | 0.2330 |
| D+ reward-bandit + adaptive (indep.) | 1.1459 | 0.4811 | 0.5003 | 0.1601 | 0.4664 | 29998.2857 | 0.2890 |
| E  CAMP-Q joint | 1.1467 | 0.4802 | 0.4995 | 0.1606 | 0.4664 | 29998.5714 | 0.2840 |
| FIXED rotation / fixed shots | 1.1085 | 0.4915 | 0.5093 | 0.1503 | 0.4591 | 30000.0000 | 0.3127 |
| Classical linear (control) | 1.0782 | 0.5145 | 0.5369 | 0.1499 | 0.4454 | 0.0000 | nan |
| Classical MLP, param-matched (control) | 1.0435 | 0.4983 | 0.5244 | 0.1482 | 0.4435 | 0.0000 | nan |
