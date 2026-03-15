"""
Dataset loader for NSL-KDD, CIC-IDS2017, and UNSW-NB15 datasets.
Supports loading and preprocessing of standard IDS benchmark datasets.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class DatasetLoader:
    """Load and manage IDS benchmark datasets."""
    
    # NSL-KDD dataset columns
    NSL_KDD_COLUMNS = [
        'duration', 'protocol_type', 'service', 'flag', 'src_bytes', 'dst_bytes',
        'land', 'wrong_fragment', 'urgent', 'hot', 'num_failed_logins',
        'logged_in', 'num_compromised', 'root_shell', 'su_attempted',
        'num_root', 'num_file_creations', 'num_shells', 'num_access_files',
        'num_outbound_cmds', 'is_host_login', 'is_guest_login', 'count',
        'srv_count', 'serror_rate', 'srv_serror_rate', 'rerror_rate',
        'srv_rerror_rate', 'same_srv_rate', 'diff_srv_rate', 'srv_diff_host_rate',
        'dst_host_count', 'dst_host_srv_count', 'dst_host_same_srv_rate',
        'dst_host_diff_srv_rate', 'dst_host_same_src_port_rate',
        'dst_host_srv_diff_host_rate', 'dst_host_serror_rate',
        'dst_host_srv_serror_rate', 'dst_host_rerror_rate',
        'dst_host_srv_rerror_rate', 'label'
    ]
    
    ATTACK_CATEGORIES = {
        'normal': 0,
        'dos': 1,
        'probe': 2,
        'r2l': 3,
        'u2r': 4
    }
    
    def __init__(self, data_dir: str = "data"):
        """
        Initialize dataset loader.
        
        Args:
            data_dir: Directory containing dataset files
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
    def load_nsl_kdd(
        self,
        train_file: str = "KDDTrain+.txt",
        test_file: str = "KDDTest+.txt"
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Load NSL-KDD dataset.
        
        Args:
            train_file: Path to training set
            test_file: Path to test set
            
        Returns:
            Tuple of (X_train, X_test) DataFrames
        """
        train_path = self.data_dir / train_file
        test_path = self.data_dir / test_file
        
        if not train_path.exists() or not test_path.exists():
            logger.warning(f"NSL-KDD files not found in {self.data_dir}")
            logger.info("Please download from: https://www.unb.ca/cic/datasets/nsl-kdd/")
            return None, None
        
        X_train = pd.read_csv(train_path, names=self.NSL_KDD_COLUMNS, header=None)
        X_test = pd.read_csv(test_path, names=self.NSL_KDD_COLUMNS, header=None)
        
        logger.info(f"Loaded NSL-KDD: train={X_train.shape}, test={X_test.shape}")
        return X_train, X_test
    
    def load_cic_ids2017(
        self,
        filepath: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Load CIC-IDS2017 dataset.
        
        Args:
            filepath: Path to CIC-IDS2017 CSV file
            
        Returns:
            DataFrame with network flow data
        """
        if filepath is None:
            filepath = self.data_dir / "CIC_IDS2017.csv"
        
        if not Path(filepath).exists():
            logger.warning(f"CIC-IDS2017 file not found at {filepath}")
            logger.info("Please download from: https://www.unb.ca/cic/datasets/ids-2017/")
            return None
        
        df = pd.read_csv(filepath)
        logger.info(f"Loaded CIC-IDS2017: shape={df.shape}")
        return df
    
    def load_unsw_nb15(
        self,
        filepath: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Load UNSW-NB15 dataset.
        
        Args:
            filepath: Path to UNSW-NB15 CSV file
            
        Returns:
            DataFrame with network flow data
        """
        if filepath is None:
            filepath = self.data_dir / "UNSW_NB15.csv"
        
        if not Path(filepath).exists():
            logger.warning(f"UNSW-NB15 file not found at {filepath}")
            logger.info("Please download from: https://www.unsw.adfa.edu.au/unsw-canberra-cyber/cybersecurity/UNSW-NB15-Datasets/")
            return None
        
        df = pd.read_csv(filepath)
        logger.info(f"Loaded UNSW-NB15: shape={df.shape}")
        return df
    
    def load_synthetic_dataset(
        self,
        n_samples: int = 10000,
        n_features: int = 20,
        n_malicious_ratio: float = 0.2,
        random_state: int = 42
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate synthetic dataset for testing and development.
        
        Args:
            n_samples: Number of samples
            n_features: Number of features
            n_malicious_ratio: Ratio of malicious samples
            random_state: Random seed
            
        Returns:
            Tuple of (X, y) where X is feature matrix, y is labels
        """
        np.random.seed(random_state)
        
        # Normal traffic (class 0)
        n_normal = int(n_samples * (1 - n_malicious_ratio))
        X_normal = np.random.normal(loc=0.5, scale=0.3, size=(n_normal, n_features))
        X_normal = np.clip(X_normal, 0, 1)
        
        # Malicious traffic (class 1)
        n_malicious = n_samples - n_normal
        X_malicious = np.random.normal(loc=-0.3, scale=0.4, size=(n_malicious, n_features))
        X_malicious = np.clip(X_malicious, 0, 1)
        
        # Combine
        X = np.vstack([X_normal, X_malicious])
        y = np.hstack([np.zeros(n_normal), np.ones(n_malicious)])
        
        # Shuffle
        indices = np.random.permutation(len(X))
        X, y = X[indices], y[indices]
        
        logger.info(f"Generated synthetic dataset: X.shape={X.shape}, y.shape={y.shape}")
        return X, y
    
    @staticmethod
    def encode_categorical_features(df: pd.DataFrame) -> pd.DataFrame:
        """
        Encode categorical features using label encoding.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with encoded categorical features
        """
        df_encoded = df.copy()
        
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            df_encoded[col] = pd.factorize(df_encoded[col])[0]
        
        logger.info(f"Encoded {len(categorical_cols)} categorical features")
        return df_encoded


# Convenience functions
def load_synthetic_data(
    n_samples: int = 10000,
    n_features: int = 20,
    malicious_ratio: float = 0.2
) -> Tuple[np.ndarray, np.ndarray]:
    """Load synthetic IDS dataset for quick prototyping."""
    loader = DatasetLoader()
    return loader.load_synthetic_dataset(
        n_samples=n_samples,
        n_features=n_features,
        n_malicious_ratio=malicious_ratio
    )
