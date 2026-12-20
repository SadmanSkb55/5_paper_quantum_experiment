**Positioning against the nearest prior work**

| axis | nearest prior work | what they do | what CAMP-Q does differently |
|---|---|---|---|
| Adaptive quantum shot allocation | DDS (2025), QUIVER (2026) | allocate shots per parameter/circuit from gradient variance within one fixed training task | allocates shots per modality-pattern choice; decides which of three structurally different training distributions to spend shots on at all |
| Gradient-informed data selection | GRAM-DTI (2026) | classical gradient-based selection of which data to train on next, exact signal | selects a missingness configuration where the selection signal is itself quantum and shot-noisy |
| Missing-modality medical learning | AUM (2026), Resilient Vision-Tabular (2026) | architectural handling (robust fusion, imputation, gating) | architecture held fixed; intervenes only on training-time pattern/shot scheduling (orthogonal, combinable) |
| Quantum multimodal missingness | MMA mechanism (2025) | inference-time quantum mechanism robust to missing modalities | training-time controller; decides how the model got trained, not how it processes a missing input |
