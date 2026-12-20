# Training-Loop Implementation Guide

This guide separates the **base loop to modify** from the **non-trivial ANGA loop to reuse as a template**.

## Sources

- Base loop: [`CAMP-Q_01_Foundation_Baseline.ipynb`](notebooks/CAMP_Q_New/CAMP-Q_01_Foundation_Baseline.ipynb)
- Original ANGA loop: [`AML_5Class_ANGA_AnchorAlignment.ipynb`](notebooks/AML_5Class_ANGA_AnchorAlignment.ipynb)
- Phase 01 ANGA/P0 loop: [`CAMP-Q_01_Foundation_Baseline.ipynb`](notebooks/CAMP_Q_New/CAMP-Q_01_Foundation_Baseline.ipynb)

## 1. Phase 01 Base Loop

Phase 01 is the loop to adapt for ordinary methods that operate on a complete batch and do not need custom gradient composition. The clearest example is `train_image_expert`:

```python
model = ImageExpertMLP(in_dim=X_tr.shape[1], n_classes=n_classes)
opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)

Xt = torch.tensor(X_tr, dtype=torch.float32)
yt = torch.tensor(y_tr, dtype=torch.long)

model.train()
for epoch in range(epochs):
    perm = torch.randperm(len(Xt))
    for start in range(0, len(Xt), 16):
        idx = perm[start:start + 16]
        opt.zero_grad()
        logits = model(Xt[idx])
        loss = F.cross_entropy(logits, yt[idx])
        loss.backward()
        opt.step()

model.eval()
return model
```

### Required behavior

1. Instantiate the model and optimizer once, before the epoch loop.
2. Convert NumPy/Pandas inputs to tensors once.
3. Shuffle each epoch deterministically where the seed has been fixed.
4. Slice the training set into batches.
5. Clear gradients, run the forward pass, compute the loss, backpropagate, and call `opt.step()`.
6. Switch to evaluation mode before returning inference-only behavior.

### Where to add a new method

Keep the following structure unchanged unless the method explicitly requires another step:

- Model and parameter initialization
- Epoch and batch arrangement
- `zero_grad()`
- Loss definition
- `backward()`
- Optimizer step
- Seed handling
- Evaluation-mode transition

Replace or insert logic inside the batch body. For example, add modality masks, a second loss, gradient manipulation, or controller decisions after the batch tensors are selected but before `opt.step()`.

### Default hyperparameters

The Phase 01 image-expert loop uses 60 epochs, learning rate `1e-3`, batch size 16, Adam weight decay `1e-4`, and seed `SEED`. These values are baselines, not a guarantee that they are appropriate for a new method.

## 2. ANGA Anchor-Gradient Loop

ANGA is the template for a batch that contains multiple modality conditions and requires separate gradient decisions.

The full structure is:

```text
For each epoch:
    Shuffle the training indices
    For each batch:
        1. Apply the 50/25/25 random-modality mask
        2. Split the batch into complete and non-complete samples
        3. If alignment cannot be applied, use the normal one-loss backward
        4. Compute the complete/both-modalities anchor gradient g_A
        5. Compute the missing-modality gradient g_M
        6. Align g_M toward g_A using tau
        7. Combine g_A and g_M_aligned
        8. Assign the combined gradient to model parameters
        9. Call opt.step()
```

## 3. Random-Modality Batch Construction

Before ANGA logic runs, every sample receives one of three conditions:

| Tag | Modality action | Phase 01 probability |
|---|---|---:|
| `both` | Keep both image and clinical inputs | 50% |
| `image_only` | Set clinical input to zero | 25% |
| `clinical_only` | Set image input to zero | 25% |

The implementation clones the batch tensors before applying masks so that the original tensors are not changed:

```python
tags = np.where(r < p_both, "both",
        np.where(r < p_both + p_img_only, "image_only", "clinical_only"))

x_img_out, x_clin_out = x_img.clone(), x_clin.clone()
for i, tag in enumerate(tags):
    if tag == "image_only":
        x_clin_out[i] = 0.0
    elif tag == "clinical_only":
        x_img_out[i] = 0.0
```

The model should receive zeroed, not removed, modalities. This preserves batch shape and lets the same model and forward path handle complete and missing-modality cases.

## 4. Anchor and Non-Anchor Gradient Split

The batch is partitioned using boolean masks:

```python
anchor_mask = (tags == "both")
nonanchor_mask = ~anchor_mask
```

Only `both` samples participate in `g_A`. Image-only and clinical-only samples participate in `g_M`. The two forward passes must be separate because each loss must produce a different gradient.

### Normal fallback

Use the ordinary Phase 01-style update when any of these is true:

- Anchor alignment is disabled.
- The batch contains no complete/anchor samples.
- The batch contains no non-anchor/missing-modality samples.

The fallback does not manually combine gradients:

```python
opt.zero_grad()
loss = F.cross_entropy(model(x_img_m, x_clin_m), yb)
loss.backward()
opt.step()
continue
```

This fallback is important because a batch could otherwise split to zero or fail to include one of the gradients.

## 5. Computing `g_A`

