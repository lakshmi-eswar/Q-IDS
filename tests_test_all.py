"""
Unit tests for Q-IDS components.
"""

import sys
import numpy as np
import pytest
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from data_ingestion.dataset_loader import load_synthetic_data, DatasetLoader
from preprocessing.preprocessor import DataPreprocessor, DatasetSplitter, FeatureEngineer
from quantum_core.quantum_kernel import QuantumFeatureMap, QuantumKernel, QuantumFeatureSelector
from classical_ml.models import ClassicalSVM, ClassicalRandomForest, ModelEvaluator
from detection.detector import Alert, AlertLevel, RealTimeDetector


class TestDataLoading:
    """Test data loading functionality."""
    
    def test_synthetic_data_generation(self):
        """Test synthetic dataset generation."""
        X, y = load_synthetic_data(n_samples=100, n_features=10)
        
        assert X.shape == (100, 10)
        assert y.shape == (100,)
        assert np.all((y == 0) | (y == 1))
    
    def test_synthetic_data_malicious_ratio(self):
        """Test malicious ratio in synthetic data."""
        X, y = load_synthetic_data(n_samples=1000, malicious_ratio=0.3)
        
        malicious_count = np.sum(y == 1)
        assert 250 < malicious_count < 350  # Allow some variance


class TestPreprocessing:
    """Test preprocessing functionality."""
    
    @pytest.fixture
    def sample_data(self):
        """Generate sample data for testing."""
        X = np.random.randn(100, 10)
        y = np.random.randint(0, 2, 100)
        return X, y
    
    def test_preprocessing_scaling(self, sample_data):
        """Test feature scaling."""
        X, y = sample_data
        preprocessor = DataPreprocessor(scaling_method='minmax')
        X_scaled = preprocessor.fit_transform(X)
        
        assert X_scaled.min() >= 0
        assert X_scaled.max() <= 1
    
    def test_preprocessing_train_test_split(self, sample_data):
        """Test train-test split."""
        X, y = sample_data
        splitter = DatasetSplitter()
        X_train, X_test, y_train, y_test = splitter.train_test_split(
            X, y, test_size=0.2
        )
        
        assert len(X_train) == 80
        assert len(X_test) == 20
        assert len(X_train) + len(X_test) == len(X)
    
    def test_preprocessing_pca(self, sample_data):
        """Test PCA dimensionality reduction."""
        X, y = sample_data
        preprocessor = DataPreprocessor()
        preprocessor.fit(X)
        X_pca = preprocessor.apply_pca(X, n_components=5, fit=True)
        
        assert X_pca.shape == (100, 5)


class TestQuantumCore:
    """Test quantum computing components."""
    
    def test_feature_map_creation(self):
        """Test quantum feature map creation."""
        fm = QuantumFeatureMap(n_qubits=4)
        x = np.array([0.1, 0.2, 0.3, 0.4])
        qc = fm.encode(x)
        
        assert qc.num_qubits == 4
        assert len(qc) > 0  # Circuit has gates
    
    def test_feature_map_batch(self):
        """Test batch feature encoding."""
        fm = QuantumFeatureMap(n_qubits=4)
        X = np.random.rand(5, 4)
        circuits = fm.encode_batch(X)
        
        assert len(circuits) == 5
        assert all(c.num_qubits == 4 for c in circuits)
    
    def test_quantum_feature_selector(self):
        """Test quantum feature selection."""
        X = np.random.rand(50, 10)
        y = np.random.randint(0, 2, 50)
        
        selector = QuantumFeatureSelector(n_features=10, max_features=5)
        selected = selector.select_features_quantum_inspired(X, y)
        
        assert len(selected) == 5
        assert all(0 <= idx < 10 for idx in selected)


