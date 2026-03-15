"""
Real-time detection and alerting module for Q-IDS.
Implements detection pipeline and alert generation.
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import logging
from datetime import datetime
from enum import Enum
import json
from pathlib import Path

logger = logging.getLogger(__name__)


class AlertLevel(Enum):
    """Alert severity levels."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Alert:
    """Represents a security alert."""
    
    def __init__(
        self,
        alert_id: str,
        level: AlertLevel,
        message: str,
        timestamp: Optional[datetime] = None,
        features: Optional[Dict[str, float]] = None,
        model_confidence: float = 0.0
    ):
        """
        Initialize alert.
        
        Args:
            alert_id: Unique alert identifier
            level: Severity level
            message: Alert message
            timestamp: Alert timestamp
            features: Features that triggered alert
            model_confidence: Model confidence score
        """
        self.alert_id = alert_id
        self.level = level
        self.message = message
        self.timestamp = timestamp or datetime.now()
        self.features = features or {}
        self.model_confidence = model_confidence
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'alert_id': self.alert_id,
            'level': self.level.value,
            'message': self.message,
            'timestamp': self.timestamp.isoformat(),
            'features': self.features,
            'confidence': self.model_confidence
        }
    
    def __str__(self) -> str:
        """String representation."""
        return (f"[{self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}] "
                f"{self.level.value}: {self.message} (confidence: {self.model_confidence:.2%})")


class DetectionPipeline:
    """Real-time detection pipeline."""
    
    def __init__(
        self,
        model: Any,
        preprocessor: Any,
        threshold: float = 0.5,
        feature_names: Optional[List[str]] = None
    ):
        """
        Initialize detection pipeline.
        
        Args:
            model: Trained classification model
            preprocessor: Feature preprocessor
            threshold: Decision threshold (>= threshold -> attack)
            feature_names: Names of features
        """
        self.model = model
        self.preprocessor = preprocessor
        self.threshold = threshold
        self.feature_names = feature_names or []
        self.alert_counter = 0
    
    def detect(
        self,
        X: np.ndarray,
        return_confidence: bool = True
    ) -> Tuple[np.ndarray, Optional[np.ndarray]]:
        """
        Detect anomalies in traffic features.
        
        Args:
            X: Feature matrix
            return_confidence: Whether to return confidence scores
            
        Returns:
            Tuple of (predictions, confidences)
        """
        # Preprocess
        X_processed = self.preprocessor.transform(X)
        
        # Predict
        predictions = self.model.predict(X_processed)
        
        # Get confidence scores
        if return_confidence:
            confidences = self.model.predict_proba(X_processed)[:, 1]
            return predictions, confidences
        
        return predictions, None
    
    def detect_batch(
        self,
        X_batch: np.ndarray,
        flow_ids: Optional[List[str]] = None
    ) -> List[Tuple[str, bool, float]]:
        """
        Detect anomalies in a batch of flows.
        
        Args:
            X_batch: Batch of features
            flow_ids: Optional flow identifiers
            
        Returns:
            List of (flow_id, is_anomalous, confidence) tuples
        """
        predictions, confidences = self.detect(X_batch)
        
        results = []
        for i, (pred, conf) in enumerate(zip(predictions, confidences)):
            flow_id = flow_ids[i] if flow_ids else f"flow_{i}"
            is_anomalous = pred == 1
            results.append((flow_id, is_anomalous, conf))
        
        return results
    
    def generate_alert(
        self,
        flow_id: str,
        features: np.ndarray,
        confidence: float,
        feature_names: Optional[List[str]] = None
    ) -> Optional[Alert]:
        """
        Generate alert for detected anomaly.
        
        Args:
            flow_id: Flow identifier
            features: Feature vector
            confidence: Model confidence
            feature_names: Names of features
            
        Returns:
            Alert object or None
        """
        if confidence < self.threshold:
            return None
        
        self.alert_counter += 1
        alert_id = f"ALERT_{self.alert_counter:06d}"
        
        # Determine alert level based on confidence
        if confidence >= 0.9:
            level = AlertLevel.CRITICAL
        elif confidence >= 0.75:
            level = AlertLevel.HIGH
        elif confidence >= 0.6:
            level = AlertLevel.MEDIUM
        else:
            level = AlertLevel.LOW
        
        message = f"Anomalous network flow detected: {flow_id}"
        
        # Extract feature details
        feature_dict = {}
        if feature_names:
            for name, value in zip(feature_names, features):
                feature_dict[name] = float(value)
        
        alert = Alert(
            alert_id=alert_id,
            level=level,
            message=message,
            features=feature_dict,
            model_confidence=confidence
        )
        
        logger.warning(str(alert))
        return alert


