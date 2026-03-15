"""
Preprocessing pipeline for Q-IDS.
Handles feature engineering, scaling, normalization, and dataset preparation.
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split
from sklearn.utils import class_weight
from typing import Tuple, Optional, List
import logging

logger = logging.getLogger(__name__)


class FeatureEngineer:
    """Extract and engineer features from network data."""
    
    def __init__(self):
        """Initialize feature engineer."""
        self.n_features = None
        self.feature_names = None
    
    def extract_features_nsl_kdd(
        self,
        df: pd.DataFrame,
        include_categorical: bool = True
    ) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """
        Extract features from NSL-KDD dataset.
        
        Args:
            df: Raw NSL-KDD DataFrame
            include_categorical: Whether to include categorical features
            
        Returns:
            Tuple of (X, y, feature_names)
        """
        # Separate features and labels
        y = df['label'].copy()
        X = df.drop('label', axis=1).copy()
        
        # Encode categorical features
        categorical_cols = X.select_dtypes(include=['object']).columns.tolist()
        if include_categorical:
            for col in categorical_cols:
                X[col] = pd.factorize(X[col])[0]
        else:
            X = X.drop(categorical_cols, axis=1)
        
        # Encode labels
        y = self._encode_labels(y)
        
        feature_names = X.columns.tolist()
        self.n_features = len(feature_names)
        self.feature_names = feature_names
        
        logger.info(f"Extracted {self.n_features} features from NSL-KDD")
        return X.values, y.values, feature_names
    
    @staticmethod
    def _encode_labels(y: pd.Series) -> pd.Series:
        """Encode labels to binary (normal=0, attack=1)."""
        # Convert to string and lowercase
        y_str = y.astype(str).str.lower().str.strip()
        
        # Map to binary
        y_encoded = (y_str != 'normal').astype(int)
        return y_encoded
    
    def extract_flow_features(
        self,
        df: pd.DataFrame,
        n_top_features: int = 20
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Extract statistical features from network flows.
        
        Args:
            df: DataFrame with flow data
            n_top_features: Number of top features to select
            
        Returns:
            Tuple of (X, feature_names)
        """
        # Select numerical columns
        numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        # Remove label columns
        label_cols = [col for col in df.columns if 'label' in col.lower() or 'class' in col.lower()]
        numerical_cols = [col for col in numerical_cols if col not in label_cols]
        
        # Keep top features
        if len(numerical_cols) > n_top_features:
            # Select features with highest variance
            variances = df[numerical_cols].var()
            top_features = variances.nlargest(n_top_features).index.tolist()
            numerical_cols = top_features
        
        X = df[numerical_cols].values
        logger.info(f"Extracted {len(numerical_cols)} flow features")
        return X, numerical_cols


class DataPreprocessor:
    """Preprocess features for quantum and classical models."""
    
    def __init__(self, scaling_method: str = "minmax"):
        """
        Initialize preprocessor.
        
        Args:
            scaling_method: 'minmax' or 'standard'
        """
        self.scaling_method = scaling_method
        
        if scaling_method == "minmax":
            self.scaler = MinMaxScaler()
        elif scaling_method == "standard":
            self.scaler = StandardScaler()
        else:
            raise ValueError(f"Unknown scaling method: {scaling_method}")
        
        self.pca = None
        self.n_components = None
    
    def fit(self, X: np.ndarray) -> None:
        """
        Fit preprocessor on training data.
        
        Args:
            X: Training feature matrix
        """
        self.scaler.fit(X)
        logger.info(f"Fitted {self.scaling_method} scaler on {X.shape[0]} samples")
    
    def transform(self, X: np.ndarray) -> np.ndarray:
        """
        Transform features.
        
        Args:
            X: Feature matrix
            
        Returns:
            Scaled/normalized features
        """
        return self.scaler.transform(X)
    
    def fit_transform(self, X: np.ndarray) -> np.ndarray:
        """
        Fit and transform in one step.
        
        Args:
            X: Feature matrix
            
        Returns:
            Scaled/normalized features
        """
        return self.scaler.fit_transform(X)
    
    def apply_pca(
        self,
        X: np.ndarray,
        n_components: int = 16,
        fit: bool = True
    ) -> np.ndarray:
        """
        Apply PCA for dimensionality reduction.
        
        Args:
            X: Feature matrix
            n_components: Number of PCA components
            fit: Whether to fit PCA
            
        Returns:
            PCA-transformed features
        """
        if fit:
            self.pca = PCA(n_components=min(n_components, X.shape[1]))
            X_pca = self.pca.fit_transform(X)
            self.n_components = n_components
            explained_var = sum(self.pca.explained_variance_ratio_)
            logger.info(f"Applied PCA: {X.shape[1]} -> {n_components} features "
                       f"({explained_var:.2%} variance explained)")
        else:
            if self.pca is None:
                raise ValueError("PCA not fitted. Call apply_pca with fit=True first.")
            X_pca = self.pca.transform(X)
        
        return X_pca
    
    def handle_missing_values(
        self,
        X: np.ndarray,
        strategy: str = "mean"
    ) -> np.ndarray:
        """
        Handle missing values in feature matrix.
        
        Args:
            X: Feature matrix
            strategy: 'mean', 'median', or 'drop'
            
        Returns:
            Feature matrix with missing values handled
        """
        if strategy == "mean":
            X_filled = X.copy()
            col_means = np.nanmean(X, axis=0)
            for i in range(X.shape[1]):
                X_filled[np.isnan(X[:, i]), i] = col_means[i]
            logger.info("Handled missing values using mean imputation")
        elif strategy == "median":
            X_filled = X.copy()
            col_medians = np.nanmedian(X, axis=0)
            for i in range(X.shape[1]):
                X_filled[np.isnan(X[:, i]), i] = col_medians[i]
            logger.info("Handled missing values using median imputation")
        elif strategy == "drop":
            mask = ~np.isnan(X).any(axis=1)
            X_filled = X[mask]
            logger.info(f"Dropped {(~mask).sum()} rows with missing values")
        else:
            raise ValueError(f"Unknown strategy: {strategy}")
        
        return X_filled
    
    @staticmethod
    def normalize_for_quantum(
        X: np.ndarray,
        feature_range: Tuple[float, float] = (0, 1)
    ) -> np.ndarray:
        """
        Normalize features to quantum encoding range (typically [0, π] or [0, 2π]).
        
        Args:
            X: Feature matrix (assumed to be in [0, 1])
            feature_range: Target range for quantum encoding
            
        Returns:
            Features normalized to quantum range
        """
        min_val, max_val = feature_range
        X_normalized = X * (max_val - min_val) + min_val
        logger.info(f"Normalized features to quantum range [{min_val}, {max_val}]")
        return X_normalized


