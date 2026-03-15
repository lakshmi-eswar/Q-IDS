#!/usr/bin/env python
"""
Q-IDS Quick Demonstration Script
Showcases core functionality of the Quantum-Enhanced Intrusion Detection System
"""

import sys
import logging
from pathlib import Path

# Setup paths and logging
sys.path.insert(0, str(Path(__file__).parent / 'src'))
logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')

print("\n" + "="*70)
print("Q-IDS: Quantum-Enhanced Intrusion Detection System")
print("Quick Demonstration")
print("="*70)

try:
    # Step 1: Load data
    print("\n[1/5] Loading synthetic dataset...")
    from data_ingestion.dataset_loader import load_synthetic_data
    X, y = load_synthetic_data(n_samples=1000, n_features=20)
    print(f"✅ Loaded: X.shape={X.shape}, Classes: {sum(y==0)} normal, {sum(y==1)} malicious")

    # Step 2: Preprocess
    print("\n[2/5] Preprocessing data...")
    from preprocessing.preprocessor import preprocess_dataset
    X_train, X_test, y_train, y_test = preprocess_dataset(
        X, y, test_size=0.2, apply_pca=False, balance_strategy='undersample'
    )
    print(f"✅ Train: {X_train.shape}, Test: {X_test.shape}")

    # Step 3: Train model
    print("\n[3/5] Training SVM classifier...")
    from classical_ml.models import ClassicalSVM
    svm = ClassicalSVM(kernel='rbf', C=1.0)
    svm.fit(X_train, y_train)
    print("✅ Model trained successfully")

    # Step 4: Evaluate
    print("\n[4/5] Evaluating model performance...")
    from classical_ml.models import ModelEvaluator
    y_pred = svm.predict(X_test)
    y_proba = svm.predict_proba(X_test)
    metrics = ModelEvaluator.evaluate(y_test, y_pred, y_proba, "SVM-RBF")
    print(f"✅ Results:")
    print(f"   Accuracy:  {metrics['accuracy']:.4f}")
    print(f"   Precision: {metrics['precision']:.4f}")
    print(f"   Recall:    {metrics['recall']:.4f}")
    print(f"   F1-Score:  {metrics['f1']:.4f}")

    # Step 5: Real-time detection
    print("\n[5/5] Setting up real-time detector...")
    from detection.detector import RealTimeDetector
    from preprocessing.preprocessor import DataPreprocessor
    
    preprocessor = DataPreprocessor()
    preprocessor.fit(X_train)
    detector = RealTimeDetector(svm, preprocessor, threshold=0.6)
    
    # Process sample flows
    sample_flows = [(f"flow_{i}", X_test[i]) for i in range(10)]
    alerts = detector.process_batch(sample_flows)
    alert_summary = detector.get_alert_summary()
    
    print(f"✅ Processed {len(sample_flows)} flows")
    print(f"   Alerts generated: {len(alerts)}")
    print(f"   Alert breakdown: {alert_summary}")

    print("\n" + "="*70)
    print("✅ DEMONSTRATION COMPLETED SUCCESSFULLY")
    print("="*70)
    print("\n📚 Next steps:")
    print("   - Read README.md for full documentation")
    print("   - Check GETTING_STARTED.md for tutorials")
    print("   - Run: python examples_quickstart.py")
    print("   - Run: python examples_advanced.py")
    print("   - Run: cd experiments && python run_experiment.py")
    print()

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
