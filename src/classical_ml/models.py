"""
Classical ML models: SVM, Random Forest, MLP for baseline and hybrid approaches.
"""

import numpy as np
from typing import Optional, Tuple, Dict, Any
import logging
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, roc_curve, auc
)
import joblib
from pathlib import Path

logger = logging.getLogger(__name__)


class ClassicalSVM:
    """Classical SVM with configurable kernels."""
    
    def __init__(
        self,
        kernel: str = "rbf",
        C: float = 1.0,
        gamma: str = "scale",
        probability: bool = True,
        random_state: int = 42
    ):
        """
        Initialize classical SVM.
        
        Args:
            kernel: 'linear', 'rbf', 'poly', 'sigmoid', or 'precomputed'
            C: Regularization parameter
            gamma: Kernel coefficient
            probability: Whether to enable probability estimates
            random_state: Random seed
        """
        self.kernel = kernel
        self.C = C
        self.gamma = gamma
        self.probability = probability
        self.random_state = random_state
        
        self.model = SVC(
            kernel=kernel,
            C=C,
            gamma=gamma,
            probability=probability,
            random_state=random_state,
            verbose=0
        )
        
        logger.info(f"Initialized SVM with kernel={kernel}, C={C}")
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        """
        Train SVM.
        
        Args:
            X: Training features
            y: Training labels
        """
        self.model.fit(X, y)
        logger.info(f"Trained SVM on {len(X)} samples")
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Predict labels.
        
        Args:
            X: Test features
            
        Returns:
            Predicted labels
        """
        return self.model.predict(X)
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Predict class probabilities.
        
        Args:
            X: Test features
            
        Returns:
            Probability estimates
        """
        if self.probability:
            return self.model.predict_proba(X)
        else:
            raise ValueError("Model not trained with probability=True")
    
    def decision_function(self, X: np.ndarray) -> np.ndarray:
        """
        Get decision function values.
        
        Args:
            X: Test features
            
        Returns:
            Decision function values
        """
        return self.model.decision_function(X)


class QuantumSVM:
    """Hybrid Quantum-Classical SVM using quantum kernels."""
    
    def __init__(
        self,
        quantum_kernel_matrix: Optional[np.ndarray] = None,
        C: float = 1.0,
        random_state: int = 42
    ):
        """
        Initialize Quantum SVM.
        
        Args:
            quantum_kernel_matrix: Precomputed quantum kernel matrix
            C: Regularization parameter
            random_state: Random seed
        """
        self.quantum_kernel_matrix = quantum_kernel_matrix
        self.C = C
        self.random_state = random_state
        
        self.model = SVC(
            kernel='precomputed',
            C=C,
            random_state=random_state,
            probability=True,
            verbose=0
        )
        
        self.X_train = None
        
        logger.info(f"Initialized Quantum SVM with C={C}")
    
    def fit(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        quantum_kernel: Optional[Any] = None
    ) -> None:
        """
        Train Quantum SVM with quantum kernel.
        
        Args:
            X_train: Training features
            y_train: Training labels
            quantum_kernel: QuantumKernel object for kernel computation
        """
        self.X_train = X_train
        
        # Compute quantum kernel matrix if not provided
        if self.quantum_kernel_matrix is None:
            if quantum_kernel is None:
                raise ValueError("Must provide quantum_kernel or quantum_kernel_matrix")
            
            logger.info("Computing quantum kernel matrix...")
            self.quantum_kernel_matrix = quantum_kernel.compute_kernel_efficient(
                X_train, X_train
            )
        
        # Train SVM with quantum kernel
        self.model.fit(self.quantum_kernel_matrix, y_train)
        logger.info(f"Trained Quantum SVM on {len(X_train)} samples")
    
    def predict(self, X_test: np.ndarray, quantum_kernel: Any = None) -> np.ndarray:
        """
        Predict labels on test data.
        
        Args:
            X_test: Test features
            quantum_kernel: QuantumKernel object for test kernel computation
            
        Returns:
            Predicted labels
        """
        if self.X_train is None:
            raise ValueError("Model not trained yet")
        
        if quantum_kernel is None:
            raise ValueError("Must provide quantum_kernel for prediction")
        
        # Compute test kernel matrix
        logger.info("Computing test quantum kernel matrix...")
        K_test = quantum_kernel.compute_kernel_efficient(
            self.X_train, X_test
        )
        
        return self.model.predict(K_test.T)
    
    def predict_proba(self, X_test: np.ndarray, quantum_kernel: Any = None) -> np.ndarray:
        """
        Predict class probabilities on test data.
        
        Args:
            X_test: Test features
            quantum_kernel: QuantumKernel object
            
        Returns:
            Probability estimates
        """
        if self.X_train is None:
            raise ValueError("Model not trained yet")
        
        if quantum_kernel is None:
            raise ValueError("Must provide quantum_kernel for prediction")
        
        K_test = quantum_kernel.compute_kernel_efficient(
            self.X_train, X_test
        )
        
        return self.model.predict_proba(K_test.T)


