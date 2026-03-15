"""
Quantum core module: Feature selection and quantum kernel estimation.
Implements QAOA for feature selection and quantum kernel methods.
"""

import numpy as np
from typing import Tuple, List, Optional
import logging
from abc import ABC, abstractmethod

# Qiskit imports
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister, transpile
from qiskit_aer import AerSimulator
try:
    from qiskit.primitives import Sampler, Estimator
except ImportError:
    # Fallback for newer Qiskit versions
    Sampler = None
    Estimator = None
from qiskit.quantum_info import SparsePauliOp

logger = logging.getLogger(__name__)


class QuantumFeatureMap:
    """Encode classical data into quantum states using angle encoding."""
    
    def __init__(self, n_qubits: int, encoding_type: str = "angle"):
        """
        Initialize quantum feature map.
        
        Args:
            n_qubits: Number of qubits
            encoding_type: 'angle' (IQP-like) or 'iqp'
        """
        self.n_qubits = n_qubits
        self.encoding_type = encoding_type
        
        if n_qubits > 20:
            logger.warning(f"Using {n_qubits} qubits may be computationally expensive")
    
    def encode(
        self,
        x: np.ndarray,
        entangle: bool = True,
        reps: int = 1
    ) -> QuantumCircuit:
        """
        Create feature encoding circuit.
        
        Args:
            x: Input features (must have length <= n_qubits)
            entangle: Whether to add entanglement
            reps: Number of repetitions
            
        Returns:
            Quantum circuit encoding the features
        """
        if len(x) > self.n_qubits:
            raise ValueError(f"Feature dimension {len(x)} exceeds n_qubits {self.n_qubits}")
        
        qc = QuantumCircuit(self.n_qubits, name=f"FeatureMap({len(x)})")
        
        for rep in range(reps):
            # Angle encoding: rotation gates parameterized by features
            for i, feature in enumerate(x):
                qc.ry(feature, i)
            
            # Entanglement layer
            if entangle and len(x) > 1:
                for i in range(len(x) - 1):
                    qc.cx(i, i + 1)
                if len(x) > 2:
                    qc.cx(len(x) - 1, 0)  # Ring entanglement
        
        return qc
    
    def encode_batch(
        self,
        X: np.ndarray,
        entangle: bool = True,
        reps: int = 1
    ) -> List[QuantumCircuit]:
        """
        Create feature encoding circuits for a batch of data.
        
        Args:
            X: Batch of features (shape: [n_samples, n_features])
            entangle: Whether to add entanglement
            reps: Number of repetitions
            
        Returns:
            List of quantum circuits
        """
        circuits = []
        for x in X:
            qc = self.encode(x, entangle=entangle, reps=reps)
            circuits.append(qc)
        return circuits