class DatasetSplitter:
    """Split and balance datasets for training and evaluation."""
    
    @staticmethod
    def train_test_split(
        X: np.ndarray,
        y: np.ndarray,
        test_size: float = 0.2,
        random_state: int = 42,
        stratify: bool = True
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Split dataset into train and test sets.
        
        Args:
            X: Feature matrix
            y: Labels
            test_size: Fraction of data to use for testing
            random_state: Random seed
            stratify: Whether to stratify by class
            
        Returns:
            Tuple of (X_train, X_test, y_train, y_test)
        """
        stratify_arg = y if stratify else None
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=test_size,
            random_state=random_state,
            stratify=stratify_arg
        )
        
        logger.info(f"Split dataset: train={X_train.shape}, test={X_test.shape}")
        return X_train, X_test, y_train, y_test
    
    @staticmethod
    def balance_dataset(
        X: np.ndarray,
        y: np.ndarray,
        strategy: str = "undersample",
        random_state: int = 42
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Balance imbalanced dataset.
        
        Args:
            X: Feature matrix
            y: Labels
            strategy: 'undersample', 'oversample', or 'weighted'
            random_state: Random seed
            
        Returns:
            Tuple of (X_balanced, y_balanced)
        """
        np.random.seed(random_state)
        
        if strategy == "undersample":
            # Undersample majority class
            minority_indices = np.where(y == 1)[0]
            majority_indices = np.where(y == 0)[0]
            
            n_minority = len(minority_indices)
            sampled_majority = np.random.choice(
                majority_indices, size=n_minority, replace=False
            )
            
            indices = np.concatenate([minority_indices, sampled_majority])
            X_balanced = X[indices]
            y_balanced = y[indices]
            
            logger.info(f"Undersampled: {len(X)} -> {len(X_balanced)} samples")
            
        elif strategy == "oversample":
            # Oversample minority class
            minority_indices = np.where(y == 1)[0]
            majority_indices = np.where(y == 0)[0]
            
            n_majority = len(majority_indices)
            sampled_minority = np.random.choice(
                minority_indices, size=n_majority, replace=True
            )
            
            indices = np.concatenate([majority_indices, sampled_minority])
            X_balanced = X[indices]
            y_balanced = y[indices]
            
            logger.info(f"Oversampled: {len(X)} -> {len(X_balanced)} samples")
            
        elif strategy == "weighted":
            X_balanced, y_balanced = X, y
            logger.info("Using weighted loss (no resampling)")
        else:
            raise ValueError(f"Unknown strategy: {strategy}")
        
        # Shuffle
        indices = np.random.permutation(len(X_balanced))
        X_balanced = X_balanced[indices]
        y_balanced = y_balanced[indices]
        
        return X_balanced, y_balanced
    
    @staticmethod
    def get_class_weights(y: np.ndarray) -> dict:
        """
        Compute class weights for imbalanced data.
        
        Args:
            y: Labels
            
        Returns:
            Dictionary mapping class to weight
        """
        classes = np.unique(y)
        weights = class_weight.compute_class_weight('balanced', classes=classes, y=y)
        class_weights = {cls: weight for cls, weight in zip(classes, weights)}
        logger.info(f"Computed class weights: {class_weights}")
        return class_weights


# Convenience function for full preprocessing pipeline
def preprocess_dataset(
    X: np.ndarray,
    y: np.ndarray,
    test_size: float = 0.2,
    apply_pca: bool = False,
    n_pca_components: int = 16,
    balance_strategy: str = "undersample",
    scaling_method: str = "minmax"
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Full preprocessing pipeline.
    
    Args:
        X: Feature matrix
        y: Labels
        test_size: Test set fraction
        apply_pca: Whether to apply PCA
        n_pca_components: Number of PCA components
        balance_strategy: Dataset balancing strategy
        scaling_method: Feature scaling method
        
    Returns:
        Tuple of (X_train, X_test, y_train, y_test)
    """
    # Initialize preprocessor
    preprocessor = DataPreprocessor(scaling_method=scaling_method)
    
    # Scale features
    X_scaled = preprocessor.fit_transform(X)
    
    # Apply PCA if requested
    if apply_pca:
        X_scaled = preprocessor.apply_pca(X_scaled, n_components=n_pca_components)
    
    # Balance dataset
    splitter = DatasetSplitter()
    X_balanced, y_balanced = splitter.balance_dataset(
        X_scaled, y, strategy=balance_strategy
    )
    
    # Split dataset
    X_train, X_test, y_train, y_test = splitter.train_test_split(
        X_balanced, y_balanced, test_size=test_size
    )
    
    logger.info("Preprocessing pipeline completed")
    return X_train, X_test, y_train, y_test
