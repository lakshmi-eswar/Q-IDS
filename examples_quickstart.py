"""
Quick start example: Train a simple Q-IDS detector.
"""

import sys
import numpy as np
import logging
from pathlib import Path

# Setup path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from data_ingestion.dataset_loader import load_synthetic_data
from preprocessing.preprocessor import preprocess_dataset, DataPreprocessor
from classical_ml.models import ClassicalSVM, ModelEvaluator
from detection.detector import RealTimeDetector

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Quick start example."""
    
    print("=" * 60)
    print("Q-IDS Quick Start Example")
    print("=" * 60)
    
    # Load synthetic dataset
    logger.info("Loading synthetic dataset...")
    X, y = load_synthetic_data(n_samples=5000, n_features=20)
    logger.info(f"Dataset shape: {X.shape}, Labels: {np.bincount(y.astype(int))}")
    
    # Preprocess
    logger.info("Preprocessing data...")
    X_train, X_test, y_train, y_test = preprocess_dataset(
        X, y,
        test_size=0.2,
        apply_pca=False,
        balance_strategy='undersample'
    )
    
    # Train model
    logger.info("Training SVM classifier...")
    svm = ClassicalSVM(kernel='rbf', C=1.0)
    svm.fit(X_train, y_train)
    
    # Evaluate
    logger.info("Evaluating model...")
    y_pred = svm.predict(X_test)
    y_proba = svm.predict_proba(X_test)
    metrics = ModelEvaluator.evaluate(y_test, y_pred, y_proba, "Demo SVM")
    
    # Real-time detection
    logger.info("Setting up real-time detector...")
    preprocessor = DataPreprocessor()
    preprocessor.fit(X_train)
    
    detector = RealTimeDetector(svm, preprocessor, threshold=0.6)
    
    # Test on sample
    logger.info("Testing detection on sample flows...")
    sample_attacks = X_test[y_test == 1][:5]
    
    for i, flow in enumerate(sample_attacks):
        alert = detector.process_flow(f"sample_attack_{i}", flow)
        if alert:
            print(f"  {alert}")
    
    # Summary
    logger.info(f"\nModel Performance:")
    for metric, value in metrics.items():
        logger.info(f"  {metric}: {value:.4f}")
    
    alert_summary = detector.get_alert_summary()
    logger.info(f"\nAlert Summary: {alert_summary}")
    
    print("=" * 60)
    print("Quick start completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