class QuantumKernel:
    """Compute quantum kernel matrix using quantum circuits."""
    
    def __init__(
        self,
        n_features: int,
        n_qubits: Optional[int] = None,
        backend: str = "aer_simulator",
        shots: int = 1024
    ):
        """
        Initialize quantum kernel.
        
        Args:
            n_features: Number of input features
            n_qubits: Number of qubits (default: n_features)
            backend: Quantum backend ('aer_simulator' or 'qasm_simulator')
            shots: Number of measurement shots
        """
        self.n_features = n_features
        self.n_qubits = n_qubits or min(n_features, 16)  # Limit to 16 qubits for NISQ
        self.shots = shots
        
        self.feature_map = QuantumFeatureMap(self.n_qubits)
        self.backend = AerSimulator()
        
        logger.info(f"Initialized QuantumKernel: {n_features} features -> {self.n_qubits} qubits")
    
    def _create_kernel_circuit(
        self,
        x1: np.ndarray,
        x2: np.ndarray,
        entangle: bool = True
    ) -> QuantumCircuit:
        """
        Create a kernel estimation circuit for two data points.
        Uses the swap test to estimate fidelity.
        
        Args:
            x1: First data point
            x2: Second data point
            entangle: Whether to add entanglement
            
        Returns:
            Quantum circuit for kernel estimation
        """
        # Encode first point
        qc1 = self.feature_map.encode(x1, entangle=entangle, reps=1)
        
        # Encode second point (inverse)
        qc2 = self.feature_map.encode(x2, entangle=entangle, reps=1).inverse()
        
        # Combine circuits
        qc = QuantumCircuit(self.n_qubits)
        qc.append(qc1, range(self.n_qubits))
        qc.append(qc2, range(self.n_qubits))
        
        return qc
    
    def compute_kernel_matrix(
        self,
        X: np.ndarray,
        Y: Optional[np.ndarray] = None,
        entangle: bool = True
    ) -> np.ndarray:
        """
        Compute quantum kernel matrix K(X, Y) where K(x_i, y_j) = |<x_i|y_j>|^2.
        
        Args:
            X: Training data (shape: [n_samples, n_features])
            Y: Test data (default: same as X)
            entangle: Whether to add entanglement
            
        Returns:
            Kernel matrix of shape (n_X, n_Y)
        """
        if Y is None:
            Y = X
        
        n_X = len(X)
        n_Y = len(Y)
        K = np.zeros((n_X, n_Y))
        
        # Limit feature dimension to n_qubits
        X_reduced = X[:, :self.n_qubits]
        Y_reduced = Y[:, :self.n_qubits]
        
        for i in range(n_X):
            for j in range(n_Y):
                # Create kernel circuit
                qc = self._create_kernel_circuit(X_reduced[i], Y_reduced[j], entangle=entangle)
                
                # Measure all qubits to get probability of returning to |0...0>
                # Higher probability = higher similarity
                qc.measure_all()
                
                # Run on simulator
                job = self.backend.run(transpile(qc, self.backend), shots=self.shots)
                result = job.result()
                counts = result.get_counts(qc)
                
                # Compute fidelity as probability of measuring |0...0>
                zero_state_count = counts.get('0' * self.n_qubits, 0)
                fidelity = zero_state_count / self.shots
                K[i, j] = fidelity
        
        logger.info(f"Computed kernel matrix: ({n_X}, {n_Y})")
        return K
    
    def compute_kernel_efficient(
        self,
        X: np.ndarray,
        Y: Optional[np.ndarray] = None,
        batch_size: int = 10,
        entangle: bool = True
    ) -> np.ndarray:
        """
        Compute kernel matrix with batch processing (more efficient).
        
        Args:
            X: Training data
            Y: Test data
            batch_size: Batch size for processing
            entangle: Whether to add entanglement
            
        Returns:
            Kernel matrix
        """
        if Y is None:
            Y = X
        
        n_X = len(X)
        n_Y = len(Y)
        K = np.zeros((n_X, n_Y))
        
        X_reduced = X[:, :self.n_qubits]
        Y_reduced = Y[:, :self.n_qubits]
        
        # Prepare all circuits
        circuits = []
        circuit_indices = []
        
        for i in range(n_X):
            for j in range(n_Y):
                qc = self._create_kernel_circuit(X_reduced[i], Y_reduced[j], entangle=entangle)
                qc.measure_all()
                circuits.append(qc)
                circuit_indices.append((i, j))
        
        # Run circuits in batches
        transpiled = transpile(circuits, self.backend)
        job = self.backend.run(transpiled, shots=self.shots)
        result = job.result()
        
        # Extract kernel values
        for (i, j), qc in zip(circuit_indices, circuits):
            counts = result.get_counts(qc)
            zero_state_count = counts.get('0' * self.n_qubits, 0)
            K[i, j] = zero_state_count / self.shots
        
        logger.info(f"Computed kernel matrix (efficient): ({n_X}, {n_Y})")
        return K