class TestClassicalML:
    """Test classical ML models."""
    
    @pytest.fixture
    def training_data(self):
        """Generate training data."""
        X_train = np.random.randn(100, 10)
        y_train = np.random.randint(0, 2, 100)
        X_test = np.random.randn(20, 10)
        y_test = np.random.randint(0, 2, 20)
        return X_train, X_test, y_train, y_test
    
    def test_svm_training(self, training_data):
        """Test SVM training and prediction."""
        X_train, X_test, y_train, y_test = training_data
        
        svm = ClassicalSVM(kernel='rbf')
        svm.fit(X_train, y_train)
        predictions = svm.predict(X_test)
        
        assert predictions.shape == (20,)
        assert np.all((predictions == 0) | (predictions == 1))
    
    def test_random_forest_training(self, training_data):
        """Test Random Forest training."""
        X_train, X_test, y_train, y_test = training_data
        
        rf = ClassicalRandomForest(n_estimators=10)
        rf.fit(X_train, y_train)
        predictions = rf.predict(X_test)
        
        assert predictions.shape == (20,)
    
    def test_model_evaluation(self, training_data):
        """Test model evaluation metrics."""
        X_train, X_test, y_train, y_test = training_data
        
        svm = ClassicalSVM()
        svm.fit(X_train, y_train)
        y_pred = svm.predict(X_test)
        y_proba = svm.predict_proba(X_test)
        
        metrics = ModelEvaluator.evaluate(y_test, y_pred, y_proba)
        
        assert 'accuracy' in metrics
        assert 'precision' in metrics
        assert 'recall' in metrics
        assert 'f1' in metrics
        assert 0 <= metrics['accuracy'] <= 1


class TestDetection:
    """Test detection and alerting."""
    
    @pytest.fixture
    def detector_setup(self):
        """Setup detector for testing."""
        X_train = np.random.randn(100, 10)
        y_train = np.random.randint(0, 2, 100)
        
        model = ClassicalSVM()
        model.fit(X_train, y_train)
        
        preprocessor = DataPreprocessor()
        preprocessor.fit(X_train)
        
        return model, preprocessor
    
    def test_alert_creation(self):
        """Test alert creation."""
        alert = Alert(
            alert_id="TEST_001",
            level=AlertLevel.HIGH,
            message="Test alert",
            model_confidence=0.95
        )
        
        assert alert.alert_id == "TEST_001"
        assert alert.level == AlertLevel.HIGH
        assert alert.model_confidence == 0.95
    
    def test_alert_to_dict(self):
        """Test alert serialization."""
        alert = Alert(
            alert_id="TEST_001",
            level=AlertLevel.CRITICAL,
            message="Test",
            model_confidence=0.99
        )
        
        alert_dict = alert.to_dict()
        assert alert_dict['alert_id'] == "TEST_001"
        assert alert_dict['level'] == "CRITICAL"
        assert alert_dict['confidence'] == 0.99
    
    def test_real_time_detector(self, detector_setup):
        """Test real-time detector."""
        model, preprocessor = detector_setup
        detector = RealTimeDetector(model, preprocessor, threshold=0.5)
        
        # Test single flow
        flow_features = np.random.randn(10)
        alert = detector.process_flow("test_flow", flow_features)
        
        # May or may not generate alert depending on prediction
        assert alert is None or isinstance(alert, Alert)
    
    def test_detector_batch_processing(self, detector_setup):
        """Test batch processing."""
        model, preprocessor = detector_setup
        detector = RealTimeDetector(model, preprocessor)
        
        flows = [
            ("flow_1", np.random.randn(10)),
            ("flow_2", np.random.randn(10)),
            ("flow_3", np.random.randn(10)),
        ]
        
        results = detector.process_batch(flows)
        assert isinstance(results, list)


class TestIntegration:
    """Integration tests for full pipeline."""
    
    def test_full_pipeline(self):
        """Test complete pipeline."""
        # Load data
        X, y = load_synthetic_data(n_samples=500, n_features=15)
        
        # Preprocess
        X_train, X_test, y_train, y_test = DatasetSplitter.train_test_split(
            *DatasetSplitter.balance_dataset(X, y),
            test_size=0.2
        )
        
        preprocessor = DataPreprocessor()
        X_train_scaled = preprocessor.fit_transform(X_train)
        X_test_scaled = preprocessor.transform(X_test)
        
        # Train
        svm = ClassicalSVM()
        svm.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = svm.predict(X_test_scaled)
        metrics = ModelEvaluator.evaluate(y_test, y_pred)
        
        assert metrics['accuracy'] > 0
        assert metrics['f1'] >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