For the complete-modality subset:

```python
opt.zero_grad()
logits_a = model(x_img_m[anchor_mask], x_clin_m[anchor_mask])
loss_a = F.cross_entropy(logits_a, yb[anchor_mask])
loss_a.backward(retain_graph=False)
g_A = flatten_grads(all_params).clone()
```

Key details:

- Call `zero_grad()` immediately before the forward/backward pass.
- Backpropagate only the anchor subset.
- Flatten all participating parameter gradients into one vector.
- Clone the flattened vector before the next backward pass overwrites `.grad`.

The anchor gradient represents the optimization direction preferred by complete-modality samples.

## 6. Computing `g_M`

For the missing-modality subset:

```python
opt.zero_grad()
logits_m = model(x_img_m[nonanchor_mask], x_clin_m[nonanchor_mask])
loss_m = F.cross_entropy(logits_m, yb[nonanchor_mask])
loss_m.backward(retain_graph=False)
g_M = flatten_grads(all_params).clone()
```

Key details:

- The missing-modality gradient is derived independently of `g_A`.
- It is cloned to prevent later mutation.
- It should never be added directly to `g_A` before alignment.

## 7. Gradient Alignment Function

ANGA computes cosine similarity first:

```python
sim = torch.dot(g_M, g_A) / (g_M.norm() * g_A.norm() + 1e-8)
```

The rule is:

1. If `sim >= tau`, keep `g_M` unchanged.
2. If `0 < sim < tau`, project `g_M` onto `g_A`, preserve its orthogonal component only within the allowed angle, and return the adjusted vector.
3. If `sim <= 0`, return a zero vector.

The positive-similarity correction is:

```python
g_parallel = (
    torch.dot(g_M, g_A) /
    (g_A.norm() ** 2 + 1e-8)
) * g_A

g_orth = g_M - g_parallel
theta = torch.acos(torch.tensor(tau, dtype=torch.float32))
kappa_max = torch.tan(theta)
alpha = torch.clamp(
    kappa_max * g_parallel.norm() / (g_orth.norm() + 1e-8),
    max=1.0,
)
g_M_aligned = g_parallel + alpha * g_orth
```

The method is highly sensitive to tau:

- Larger tau requires closer agreement with the anchor.
- Too large a tau can suppress useful missing-modality components.
- Orthogonal or opposing gradients are reduced or removed because they do not support the anchor direction.

## 8. Combined Update

After alignment:

```python
combined = g_A + g_M_aligned

opt.zero_grad()
offset = 0
for p in all_params:
    numel = p.numel()
    p.grad = combined[offset:offset + numel].view_as(p).clone()
    offset += numel

opt.step()
```

This bypasses automatic differentiation for the final parameter update. The combined flat vector must therefore be assigned exactly once to each parameter in the same order used by `flatten_grads()`.

Correctness checks:

- Flattening and assigning must use the same parameter list and the same order.
- Every parameter covered by the gradient must receive a slice of the same length.
- The assigned tensor must match the parameter shape.
- `zero_grad()` must precede manual assignment.
- `opt.step()` must occur exactly once after assignment.

## 9. Phase 01 P0 Implementation Differences

`train_anga_p0` already adapts ANGA to separate image and clinical tensors:

- `X_img_tr` and `X_clin_tr` are separate.
- `AngaFusionModelP0` has separate image and clinical encoders.
- `apply_random_dropout_mask_p0` zeros the absent modality.
- `flatten_grads_p0` flattens all model parameters.
- `align_gradient_to_anchor_p0` implements the tau decision.

The original fused `train_anga` version instead receives a 4-D tensor and splits columns `0:2` and `2:4`. Use the P0 version when modifying Phase 01; use the original version only when the model still consumes the fused 4-D representation.

## 10. Modification Checklist

When adapting this loop for another method:

- [ ] Preserve seed control and deterministic shuffling.
- [ ] Preserve batch size and epoch loop.
- [ ] Explicitly decide whether the batch needs ordinary or split-gradient handling.
- [ ] Ensure every batch containing only anchor/non-anchor samples has a fallback.
- [ ] Clone tensors before modality masking.
- [ ] Keep `g_A` and `g_M` in separate backward passes.
- [ ] Clone both flattened gradients.
- [ ] Apply all tau threshold decisions before constructing the combined update.
- [ ] Flatten and assign gradients in an identical parameter order.
- [ ] Validate gradient shapes and parameter counts before `opt.step()`.
- [ ] Test a batch with only one modality and a batch containing both modalities.
- [ ] Add instrumentation for cosine similarity, anchor/non-anchor sizes, tau, and gradient norms.

## 11. Recommended Base Order

For a new Phase 02 or controller-style loop:

1. Start from the ordinary Phase 01 batch loop.
2. Add batch-level modality tags or decisions.
3. Add a fallback for incomplete batch composition.
4. Separate any required anchor and non-anchor losses.
5. Reuse the ANGA alignment and flat-gradient assignment helpers.
6. Keep the final optimizer step as a single, auditable operation.
7. Compare against a no-alignment baseline trained under the same masks and seed discipline.