class RealTimeDetector:
    """Real-time intrusion detection engine."""
    
    def __init__(
        self,
        model: Any,
        preprocessor: Any,
        threshold: float = 0.5,
        alert_log_path: Optional[str] = None
    ):
        """
        Initialize real-time detector.
        
        Args:
            model: Trained model
            preprocessor: Feature preprocessor
            threshold: Detection threshold
            alert_log_path: Path to save alerts
        """
        self.pipeline = DetectionPipeline(model, preprocessor, threshold)
        self.alert_log_path = Path(alert_log_path) if alert_log_path else None
        self.alerts = []
        
        if self.alert_log_path:
            self.alert_log_path.parent.mkdir(parents=True, exist_ok=True)
    
    def process_flow(
        self,
        flow_id: str,
        features: np.ndarray,
        feature_names: Optional[List[str]] = None
    ) -> Optional[Alert]:
        """
        Process single network flow.
        
        Args:
            flow_id: Flow identifier
            features: Feature vector
            feature_names: Names of features
            
        Returns:
            Alert if anomalous, None otherwise
        """
        # Reshape to 2D
        X = features.reshape(1, -1)
        
        # Detect
        predictions, confidences = self.pipeline.detect(X)
        
        if predictions[0] == 1:
            # Generate alert
            alert = self.pipeline.generate_alert(
                flow_id, features, confidences[0], feature_names
            )
            
            if alert:
                self.alerts.append(alert)
                self._log_alert(alert)
            
            return alert
        
        return None
    
    def process_batch(
        self,
        flows: List[Tuple[str, np.ndarray]],
        feature_names: Optional[List[str]] = None
    ) -> List[Alert]:
        """
        Process batch of network flows.
        
        Args:
            flows: List of (flow_id, features) tuples
            feature_names: Names of features
            
        Returns:
            List of generated alerts
        """
        alerts = []
        
        for flow_id, features in flows:
            alert = self.process_flow(flow_id, features, feature_names)
            if alert:
                alerts.append(alert)
        
        return alerts
    
    def _log_alert(self, alert: Alert) -> None:
        """Log alert to file."""
        if not self.alert_log_path:
            return
        
        with open(self.alert_log_path, 'a') as f:
            f.write(json.dumps(alert.to_dict()) + '\n')
    
    def get_alert_summary(self) -> Dict[str, int]:
        """
        Get summary of alerts by level.
        
        Returns:
            Dictionary mapping level -> count
        """
        summary = {level.value: 0 for level in AlertLevel}
        
        for alert in self.alerts:
            summary[alert.level.value] += 1
        
        return summary
    
    def get_alerts(
        self,
        level: Optional[AlertLevel] = None,
        limit: Optional[int] = None
    ) -> List[Alert]:
        """
        Get alerts with optional filtering.
        
        Args:
            level: Filter by alert level
            limit: Maximum number of alerts
            
        Returns:
            List of alerts
        """
        alerts = self.alerts
        
        if level:
            alerts = [a for a in alerts if a.level == level]
        
        if limit:
            alerts = alerts[-limit:]
        
        return alerts


class PolicyEngine:
    """Policy-based alert management."""
    
    def __init__(self):
        """Initialize policy engine."""
        self.policies = {}
        self.blocked_flows = set()
    
    def add_policy(
        self,
        policy_name: str,
        condition: callable,
        action: callable
    ) -> None:
        """
        Add detection policy.
        
        Args:
            policy_name: Name of policy
            condition: Function that evaluates alert
            action: Function that handles alert
        """
        self.policies[policy_name] = {
            'condition': condition,
            'action': action
        }
        logger.info(f"Added policy: {policy_name}")
    
    def evaluate_alert(self, alert: Alert) -> List[str]:
        """
        Evaluate alert against policies.
        
        Args:
            alert: Alert to evaluate
            
        Returns:
            List of triggered policy names
        """
        triggered = []
        
        for policy_name, policy in self.policies.items():
            if policy['condition'](alert):
                policy['action'](alert)
                triggered.append(policy_name)
        
        return triggered
    
    def add_block_policy(self, threshold: float = 0.9) -> None:
        """
        Add automatic blocking policy for high-confidence attacks.
        
        Args:
            threshold: Confidence threshold for blocking
        """
        def condition(alert: Alert) -> bool:
            return alert.model_confidence >= threshold
        
        def action(alert: Alert) -> None:
            self.blocked_flows.add(alert.features.get('src_ip', 'unknown'))
            logger.critical(f"Blocked flow due to high-confidence attack: {alert.alert_id}")
        
        self.add_policy("auto_block", condition, action)
    
    def add_alert_policy(self, min_level: AlertLevel = AlertLevel.HIGH) -> None:
        """
        Add alerting policy for high-severity alerts.
        
        Args:
            min_level: Minimum alert level
        """
        def condition(alert: Alert) -> bool:
            level_values = {
                AlertLevel.LOW: 1,
                AlertLevel.MEDIUM: 2,
                AlertLevel.HIGH: 3,
                AlertLevel.CRITICAL: 4
            }
            return level_values[alert.level] >= level_values[min_level]
        
        def action(alert: Alert) -> None:
            logger.critical(f"HIGH PRIORITY ALERT: {alert}")
        
        self.add_policy("high_alert", condition, action)


def create_default_detector(
    model: Any,
    preprocessor: Any,
    threshold: float = 0.5
) -> RealTimeDetector:
    """
    Create a detector with default policies.
    
    Args:
        model: Trained model
        preprocessor: Feature preprocessor
        threshold: Detection threshold
        
    Returns:
        Configured RealTimeDetector
    """
    detector = RealTimeDetector(model, preprocessor, threshold)
    
    # Add default policies
    policy_engine = PolicyEngine()
    policy_engine.add_block_policy(threshold=0.9)
    policy_engine.add_alert_policy(min_level=AlertLevel.HIGH)
    
    logger.info("Created detector with default policies")
    return detector
