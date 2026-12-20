**Worst-pattern test loss by total shot budget (Phase 06)**

| method | x0.33 | x1 | x3 |
|---|---|---|---|
| A  random / fixed | 1.0970 | 1.1180 | 1.1468 |
| B  grad-mag / fixed | nan | 1.1112 | nan |
| C  random / adaptive | nan | 1.1291 | nan |
| D  grad-mag + adaptive (indep.) | nan | 1.1851 | nan |
| B+ reward-bandit / fixed | nan | 1.1604 | nan |
| D+ reward-bandit + adaptive (indep.) | 1.1485 | 1.1459 | 1.1807 |
| E  CAMP-Q joint | 1.1488 | 1.1467 | 1.1778 |
| FIXED rotation / fixed shots | 1.0992 | 1.1085 | 1.1634 |
| Classical linear (control) | nan | 1.0782 | nan |
| Classical MLP, param-matched (control) | nan | 1.0435 | nan |
