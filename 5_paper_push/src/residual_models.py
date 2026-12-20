"""Classical residual-learning controls for CAMP-Q."""
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.kernel_ridge import KernelRidge
from sklearn.metrics.pairwise import rbf_kernel
from sklearn.linear_model import LogisticRegression
try:
    from .data_pipeline import normalize_probabilities, one_hot
except ImportError:
    from data_pipeline import normalize_probabilities, one_hot


def apply_correction(p_base, residual, strength=0.25):
    p = np.clip(np.asarray(p_base, float) + strength*np.asarray(residual, float), 1e-9, None)
    return p / p.sum(axis=1, keepdims=True)


class LogisticResidual:
    """Multinomial residual control fitted to the inner-OOF labels."""
    def __init__(self, C=1.0, max_iter=2000):
        self.scaler = StandardScaler()
        self.model = LogisticRegression(C=C, max_iter=max_iter, class_weight="balanced")

    def fit(self, X, y, p_base):
        X = self.scaler.fit_transform(X)
        self.model.fit(X, y)
        self.classes_ = self.model.classes_
        p = np.zeros((len(X), 5), float)
        p[:, self.classes_.astype(int)] = self.model.predict_proba(X)
        self.residual_mean_ = one_hot(y) - normalize_probabilities(p_base)
        return self

    def predict_residual(self, X):
        X = self.scaler.transform(X)
        raw = np.zeros((len(X), 5), float)
        raw[:, self.classes_.astype(int)] = self.model.predict_proba(X)
        # Center predicted class probabilities into a zero-sum correction.
        return raw - raw.mean(axis=1, keepdims=True)


class RBFResidualKRR:
    def __init__(self, gamma=1.0, alpha=1.0):
        self.gamma, self.alpha = gamma, alpha
        self.scaler = StandardScaler()

    def fit(self, X, y, p_base):
        self.X_train_ = self.scaler.fit_transform(X)
        target = one_hot(y) - normalize_probabilities(p_base)
        self.model = KernelRidge(alpha=self.alpha, kernel="rbf", gamma=self.gamma)
        self.model.fit(self.X_train_, target)
        return self

    def predict_residual(self, X):
        return self.model.predict(self.scaler.transform(X))


def fit_residual_model(name, X, y, p_base, **kwargs):
    if name == "logistic":
        return LogisticResidual(**kwargs).fit(X, y, p_base)
    if name == "rbf_krr":
        return RBFResidualKRR(**kwargs).fit(X, y, p_base)
    raise ValueError(f"Unknown classical residual model: {name}")
