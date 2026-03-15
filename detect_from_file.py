"""
Detect threats from network traffic file.
Supports CSV, JSON, and PCAP formats.

Usage:
    python detect_from_file.py <traffic_file>
    python detect_from_file.py network_traffic.csv
    python detect_from_file.py capture.pcap
    python detect_from_file.py traffic.json
"""

import sys
import argparse
import logging
from pathlib import Path
import numpy as np
import pandas as pd

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from data_ingestion.traffic_file_loader import load_traffic_file
from preprocessing.preprocessor import DataPreprocessor
from classical_ml.models import ClassicalSVM, ModelEvaluator
from detection.detector import RealTimeDetector, AlertLevel

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)


def train_model_on_synthetic():
    """Train a model on synthetic data for detection."""
    logger.info("Training detection model on synthetic data...")
    
    from data_ingestion.dataset_loader import load_synthetic_data
    from preprocessing.preprocessor import preprocess_dataset
    
    # Load training data
    X, y = load_synthetic_data(n_samples=5000, n_features=20)
    
    # Preprocess
    X_train, X_test, y_train, y_test = preprocess_dataset(
        X, y, test_size=0.2, balance_strategy='undersample'
    )
    
    # Train model
    model = ClassicalSVM(kernel='rbf', C=1.0)
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)
    metrics = ModelEvaluator.evaluate(y_test, y_pred, y_proba, "SVM")
    
    logger.info(f"Model trained: Accuracy={metrics['accuracy']:.4f}, F1={metrics['f1']:.4f}")
    
    # Create preprocessor
    preprocessor = DataPreprocessor()
    preprocessor.fit(X_train)
    
    return model, preprocessor


def detect_threats_from_file(
    filepath: str,
    model=None,
    preprocessor=None,
    threshold: float = 0.6,
    output_file: str = None
):
    """
    Detect threats from network traffic file.
    
    Args:
        filepath: Path to traffic file
        model: Trained model (if None, will train on synthetic data)
        preprocessor: Feature preprocessor
        threshold: Detection threshold
        output_file: Path to save results (optional)
    """
    print("=" * 70)
    print("Q-IDS: Network Traffic Threat Detection")
    print("=" * 70)
    
    # Train model if not provided
    if model is None or preprocessor is None:
        logger.info("No model provided, training on synthetic data...")
        model, preprocessor = train_model_on_synthetic()
    
    # Load traffic file
    logger.info(f"\nLoading traffic file: {filepath}")
    try:
        X, y = load_traffic_file(filepath)
    except Exception as e:
        logger.error(f"Failed to load traffic file: {e}")
        logger.info("\nSupported formats:")
        logger.info("  - CSV: network_traffic.csv")
        logger.info("  - JSON: traffic.json")
        logger.info("  - PCAP: capture.pcap (requires scapy)")
        return
    
    logger.info(f"Loaded {len(X)} network flows")
    logger.info(f"Features per flow: {X.shape[1]}")
    
    # Adjust feature dimensions if needed
    if X.shape[1] != 20:
        logger.warning(f"Feature mismatch: got {X.shape[1]}, expected 20")
        logger.info("Adjusting features...")
        
        if X.shape[1] > 20:
            # Take first 20 features
            X = X[:, :20]
        else:
            # Pad with zeros
            padding = np.zeros((X.shape[0], 20 - X.shape[1]))
            X = np.hstack([X, padding])
    
    # Create detector
    logger.info(f"\nInitializing threat detector (threshold={threshold})...")
    detector = RealTimeDetector(model, preprocessor, threshold=threshold)
    
    # Process all flows
    logger.info("\nScanning for threats...")
    alerts = []
    
    for i in range(len(X)):
        flow_id = f"flow_{i:05d}"
        alert = detector.process_flow(flow_id, X[i])
        
        if alert:
            alerts.append(alert)
    
    # Display results
    print("\n" + "=" * 70)
    print("DETECTION RESULTS")
    print("=" * 70)
    print(f"Total flows scanned: {len(X)}")
    print(f"Threats detected: {len(alerts)}")
    print(f"Normal flows: {len(X) - len(alerts)}")
    print(f"Detection rate: {len(alerts) / len(X) * 100:.2f}%")
    
    # Alert summary
    alert_summary = detector.get_alert_summary()
    print("\nAlert Breakdown:")
    for level, count in alert_summary.items():
        if count > 0:
            print(f"  {level}: {count}")
    
    # Show sample alerts
    if alerts:
        print("\n" + "=" * 70)
        print("SAMPLE ALERTS (First 10)")
        print("=" * 70)
        
        for alert in alerts[:10]:
            print(f"\n{alert}")
            print(f"  Flow ID: {alert.message.split(':')[-1].strip()}")
    
    # If ground truth labels available, show accuracy
    if y is not None:
        logger.info("\nGround truth labels available, computing accuracy...")
        
        # Get predictions for all flows
        X_processed = preprocessor.transform(X)
        predictions = model.predict(X_processed)
        y_proba = model.predict_proba(X_processed)
        
        metrics = ModelEvaluator.evaluate(y, predictions, y_proba, "Detection")
        
        print("\n" + "=" * 70)
        print("ACCURACY METRICS")
        print("=" * 70)
        print(f"Accuracy:  {metrics['accuracy']:.4f} ({metrics['accuracy']*100:.2f}%)")
        print(f"Precision: {metrics['precision']:.4f}")
        print(f"Recall:    {metrics['recall']:.4f}")
        print(f"F1-Score:  {metrics['f1']:.4f}")
    
    # Save results to file
    if output_file:
        logger.info(f"\nSaving results to: {output_file}")
        
        results = []
        for i in range(len(X)):
            flow_id = f"flow_{i:05d}"
            
            # Find alert for this flow
            alert = next((a for a in alerts if flow_id in a.message), None)
            
            result = {
                'flow_id': flow_id,
                'threat_detected': alert is not None,
                'severity': alert.level.value if alert else 'NORMAL',
                'confidence': alert.model_confidence if alert else 0.0,
                'actual_label': y[i] if y is not None else None
            }
            results.append(result)
        
        # Save as CSV
        df_results = pd.DataFrame(results)
        df_results.to_csv(output_file, index=False)
        logger.info(f"Results saved to {output_file}")
    
    print("\n" + "=" * 70)
    print("DETECTION COMPLETE")
    print("=" * 70)
    
    return alerts


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Detect threats from network traffic file'
    )
    parser.add_argument(
        'traffic_file',
        help='Path to traffic file (CSV, JSON, or PCAP)'
    )
    parser.add_argument(
        '--threshold',
        type=float,
        default=0.6,
        help='Detection threshold (0.0-1.0, default: 0.6)'
    )
    parser.add_argument(
        '--output',
        help='Output file for results (CSV format)'
    )
    
    args = parser.parse_args()
    
    # Check if file exists
    if not Path(args.traffic_file).exists():
        logger.error(f"File not found: {args.traffic_file}")
        return
    
    # Detect threats
    detect_threats_from_file(
        args.traffic_file,
        threshold=args.threshold,
        output_file=args.output
    )


if __name__ == "__main__":
    if len(sys.argv) == 1:
        # No arguments, show usage
        print(__doc__)
        print("\nExample:")
        print("  python detect_from_file.py sample_traffic.csv")
        print("  python detect_from_file.py capture.pcap --threshold 0.7")
        print("  python detect_from_file.py traffic.json --output results.csv")
    else:
        main()
