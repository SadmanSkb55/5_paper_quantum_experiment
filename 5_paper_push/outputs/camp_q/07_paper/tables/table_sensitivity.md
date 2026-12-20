**Sensitivity of the joint-vs-independent effect to controller and simulation settings (Phase 06)**

| setting | kind | joint | loss_delta | ci_lo | ci_hi | p | f1_delta | seeds X wins | n_seeds | CI_excludes_0 | E_better |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DEFAULT (E) | default | E | -0.0016 | -0.0047 | 0.0015 | 0.3168 | -0.0001 | 1 | 3 | False | True |
| DEFAULT (E_la, every 10) | default | E_la | -0.0243 | -0.0548 | 0.0368 | 0.5688 | 0.0007 | 3 | 3 | False | True |
| BETA=0.5 | sensitivity | E | 0.0007 | -0.0010 | 0.0024 | 0.3440 | -0.0006 | 0 | 3 | False | False |
| BETA=2.0 | sensitivity | E | 0.0001 | -0.0056 | 0.0163 | 0.6196 | -0.0051 | 1 | 3 | False | False |
| RHO=0.25 | sensitivity | E | -0.0028 | -0.0054 | 0.0020 | 0.1320 | -0.0002 | 2 | 3 | False | True |
| RHO=1.0 | sensitivity | E | 0.0003 | -0.0021 | 0.0025 | 0.7724 | 0.0048 | 0 | 3 | False | False |
| GAP_FLOOR=0.05 | sensitivity | E | -0.0016 | -0.0047 | 0.0015 | 0.3012 | -0.0003 | 1 | 3 | False | True |
| GAP_FLOOR=0.2 | sensitivity | E | -0.0016 | -0.0047 | 0.0014 | 0.2748 | -0.0008 | 1 | 3 | False | True |
| SHOT_GRID=[20,100,500] | sensitivity | E | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 0 | 3 | False | False |
| SHOT_GRID=[10,50,100,500,1000] | sensitivity | E | 0.0003 | -0.0003 | 0.0011 | 0.3276 | -0.0001 | 0 | 3 | False | False |
| EXPLORATION=thompson | sensitivity | E | 0.0029 | -0.0012 | 0.0079 | 0.1676 | 0.0020 | 1 | 3 | False | False |
| COST_EXPONENT=0.5 | sensitivity | E | -0.0076 | -0.0299 | 0.0266 | 0.7812 | -0.0214 | 1 | 3 | False | True |
| NOISE_MULT=0.5 | sensitivity | E | 0.0005 | -0.0004 | 0.0014 | 0.4436 | 0.0000 | 0 | 3 | False | False |
| NOISE_MULT=2.0 | sensitivity | E | -0.0014 | -0.0080 | 0.0122 | 0.8748 | 0.0054 | 1 | 3 | False | True |
| ALIGNMENT=off | sensitivity | E | -0.0003 | -0.0066 | 0.0061 | 0.9600 | 0.0011 | 1 | 3 | False | True |
| LOOKAHEAD_EVERY=5 | sensitivity | E_la | -0.0341 | -0.0807 | 0.0140 | 0.2252 | 0.0013 | 3 | 3 | False | True |
| LOOKAHEAD_EVERY=20 | sensitivity | E_la | -0.0151 | -0.0413 | 0.0167 | 0.4824 | -0.0173 | 2 | 3 | False | True |
