"""
Main experiment script: Full training and evaluation pipeline for Q-IDS.
Demonstrates hybrid classical-quantum approach.
"""

import sys
import numpy as np
import logging
from pathlib import Path
from typing import Dict, Tuple, Any

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from data_ingestion.dataset_loader import load_synthetic_data
from preprocessing.preprocessor import preprocess_dataset, FeatureEngineer, DataPreprocessor
from quantum_core.quantum_kernel import QuantumKernel, QuantumFeatureSelector
from classical_ml.models import (
    ClassicalSVM, QuantumSVM, ClassicalRandomForest, ClassicalMLP,
    ModelEvaluator, ModelPersistence
)
from detection.detector import RealTimeDetector, PolicyEngine, AlertLevel
from utils import setup_logging, Config, create_experiment_dir, save_experiment_results, seed_everything

logger = logging.getLogger(__name__)


def experiment_classical_baselines(
    X_train: np.ndarray,
    X_test: np.ndarray,
    y_train: np.ndarray,
    y_test: np.ndarray,
) -> Dict[str, Dict[str, float]]:
    """
    Train and evaluate classical baseline models.
    
    Args:
        X_train, X_test: Training/test features
        y_train, y_test: Training/test labels
        
    Returns:
        Dictionary of results for each model
    """
    logger.info("=" * 60)
    logger.info("EXPERIMENT: Classical Baseline Models")
    logger.info("=" * 60)
    
    results = {}
    
    # Classical SVM with RBF kernel
    logger.info("\nTraining Classical SVM (RBF)...")
    svm = ClassicalSVM(kernel='rbf', C=1.0)
    svm.fit(X_train, y_train)
    y_pred_svm = svm.predict(X_test)
    y_proba_svm = svm.predict_proba(X_test)
    results['SVM-RBF'] = ModelEvaluator.evaluate(
        y_test, y_pred_svm, y_proba_svm, "SVM-RBF"
    )
    
    # Random Forest
    logger.info("\nTraining Random Forest...")
    rf = ClassicalRandomForest(n_estimators=100)
    rf.fit(X_train, y_train)
    y_pred_rf = rf.predict(X_test)
    y_proba_rf = rf.predict_proba(X_test)
    results['Random Forest'] = ModelEvaluator.evaluate(
        y_test, y_pred_rf, y_proba_rf, "Random Forest"
    )
    
    # MLP
    logger.info("\nTraining MLP...")
    mlp = ClassicalMLP(hidden_layers=(64, 32), learning_rate=0.001)
    mlp.fit(X_train, y_train)
    y_pred_mlp = mlp.predict(X_test)
    y_proba_mlp = mlp.predict_proba(X_test)
    results['MLP'] = ModelEvaluator.evaluate(
        y_test, y_pred_mlp, y_proba_mlp, "MLP"
    )
    
    logger.info("\nClassical baseline comparison:")
    comparison = ModelEvaluator.compare_models(
        {
            'SVM-RBF': (y_pred_svm, y_proba_svm),
            'Random Forest': (y_pred_rf, y_proba_rf),
            'MLP': (y_pred_mlp, y_proba_mlp),
        },
        y_test,
        metric='f1'
    )
    
    return results


def experiment_quantum_enhanced(
    X_train: np.ndarray,
    X_test: np.ndarray,
    y_train: np.ndarray,
    y_test: np.ndarray,
    n_qubits: int = 8,
) -> Dict[str, Any]:
    """
    Train and evaluate quantum-enhanced SVM.
    
    Args:
        X_train, X_test: Training/test features
        y_train, y_test: Training/test labels
        n_qubits: Number of qubits
        
    Returns:
        Dictionary of results
    """
    logger.info("=" * 60)
    logger.info("EXPERIMENT: Quantum-Enhanced SVM")
    logger.info("=" * 60)
    
    results = {}
    
    # Feature selection
    logger.info("\nPerforming quantum-inspired feature selection...")
    selector = QuantumFeatureSelector(X_train.shape[1], max_features=min(n_qubits, 8))
    selected_features = selector.select_features_quantum_inspired(X_train, y_train)
    logger.info(f"Selected features: {selected_features}")
    
    X_train_selected = X_train[:, selected_features]
    X_test_selected = X_test[:, selected_features]
    
    results['selected_features'] = selected_features
    
    # Quantum kernel computation
    logger.info(f"\nComputing quantum kernel ({n_qubits} qubits)...")
    quantum_kernel = QuantumKernel(
        n_features=len(selected_features),
        n_qubits=n_qubits,
        shots=1024
    )
    
    # Compute kernel matrices
    K_train = quantum_kernel.compute_kernel_efficient(
        X_train_selected, X_train_selected, entangle=True
    )
    
    # Train Quantum SVM
    logger.info("\nTraining Quantum SVM...")
    q_svm = QuantumSVM(quantum_kernel_matrix=K_train, C=1.0)
    q_svm.fit(X_train_selected, y_train)
    
    # Prediction
    logger.info("Making predictions on test set...")
    y_pred_q_svm = q_svm.predict(X_test_selected, quantum_kernel=quantum_kernel)
    y_proba_q_svm = q_svm.predict_proba(X_test_selected, quantum_kernel=quantum_kernel)
    
    results['metrics'] = ModelEvaluator.evaluate(
        y_test, y_pred_q_svm, y_proba_q_svm, "Quantum SVM"
    )
    
    logger.info(f"\nQuantum SVM F1-Score: {results['metrics']['f1']:.4f}")
    
    return results


