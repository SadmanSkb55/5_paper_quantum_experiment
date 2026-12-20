"""CAMP-Q patient-level residual data utilities.

Expected nested export columns:
outer_fold, seed, patient_id, true, split_role,
e4_p0..e4_p4, optionally img_p0..img_p4 and clin_p0..clin_p4.
"""
from pathlib import Path
import numpy as np
import pandas as pd

CLASSES = ["control", "NPM1", "CBFB_MYH11", "RUNX1_RUNX1T1", "PML_RARA"]
K = len(CLASSES)
BASE_COLS = [f"e4_p{i}" for i in range(K)]
MODALITY_COLS = {m: [f"{m}_p{i}" for i in range(K)] for m in ("img", "clin")}
REQUIRED = {"outer_fold", "seed", "patient_id", "true", "split_role", *BASE_COLS}


def normalize_probabilities(p, eps=1e-10):
    p = np.asarray(p, dtype=float)
    if p.ndim != 2 or p.shape[1] != K or not np.isfinite(p).all():
        raise ValueError(f"Expected finite (n,{K}) probability matrix")
    p = np.clip(p, eps, None)
    return p / p.sum(axis=1, keepdims=True)


def load_nested_export(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Nested E4 export not found: {path}")
    df = pd.read_csv(path, dtype={"patient_id": str})
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"Nested export missing columns: {sorted(missing)}")
    if not set(df.split_role).issubset({"train_oof", "outer_test"}):
        raise ValueError("split_role must be train_oof or outer_test")
    if not df.true.isin(range(K)).all():
        raise ValueError("true labels must be integer class IDs 0..4")
    key = ["seed", "outer_fold", "patient_id"]
    if df.duplicated(key).any():
        raise ValueError("Duplicate patient rows within a seed/outer-fold")
    for (seed, fold), g in df.groupby(["seed", "outer_fold"]):
        roles = g.groupby("patient_id").split_role.nunique()
        if (roles > 1).any():
            raise ValueError(f"Patient appears in both roles: seed={seed}, fold={fold}")
        if not {"train_oof", "outer_test"}.issubset(set(g.split_role)):
            raise ValueError(f"Missing split role for seed={seed}, fold={fold}")
        if g.groupby("patient_id").true.nunique().max() != 1:
            raise ValueError("Inconsistent labels for a patient")
    for c in BASE_COLS + sum(MODALITY_COLS.values(), []):
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def make_residual_features(train, test):
    """Build identical, leakage-safe features; medians are fitted on train only."""
    cols = BASE_COLS + [c for group in MODALITY_COLS.values() for c in group
                        if c in train.columns and c in test.columns
                        and train[c].notna().any()]
    a, b = train[cols].copy(), test[cols].copy()
    for c in cols:
        med = a[c].median()
        if not np.isfinite(med):
            med = 0.0
        a[c] = a[c].fillna(med)
        b[c] = b[c].fillna(med)
    pe, qe = normalize_probabilities(train[BASE_COLS]), normalize_probabilities(test[BASE_COLS])

    def entropy(p):
        return -(p * np.log(np.clip(p, 1e-10, 1))).sum(1)

    a["e4_entropy"] = entropy(pe); b["e4_entropy"] = entropy(qe)
    a["e4_margin"] = np.sort(pe, axis=1)[:, -1] - np.sort(pe, axis=1)[:, -2]
    b["e4_margin"] = np.sort(qe, axis=1)[:, -1] - np.sort(qe, axis=1)[:, -2]
    img, clin = MODALITY_COLS["img"], MODALITY_COLS["clin"]
    if all(c in cols for c in img + clin):
        pi, pc = normalize_probabilities(train[img]), normalize_probabilities(train[clin])
        qi, qc = normalize_probabilities(test[img]), normalize_probabilities(test[clin])
        for frame, x, y in ((a, pi, pc), (b, qi, qc)):
            mid = (x + y) / 2; eps = 1e-10
            frame["img_clin_js"] = .5*np.sum(x*np.log2((x+eps)/(mid+eps)),1) + .5*np.sum(y*np.log2((y+eps)/(mid+eps)),1)
            frame["expert_disagreement"] = (x.argmax(1) != y.argmax(1)).astype(float)
    return a.to_numpy(float), b.to_numpy(float)


def one_hot(y):
    y = np.asarray(y, dtype=int)
    if not np.isin(y, range(K)).all():
        raise ValueError("Labels must be class IDs 0..4")
    return np.eye(K)[y]