class ClassicalRandomForest:
    """Classical Random Forest classifier."""
    
    def __init__(
        self,
        n_estimators: int = 100,
        max_depth: Optional[int] = None,
        random_state: int = 42
    ):
        """
        Initialize Random Forest.
        
        Args:
            n_estimators: Number of trees
            max_depth: Maximum tree depth
            random_state: Random seed
        """
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=random_state,
            n_jobs=-1
        )
        
        logger.info(f"Initialized Random Forest with {n_estimators} trees")
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        """Train model."""
        self.model.fit(X, y)
        logger.info(f"Trained Random Forest on {len(X)} samples")
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict labels."""
        return self.model.predict(X)
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Predict probabilities."""
        return self.model.predict_proba(X)
    
    def get_feature_importance(self) -> np.ndarray:
        """Get feature importance scores."""
        return self.model.feature_importances_


class ClassicalMLP:
    """Classical Multi-Layer Perceptron classifier."""
    
    def __init__(
        self,
        hidden_layers: Tuple[int, ...] = (64, 32),
        activation: str = "relu",
        learning_rate: float = 0.001,
        max_iterations: int = 1000,
        random_state: int = 42
    ):
        """
        Initialize MLP.
        
        Args:
            hidden_layers: Sizes of hidden layers
            activation: Activation function
            learning_rate: Learning rate
            max_iterations: Maximum iterations
            random_state: Random seed
        """
        self.model = MLPClassifier(
            hidden_layer_sizes=hidden_layers,
            activation=activation,
            learning_rate_init=learning_rate,
            max_iter=max_iterations,
            random_state=random_state,
            verbose=0
        )
        
        logger.info(f"Initialized MLP with layers {hidden_layers}")
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        """Train model."""
        self.model.fit(X, y)
        logger.info(f"Trained MLP on {len(X)} samples")
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict labels."""
        return self.model.predict(X)
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Predict probabilities."""
        return self.model.predict_proba(X)


class ModelEvaluator:
    """Evaluate classification models."""
    
    @staticmethod
    def evaluate(
        y_true: np.ndarray,
        y_pred: np.ndarray,
        y_pred_proba: Optional[np.ndarray] = None,
        model_name: str = "Model"
    ) -> Dict[str, float]:
        """
        Evaluate model predictions.
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            y_pred_proba: Predicted probabilities
            model_name: Name of model (for logging)
            
        Returns:
            Dictionary of metrics
        """
        metrics = {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred, zero_division=0),
            'recall': recall_score(y_true, y_pred, zero_division=0),
            'f1': f1_score(y_true, y_pred, zero_division=0),
        }
        
        # ROC-AUC if probabilities provided
        if y_pred_proba is not None:
            try:
                metrics['roc_auc'] = roc_auc_score(y_true, y_pred_proba[:, 1])
            except:
                metrics['roc_auc'] = 0.0
        
        # Confusion matrix
        tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
        metrics['fpr'] = fp / (fp + tn) if (fp + tn) > 0 else 0
        metrics['fnr'] = fn / (fn + tp) if (fn + tp) > 0 else 0
        
        logger.info(f"{model_name} Metrics:")
        for metric, value in metrics.items():
            logger.info(f"  {metric}: {value:.4f}")
        
        return metrics
    
    @staticmethod
    def compare_models(
        models: Dict[str, Any],
        y_test: np.ndarray,
        metric: str = 'f1'
    ) -> Dict[str, float]:
        """
        Compare multiple models.
        
        Args:
            models: Dictionary of model_name -> (y_pred, y_pred_proba)
            y_test: True labels
            metric: Metric to compare
            
        Returns:
            Dictionary of model_name -> metric_value
        """
        comparison = {}
        
        for name, (y_pred, y_pred_proba) in models.items():
            metrics = ModelEvaluator.evaluate(
                y_test, y_pred, y_pred_proba, model_name=name
            )
            comparison[name] = metrics.get(metric, 0)
        
        logger.info(f"\nModel Comparison ({metric}):")
        for name, value in sorted(comparison.items(), key=lambda x: x[1], reverse=True):
            logger.info(f"  {name}: {value:.4f}")
        
        return comparison


class ModelPersistence:
    """Save and load trained models."""
    
    @staticmethod
    def save_model(model: Any, filepath: str) -> None:
        """
        Save model to disk.
        
        Args:
            model: Model object
            filepath: Path to save
        """
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(model, filepath)
        logger.info(f"Saved model to {filepath}")
    
    @staticmethod
    def load_model(filepath: str) -> Any:
        """
        Load model from disk.
        
        Args:
            filepath: Path to model file
            
        Returns:
            Loaded model
        """
        model = joblib.load(filepath)
        logger.info(f"Loaded model from {filepath}")
        return model
