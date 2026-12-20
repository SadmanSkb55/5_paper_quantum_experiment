# Important: generating `nested_e4_residual_predictions.csv`

The three supplied notebooks do **not** create this file. Your uploaded E4 notebook
currently performs one outer 5-fold train/validation/test run and writes test OOF
probabilities for E4 variants. It does not generate inner-OOF E4 predictions for
each outer-training partition. `v2_predictions.csv` is PQFA output, not E4 output.

The nested file must contain one row per patient per `(seed, outer_fold)` with:

- `outer_fold`, `seed`, `patient_id`, `true`, `split_role`
- `e4_p0` ... `e4_p4`
- optionally `img_p0` ... `img_p4`, `clin_p0` ... `clin_p4`

`split_role` is `train_oof` or `outer_test`.

For each outer fold and seed:
1. Split patients into outer-training and outer-test groups.
2. Generate predictions for every outer-training patient using inner patient-level CV. Each prediction must come from an E4 instance that did not train on that patient.
3. Fit the final E4 instance on the full outer-training partition (using only a validation subset from that partition for early stopping) and predict the outer-test patients.
4. Append inner predictions as `train_oof` and outer predictions as `outer_test` using `append_nested_prediction` from `src/evaluation.py`.
5. Save all rows with `save_nested_export(rows, "data/nested_e4_residual_predictions.csv")`.

**Do not** copy the same ordinary OOF predictions into every outer fold. That would leak outer-test labels into residual-model training. Also do not treat `v2_predictions.csv` as E4.

## Integration point

The E4 model is defined across cells 11–19 and trained in cell 22 of
`AML_5Class_Compact_E4_Normalization_Ablation_Kaggle.ipynb`. The safe way to
produce this export is to refactor that existing fold-training block into a
reusable `fit_e4_predict(train_ids, val_ids, predict_ids, seed)` function, preserving
its PCA/imputer/scaler fitting, pretrained base model, adapter, early stopping,
and probability extraction. Then call it for each inner fold and outer test.

The current notebook's outer-fold `test` predictions alone are insufficient to
build the nested training rows. This README intentionally does not fabricate an
E4 nested export from those outputs.
