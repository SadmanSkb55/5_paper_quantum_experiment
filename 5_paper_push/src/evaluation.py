"""Nested residual benchmark and strict nested-export writer.

IMPORTANT: this module does not retrain E4 by itself. The original E4 notebook's
training routine must call `append_nested_prediction` for each inner-held-out
patient and each outer-test patient. See NESTED_EXPORT_README.md in the bundle.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, log_loss
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import rbf_kernel
try:
    from .data_pipeline import CLASSES, K, BASE_COLS, load_nested_export, make_residual_features, normalize_probabilities, one_hot
except ImportError:
    from data_pipeline import CLASSES, K, BASE_COLS, load_nested_export, make_residual_features, normalize_probabilities, one_hot

EXPORT_COLUMNS = ["outer_fold", "seed", "patient_id", "true", "split_role"] + BASE_COLS + [f"{m}_p{i}" for m in ("img", "clin") for i in range(K)]


def append_nested_prediction(rows, outer_fold, seed, patient_ids, y, p_e4, split_role,
                              p_img=None, p_clin=None):
    """Append probabilities for one role. `p_e4` must be predictions from a model
    that did not train on those patients. Modality probabilities are optional."""
    p_e4 = normalize_probabilities(p_e4)
    n = len(patient_ids)
    if len(y) != n or len(p_e4) != n or split_role not in {"train_oof", "outer_test"}:
        raise ValueError("Mismatched arrays or invalid split_role")
    for optional in (p_img, p_clin):
        if optional is not None and np.asarray(optional).shape != (n, K):
            raise ValueError("Optional modality probabilities must have shape (n,5)")
    for i, pid in enumerate(patient_ids):
        row = dict(outer_fold=int(outer_fold), seed=int(seed), patient_id=str(pid),
                   true=int(y[i]), split_role=split_role)
        row.update({f"e4_p{j}": float(p_e4[i,j]) for j in range(K)})
        for name, arr in (("img", p_img), ("clin", p_clin)):
            if arr is not None:
                q = normalize_probabilities(arr)
                row.update({f"{name}_p{j}": float(q[i,j]) for j in range(K)})
        rows.append(row)
    return rows


def save_nested_export(rows, path):
    df = pd.DataFrame(rows)
    required = {"outer_fold", "seed", "patient_id", "true", "split_role", *BASE_COLS}
    if required - set(df.columns):
        raise ValueError(f"Rows missing: {sorted(required-set(df.columns))}")
    # Reuse the same strict validation after writing to a temporary in-memory CSV.
    if df.duplicated(["outer_fold", "seed", "patient_id"]).any():
        raise ValueError("Duplicate patient within outer fold/seed; do not merge roles")
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    load_nested_export(path)
    return path


def score(y, p):
    p = normalize_probabilities(p); pred = p.argmax(1)
    return {"accuracy_pct": 100*accuracy_score(y, pred),
            "macro_f1_pct": 100*f1_score(y, pred, average="macro", labels=range(K), zero_division=0),
            "log_loss": log_loss(y, p, labels=range(K))}


def run_nested_residual_benchmark(export_path, out_dir, gamma=1.0, alpha=1.0, correction=0.25):
    df = load_nested_export(export_path)
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    fold_rows, pred_rows = [], []
    for (seed, fold), block in df.groupby(["seed", "outer_fold"]):
        tr = block[block.split_role.eq("train_oof")].reset_index(drop=True)
        te = block[block.split_role.eq("outer_test")].reset_index(drop=True)
        ytr, yte = tr.true.to_numpy(int), te.true.to_numpy(int)
        ptr, pte = normalize_probabilities(tr[BASE_COLS]), normalize_probabilities(te[BASE_COLS])
        Xtr, Xte = make_residual_features(tr, te)
        scaler = StandardScaler().fit(Xtr)
        Ztr, Zte = scaler.transform(Xtr), scaler.transform(Xte)
        Ktr = rbf_kernel(Ztr, Ztr, gamma=gamma)
        Kte = rbf_kernel(Zte, Ztr, gamma=gamma)
        target = one_hot(ytr) - ptr
        coef = np.linalg.solve(Ktr + alpha*np.eye(len(Ktr)), target)
        corrected = normalize_probabilities(pte + correction*(Kte @ coef))
        for name, prob in (("E4", pte), ("E4_RBF_residual", corrected)):
            fold_rows.append({"seed":seed,"outer_fold":fold,"model":name,**score(yte,prob)})
        for i, pid in enumerate(te.patient_id):
            pred_rows.append({"seed":seed,"outer_fold":fold,"patient_id":pid,"true":int(yte[i]),
                "e4_pred":int(pte[i].argmax()),"corrected_pred":int(corrected[i].argmax()),
                "e4_correct":bool(pte[i].argmax()==yte[i]),"corrected_correct":bool(corrected[i].argmax()==yte[i]),
                **{f"e4_p{j}":float(pte[i,j]) for j in range(K)},
                **{f"corrected_p{j}":float(corrected[i,j]) for j in range(K)}})
    pd.DataFrame(fold_rows).to_csv(out_dir/"nested_fold_metrics.csv", index=False)
    pd.DataFrame(pred_rows).to_csv(out_dir/"nested_patient_predictions.csv", index=False)
    return pd.DataFrame(fold_rows), pd.DataFrame(pred_rows)
