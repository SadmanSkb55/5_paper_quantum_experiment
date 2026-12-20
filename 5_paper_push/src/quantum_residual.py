"""PennyLane fidelity-kernel residual learner. Simulator implementation."""
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
try:
    from .data_pipeline import normalize_probabilities, one_hot
except ImportError:
    from data_pipeline import normalize_probabilities, one_hot


def make_fidelity_kernel(n_qubits=4, depth=1):
    try:
        import pennylane as qml
    except ImportError as exc:
        raise ImportError("Install PennyLane to run the quantum residual experiment") from exc
    dev = qml.device("default.qubit", wires=n_qubits)

    @qml.qnode(dev)
    def state(x):
        for q in range(n_qubits):
            qml.Hadamard(wires=q)
            qml.RY(x[q], wires=q)
        for _ in range(depth):
            for q in range(n_qubits):
                nxt = (q + 1) % n_qubits
                qml.CNOT(wires=[q, nxt])
                qml.RZ(x[q] * x[nxt], wires=nxt)
        return qml.state()

    def kernel(A, B):
        sa = [np.asarray(state(np.asarray(x, float)), complex) for x in A]
        sb = [np.asarray(state(np.asarray(x, float)), complex) for x in B]
        return np.asarray([[abs(np.vdot(a, b))**2 for b in sb] for a in sa], float)
    return kernel


class QuantumResidualKRR:
    def __init__(self, n_qubits=4, depth=1, alpha=1.0):
        self.n_qubits, self.depth, self.alpha = n_qubits, depth, alpha

    def fit(self, X, y, p_base):
        self.scaler = StandardScaler().fit(X)
        Z = self.scaler.transform(X)
        self.pca = PCA(n_components=self.n_qubits, random_state=42).fit(Z)
        self.Z_train = np.clip(self.pca.transform(Z), -2.5, 2.5)
        self.kernel = make_fidelity_kernel(self.n_qubits, self.depth)
        K = self.kernel(self.Z_train, self.Z_train)
        K = (K + K.T) / 2
        self.coef = np.linalg.solve(K + self.alpha*np.eye(len(K)), one_hot(y)-normalize_probabilities(p_base))
        return self

    def predict_residual(self, X):
        Z = self.scaler.transform(X)
        Z = np.clip(self.pca.transform(Z), -2.5, 2.5)
        return self.kernel(Z, self.Z_train) @ self.coef
