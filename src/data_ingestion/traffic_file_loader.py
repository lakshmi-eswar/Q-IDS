"""
Traffic File Loader - Load and process network traffic files for threat detection.
Supports PCAP, CSV, and JSON formats.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Tuple, Optional, Dict, List
import logging
import json

logger = logging.getLogger(__name__)


class TrafficFileLoader:
    """Load network traffic from various file formats."""
    
    def __init__(self):
        """Initialize traffic file loader."""
        self.supported_formats = ['.pcap', '.pcapng', '.csv', '.json', '.txt']
    
    def load_from_csv(
        self,
        filepath: str,
        feature_columns: Optional[List[str]] = None,
        label_column: Optional[str] = None
    ) -> Tuple[np.ndarray, Optional[np.ndarray]]:
        """
        Load network traffic from CSV file.
        
        Args:
            filepath: Path to CSV file
            feature_columns: List of column names to use as features
            label_column: Column name for labels (if available)
            
        Returns:
            Tuple of (X, y) where X is features, y is labels (or None)
        """
        logger.info(f"Loading traffic from CSV: {filepath}")
        
        df = pd.read_csv(filepath)
        logger.info(f"Loaded {len(df)} network flows from CSV")
        
        # If no columns specified, use all numeric columns
        if feature_columns is None:
            # Exclude label columns
            exclude_cols = ['label', 'Label', 'class', 'Class', 'attack', 'Attack']
            if label_column:
                exclude_cols.append(label_column)
            
            feature_columns = df.select_dtypes(include=[np.number]).columns.tolist()
            feature_columns = [col for col in feature_columns if col not in exclude_cols]
        
        # Extract features
        X = df[feature_columns].values
        
        # Extract labels if available
        y = None
        if label_column and label_column in df.columns:
            y = self._encode_labels(df[label_column])
        
        logger.info(f"Extracted features: {X.shape}, Labels: {y.shape if y is not None else 'None'}")
        return X, y
    
    def load_from_json(
        self,
        filepath: str,
        feature_keys: Optional[List[str]] = None
    ) -> Tuple[np.ndarray, Optional[np.ndarray]]:
        """
        Load network traffic from JSON file.
        
        Args:
            filepath: Path to JSON file
            feature_keys: List of keys to extract as features
            
        Returns:
            Tuple of (X, y)
        """
        logger.info(f"Loading traffic from JSON: {filepath}")
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        # Handle different JSON structures
        if isinstance(data, list):
            # List of flow objects
            flows = data
        elif isinstance(data, dict) and 'flows' in data:
            # Nested structure
            flows = data['flows']
        else:
            raise ValueError("Unsupported JSON structure")
        
        # Extract features
        if feature_keys is None:
            # Auto-detect numeric keys from first flow
            first_flow = flows[0]
            feature_keys = [k for k, v in first_flow.items() 
                          if isinstance(v, (int, float)) and k not in ['label', 'class']]
        
        X = []
        y = []
        
        for flow in flows:
            features = [flow.get(key, 0) for key in feature_keys]
            X.append(features)
            
            # Extract label if available
            label = flow.get('label', flow.get('class', None))
            if label is not None:
                y.append(1 if str(label).lower() != 'normal' else 0)
        
        X = np.array(X)
        y = np.array(y) if y else None
        
        logger.info(f"Loaded {len(flows)} flows from JSON")
        return X, y
    
    def load_from_pcap(
        self,
        filepath: str,
        max_packets: int = 10000
    ) -> Tuple[np.ndarray, Optional[np.ndarray]]:
        """
        Load network traffic from PCAP file.
        Requires scapy library.
        
        Args:
            filepath: Path to PCAP file
            max_packets: Maximum number of packets to process
            
        Returns:
            Tuple of (X, y)
        """
        try:
            from scapy.all import rdpcap, IP, TCP, UDP, ICMP
        except ImportError:
            logger.error("scapy not installed. Install with: pip install scapy")
            raise ImportError("scapy is required for PCAP file processing")
        
        logger.info(f"Loading traffic from PCAP: {filepath}")
        
        # Read PCAP file
        packets = rdpcap(filepath)
        logger.info(f"Read {len(packets)} packets from PCAP")
        
        # Limit packets
        if len(packets) > max_packets:
            logger.warning(f"Limiting to {max_packets} packets")
            packets = packets[:max_packets]
        
        # Extract features from packets
        flows = self._extract_features_from_packets(packets)
        
        # Convert to numpy array
        X = np.array([list(flow.values()) for flow in flows])
        
        logger.info(f"Extracted features from {len(flows)} flows")
        return X, None  # No labels in raw PCAP
    
    def _extract_features_from_packets(self, packets) -> List[Dict]:
        """
        Extract statistical features from packet list.
        
        Args:
            packets: List of scapy packets
            
        Returns:
            List of feature dictionaries
        """
        from scapy.all import IP, TCP, UDP, ICMP
        
        # Group packets by flow (src_ip, dst_ip, src_port, dst_port, protocol)
        flows = {}
        
        for pkt in packets:
            if IP in pkt:
                # Extract flow identifier
                src_ip = pkt[IP].src
                dst_ip = pkt[IP].dst
                protocol = pkt[IP].proto
                
                src_port = pkt[TCP].sport if TCP in pkt else (pkt[UDP].sport if UDP in pkt else 0)
                dst_port = pkt[TCP].dport if TCP in pkt else (pkt[UDP].dport if UDP in pkt else 0)
                
                flow_id = (src_ip, dst_ip, src_port, dst_port, protocol)
                
                if flow_id not in flows:
                    flows[flow_id] = {
                        'packets': [],
                        'bytes': 0,
                        'duration': 0,
                        'protocol': protocol,
                        'src_port': src_port,
                        'dst_port': dst_port
                    }
                
                flows[flow_id]['packets'].append(pkt)
                flows[flow_id]['bytes'] += len(pkt)
        
        # Extract statistical features for each flow
        flow_features = []
        
        for flow_id, flow_data in flows.items():
            packets = flow_data['packets']
            
            if len(packets) == 0:
                continue
            
            # Calculate features
            features = {
                'packet_count': len(packets),
                'total_bytes': flow_data['bytes'],
                'avg_packet_size': flow_data['bytes'] / len(packets),
                'protocol': flow_data['protocol'],
                'src_port': flow_data['src_port'],
                'dst_port': flow_data['dst_port'],
                'duration': (packets[-1].time - packets[0].time) if len(packets) > 1 else 0,
                'packets_per_second': len(packets) / max((packets[-1].time - packets[0].time), 0.001),
                'bytes_per_second': flow_data['bytes'] / max((packets[-1].time - packets[0].time), 0.001),
                'min_packet_size': min(len(pkt) for pkt in packets),
                'max_packet_size': max(len(pkt) for pkt in packets),
            }
            
            # Add TCP-specific features
            tcp_packets = [pkt for pkt in packets if TCP in pkt]
            if tcp_packets:
                features['tcp_flags_syn'] = sum(1 for pkt in tcp_packets if pkt[TCP].flags & 0x02)
                features['tcp_flags_ack'] = sum(1 for pkt in tcp_packets if pkt[TCP].flags & 0x10)
                features['tcp_flags_fin'] = sum(1 for pkt in tcp_packets if pkt[TCP].flags & 0x01)
                features['tcp_flags_rst'] = sum(1 for pkt in tcp_packets if pkt[TCP].flags & 0x04)
            else:
                features['tcp_flags_syn'] = 0
                features['tcp_flags_ack'] = 0
                features['tcp_flags_fin'] = 0
                features['tcp_flags_rst'] = 0
            
            flow_features.append(features)
        
        return flow_features
    
    def _encode_labels(self, labels: pd.Series) -> np.ndarray:
        """
        Encode labels to binary (0=normal, 1=attack).
        
        Args:
            labels: Series of labels
            
        Returns:
            Binary encoded labels
        """
        # Convert to string and lowercase
        labels_str = labels.astype(str).str.lower().str.strip()
        
        # Map to binary (normal=0, anything else=1)
        encoded = (labels_str != 'normal').astype(int)
        
        logger.info(f"Encoded labels: {sum(encoded == 0)} normal, {sum(encoded == 1)} attacks")
        return encoded.values
    
    def auto_detect_format(self, filepath: str) -> str:
        """
        Auto-detect file format from extension.
        
        Args:
            filepath: Path to file
            
        Returns:
            Format string ('csv', 'json', 'pcap')
        """
        ext = Path(filepath).suffix.lower()
        
        if ext in ['.csv', '.txt']:
            return 'csv'
        elif ext == '.json':
            return 'json'
        elif ext in ['.pcap', '.pcapng']:
            return 'pcap'
        else:
            raise ValueError(f"Unsupported file format: {ext}")
    
    def load_traffic_file(
        self,
        filepath: str,
        file_format: Optional[str] = None,
        **kwargs
    ) -> Tuple[np.ndarray, Optional[np.ndarray]]:
        """
        Load traffic file with auto-detection.
        
        Args:
            filepath: Path to traffic file
            file_format: Format override ('csv', 'json', 'pcap')
            **kwargs: Additional arguments for specific loaders
            
        Returns:
            Tuple of (X, y)
        """
        if not Path(filepath).exists():
            raise FileNotFoundError(f"Traffic file not found: {filepath}")
        
        # Auto-detect format if not specified
        if file_format is None:
            file_format = self.auto_detect_format(filepath)
        
        logger.info(f"Loading traffic file: {filepath} (format: {file_format})")
        
        # Load based on format
        if file_format == 'csv':
            return self.load_from_csv(filepath, **kwargs)
        elif file_format == 'json':
            return self.load_from_json(filepath, **kwargs)
        elif file_format == 'pcap':
            return self.load_from_pcap(filepath, **kwargs)
        else:
            raise ValueError(f"Unsupported format: {file_format}")


# Convenience function
def load_traffic_file(filepath: str, **kwargs) -> Tuple[np.ndarray, Optional[np.ndarray]]:
    """
    Load network traffic file for threat detection.
    
    Args:
        filepath: Path to traffic file (CSV, JSON, or PCAP)
        **kwargs: Additional arguments
        
    Returns:
        Tuple of (X, y) where X is features, y is labels (or None)
    
    Example:
        >>> X, y = load_traffic_file('network_traffic.csv')
        >>> X, y = load_traffic_file('capture.pcap')
    """
    loader = TrafficFileLoader()
    return loader.load_traffic_file(filepath, **kwargs)