def experiment_comparison(
    results_classical: Dict[str, Dict[str, float]],
    results_quantum: Dict[str, Any],
) -> Dict[str, float]:
    """
    Compare classical and quantum approaches.
    
    Args:
        results_classical: Classical baseline results
        results_quantum: Quantum-enhanced results
        
    Returns:
        Comparison metrics
    """
    logger.info("=" * 60)
    logger.info("EXPERIMENT: Quantum vs Classical Comparison")
    logger.info("=" * 60)
    
    comparison = {}
    
    # Extract F1 scores
    classical_f1 = {name: metrics['f1'] for name, metrics in results_classical.items()}
    quantum_f1 = results_quantum['metrics']['f1']
    
    logger.info("\nF1-Score Comparison:")
    for model, f1 in classical_f1.items():
        logger.info(f"  {model}: {f1:.4f}")
    logger.info(f"  Quantum SVM: {quantum_f1:.4f}")
    
    # Calculate improvement
    best_classical = max(classical_f1.values())
    improvement = ((quantum_f1 - best_classical) / best_classical * 100) if best_classical > 0 else 0
    
    logger.info(f"\nQuantum Enhancement: {improvement:+.2f}%")
    
    comparison['classical'] = classical_f1
    comparison['quantum_f1'] = quantum_f1
    comparison['improvement_percent'] = improvement
    
    return comparison


def experiment_real_time_detection(
    X_test: np.ndarray,
    y_test: np.ndarray,
    model: Any,
    preprocessor: Any,
) -> Dict[str, Any]:
    """
    Demonstrate real-time detection capabilities.
    
    Args:
        X_test: Test features
        y_test: Test labels
        model: Trained model
        preprocessor: Feature preprocessor
        
    Returns:
        Detection results
    """
    logger.info("=" * 60)
    logger.info("EXPERIMENT: Real-Time Detection")
    logger.info("=" * 60)
    
    # Create detector
    detector = RealTimeDetector(model, preprocessor, threshold=0.5)
    
    # Process batch
    flows = [(f"flow_{i}", X_test[i]) for i in range(len(X_test))]
    alerts = detector.process_batch(flows)
    
    # Get summary
    summary = detector.get_alert_summary()
    
    logger.info(f"\nProcessed {len(flows)} flows")
    logger.info(f"Total alerts: {len(alerts)}")
    logger.info(f"Alert breakdown: {summary}")
    
    # Policy evaluation
    logger.info("\nApplying security policies...")
    policy_engine = PolicyEngine()
    policy_engine.add_block_policy(threshold=0.9)
    
    high_confidence_alerts = [a for a in alerts if a.model_confidence >= 0.9]
    logger.info(f"High-confidence attacks to block: {len(high_confidence_alerts)}")
    
    results = {
        'total_flows': len(flows),
        'total_alerts': len(alerts),
        'alert_breakdown': summary,
        'high_confidence_blocks': len(high_confidence_alerts),
    }
    
    return results


def run_full_experiment(
    config: Config = None,
) -> Dict[str, Any]:
    """
    Run complete Q-IDS experiment pipeline.
    
    Args:
        config: Configuration object
        
    Returns:
        Dictionary of all results
    """
    if config is None:
        config = Config()
    
    logger.info("Starting Q-IDS Full Experiment Pipeline")
    logger.info("=" * 60)
    
    # Create experiment directory
    exp_dir = create_experiment_dir("q_ids_full")
    logger.info(f"Experiment directory: {exp_dir}")
    
    # Load data
    logger.info("\nLoading synthetic dataset...")
    X, y = load_synthetic_data(
        n_samples=config['data']['n_samples'],
        n_features=config['data']['n_features'],
        malicious_ratio=config['data']['malicious_ratio']
    )
    
    # Preprocess
    logger.info("Preprocessing data...")
    X_train, X_test, y_train, y_test = preprocess_dataset(
        X, y,
        test_size=config['preprocessing']['test_size'],
        apply_pca=config['preprocessing']['apply_pca'],
        balance_strategy=config['preprocessing']['balance_strategy'],
        scaling_method=config['preprocessing']['scaling_method']
    )
    
    logger.info(f"Training set: {X_train.shape}, Test set: {X_test.shape}")
    
    # Classical baselines
    results_classical = experiment_classical_baselines(
        X_train, X_test, y_train, y_test
    )
    
    # Quantum-enhanced
    results_quantum = experiment_quantum_enhanced(
        X_train, X_test, y_train, y_test,
        n_qubits=config['quantum']['n_qubits']
    )
    
    # Comparison
    comparison = experiment_comparison(results_classical, results_quantum)
    
    # Real-time detection
    # Use best classical model for detection demo
    best_model = ClassicalSVM(kernel='rbf')
    best_model.fit(X_train, y_train)
    
    preprocessor = DataPreprocessor()
    preprocessor.fit(X_train)
    
    detection_results = experiment_real_time_detection(
        X_test, y_test, best_model, preprocessor
    )
    
    # Compile results
    all_results = {
        'classical_baselines': results_classical,
        'quantum_enhanced': results_quantum,
        'comparison': comparison,
        'real_time_detection': detection_results,
        'config': config.config,
    }
    
    # Save results
    logger.info("\nSaving results...")
    save_experiment_results(all_results, exp_dir)
    
    logger.info("=" * 60)
    logger.info("EXPERIMENT COMPLETED")
    logger.info(f"Results saved to: {exp_dir}")
    logger.info("=" * 60)
    
    return all_results


if __name__ == "__main__":
    # Setup
    seed_everything(42)
    setup_logging(logging.INFO)
    
    # Run experiment
    results = run_full_experiment()