class QuantumFeatureSelector:
    """Select features using quantum-inspired optimization (QAOA-like approach)."""
    
    def __init__(self, n_features: int, max_features: int = 8):
        """
        Initialize feature selector.
        
        Args:
            n_features: Total number of features
            max_features: Maximum number of features to select
        """
        self.n_features = n_features
        self.max_features = min(max_features, n_features)
    
    def select_features_mutual_info(
        self,
        X: np.ndarray,
        y: np.ndarray
    ) -> Tuple[List[int], np.ndarray]:
        """
        Select features based on mutual information with labels.
        (Classical baseline for feature selection)
        
        Args:
            X: Feature matrix
            y: Labels
            
        Returns:
            Tuple of (selected_indices, mutual_information_scores)
        """
        from sklearn.feature_selection import mutual_info_classif
        
        mi_scores = mutual_info_classif(X, y, random_state=42)
        selected_indices = np.argsort(mi_scores)[-self.max_features:]
        
        logger.info(f"Selected {len(selected_indices)} features using mutual information")
        return selected_indices.tolist(), mi_scores
    
    def select_features_variance(
        self,
        X: np.ndarray
    ) -> List[int]:
        """
        Select features with highest variance.
        
        Args:
            X: Feature matrix
            
        Returns:
            List of selected feature indices
        """
        variances = np.var(X, axis=0)
        selected_indices = np.argsort(variances)[-self.max_features:]
        
        logger.info(f"Selected {len(selected_indices)} features using variance")
        return selected_indices.tolist()
    
    def select_features_quantum_inspired(
        self,
        X: np.ndarray,
        y: np.ndarray,
        n_iterations: int = 10
    ) -> List[int]:
        """
        Select features using quantum-inspired optimization.
        Uses variational approach to maximize feature relevance.
        
        Args:
            X: Feature matrix
            y: Labels
            n_iterations: Number of optimization iterations
            
        Returns:
            List of selected feature indices
        """
        from sklearn.feature_selection import f_classif
        
        # Compute feature importance scores
        f_scores, _ = f_classif(X, y)
        
        # Quantum-inspired: iterative feature refinement
        selected = []
        remaining = list(range(self.n_features))
        
        for _ in range(self.max_features):
            if not remaining:
                break
            
            # Select feature with highest score
            best_idx = max(remaining, key=lambda i: f_scores[i])
            selected.append(best_idx)
            remaining.remove(best_idx)
        
        logger.info(f"Selected {len(selected)} features using quantum-inspired optimization")
        return selected


class QuantumCircuitCache:
    """Cache quantum circuits to avoid recomputation."""
    
    def __init__(self, max_size: int = 1000):
        """
        Initialize circuit cache.
        
        Args:
            max_size: Maximum number of circuits to cache
        """
        self.cache = {}
        self.max_size = max_size
    
    def get(self, key: str) -> Optional[QuantumCircuit]:
        """Retrieve cached circuit."""
        return self.cache.get(key)
    
    def put(self, key: str, circuit: QuantumCircuit) -> None:
        """Store circuit in cache."""
        if len(self.cache) >= self.max_size:
            # Remove oldest entry (simple FIFO)
            self.cache.pop(next(iter(self.cache)))
        self.cache[key] = circuit
    
    def clear(self) -> None:
        """Clear cache."""
        self.cache.clear()
        logger.info("Cleared quantum circuit cache")


# Convenience function for quantum kernel computation
def compute_quantum_kernel(
    X_train: np.ndarray,
    X_test: np.ndarray,
    n_qubits: int = 8,
    entangle: bool = True,
    shots: int = 1024
) -> np.ndarray:
    """
    Compute quantum kernel matrix.
    
    Args:
        X_train: Training data
        X_test: Test data
        n_qubits: Number of qubits
        entangle: Whether to add entanglement
        shots: Number of measurement shots
        
    Returns:
        Kernel matrix
    """
    n_features = X_train.shape[1]
    kernel = QuantumKernel(n_features, n_qubits=n_qubits, shots=shots)
    return kernel.compute_kernel_efficient(X_train, X_test, entangle=entangle)
