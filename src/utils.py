"""
Utilities module: logging, configuration, and helper functions.
"""

import logging
import numpy as np
from pathlib import Path
from typing import Dict, Any
import json
from datetime import datetime


def setup_logging(
    log_level: int = logging.INFO,
    log_file: str = "q_ids.log"
) -> None:
    """
    Configure logging for Q-IDS.
    
    Args:
        log_level: Logging level
        log_file: Path to log file
    """
    # Create formatters
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_formatter = logging.Formatter(
        '[%(levelname)s] %(message)s'
    )
    
    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(log_level)
    file_handler.setFormatter(file_formatter)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(console_formatter)
    
    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)


class Config:
    """Configuration management for Q-IDS."""
    
    def __init__(self, config_dict: Dict[str, Any] = None):
        """
        Initialize configuration.
        
        Args:
            config_dict: Configuration dictionary
        """
        self.config = config_dict or self._get_default_config()
    
    @staticmethod
    def _get_default_config() -> Dict[str, Any]:
        """Get default configuration."""
        return {
            # Data config
            'data': {
                'dataset': 'synthetic',
                'n_samples': 10000,
                'n_features': 20,
                'malicious_ratio': 0.2,
                'test_size': 0.2,
            },
            # Preprocessing config
            'preprocessing': {
                'scaling_method': 'minmax',
                'apply_pca': False,
                'n_pca_components': 16,
                'balance_strategy': 'undersample',
            },
            # Quantum config
            'quantum': {
                'n_qubits': 8,
                'feature_selector': 'variance',
                'shots': 1024,
                'entangle': True,
                'backend': 'aer_simulator',
            },
            # Classical ML config
            'classical_ml': {
                'svm_kernel': 'rbf',
                'svm_C': 1.0,
                'rf_n_estimators': 100,
                'mlp_hidden': (64, 32),
            },
            # Detection config
            'detection': {
                'threshold': 0.5,
                'alert_log': 'alerts.log',
            },
        }
    
    def __getitem__(self, key: str) -> Any:
        """Get configuration value."""
        return self.config.get(key)
    
    def __setitem__(self, key: str, value: Any) -> None:
        """Set configuration value."""
        self.config[key] = value
    
    def save(self, filepath: str) -> None:
        """Save configuration to file."""
        with open(filepath, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    @classmethod
    def load(cls, filepath: str) -> 'Config':
        """Load configuration from file."""
        with open(filepath, 'r') as f:
            config_dict = json.load(f)
        return cls(config_dict)


def create_experiment_dir(experiment_name: str) -> Path:
    """
    Create directory for experiment results.
    
    Args:
        experiment_name: Name of experiment
        
    Returns:
        Path to experiment directory
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    exp_dir = Path("results") / f"{experiment_name}_{timestamp}"
    exp_dir.mkdir(parents=True, exist_ok=True)
    
    return exp_dir


def save_experiment_results(
    results: Dict[str, Any],
    exp_dir: Path,
    name: str = "results.json"
) -> None:
    """
    Save experiment results to file.
    
    Args:
        results: Dictionary of results
        exp_dir: Experiment directory
        name: Filename
    """
    filepath = exp_dir / name
    
    # Convert numpy types for JSON serialization
    results_json = json.dumps(results, default=str)
    
    with open(filepath, 'w') as f:
        f.write(results_json)


def seed_everything(seed: int = 42) -> None:
    """
    Set random seeds for reproducibility.
    
    Args:
        seed: Random seed
    """
    np.random.seed(seed)
    
    try:
        import torch
        torch.manual_seed(seed)
        torch.cuda.manual_seed(seed)
    except ImportError:
        pass
    
    try:
        import tensorflow as tf
        tf.random.set_seed(seed)
    except ImportError:
        pass


def print_system_info() -> None:
    """Print system and library information."""
    import sys
    
    print("=" * 60)
    print("Q-IDS System Information")
    print("=" * 60)
    print(f"Python: {sys.version}")
    
    try:
        import numpy
        print(f"NumPy: {numpy.__version__}")
    except:
        pass
    
    try:
        import sklearn
        print(f"Scikit-Learn: {sklearn.__version__}")
    except:
        pass
    
    try:
        import qiskit
        print(f"Qiskit: {qiskit.__version__}")
    except:
        pass
    
    print("=" * 60)
