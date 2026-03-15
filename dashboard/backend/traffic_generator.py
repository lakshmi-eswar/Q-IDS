"""
Dynamic Traffic Generator - Create realistic network traffic patterns
Supports multiple traffic profiles and protocols
"""

import numpy as np
import random
from typing import Dict, List, Tuple
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class NetworkFlow:
    """Represents a network flow"""
    source_ip: str
    dest_ip: str
    source_port: int
    dest_port: int
    protocol: str
    packets: int
    bytes: int
    duration: float
    anomaly_score: float


class DynamicTrafficGenerator:
    """Generate realistic network traffic patterns"""
    
    def __init__(self, config_manager=None):
        """Initialize traffic generator"""
        self.config_manager = config_manager
        self.subnet_ranges = {
            "internal": "192.168",
            "dmz": "172.16",
            "external": "10.0"
        }
        self.protocols = ["TCP", "UDP", "ICMP", "DNS", "HTTP", "HTTPS"]
        self.common_ports = {
            "TCP": [80, 443, 22, 3306, 5432, 8080, 8443],
            "UDP": [53, 123, 161, 5353],
            "ICMP": [0],
        }
    
    def generate_ip(self, source_type: str = "internal") -> str:
        """Generate realistic IP address"""
        if source_type == "internal":
            return f"192.168.{random.randint(1, 254)}.{random.randint(1, 254)}"
        elif source_type == "dmz":
            return f"172.16.{random.randint(1, 254)}.{random.randint(1, 254)}"
        elif source_type == "external":
            return f"{random.randint(1, 223)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"
        else:
            return "0.0.0.0"
    
    def generate_flow(self, profile: Dict = None, is_malicious: bool = False) -> NetworkFlow:
        """Generate a single network flow"""
        profile = profile or self._get_default_profile()
        
        protocol = random.choices(
            list(profile["protocols"].keys()),
            weights=list(profile["protocols"].values())
        )[0]
        
        # Normal vs malicious patterns
        if is_malicious:
            packets = random.randint(500, 10000)  # Higher packet count
            bytes_data = random.randint(100000, 10000000)  # More data
            duration = random.uniform(1, 30)  # Shorter bursts
            anomaly_score = random.uniform(0.7, 1.0)
            src_type = "external"
        else:
            packets = random.randint(10, 1000)  # Normal packet count
            bytes_data = random.randint(1000, 100000)  # Normal data
            duration = random.uniform(0.1, 300)  # Longer flows
            anomaly_score = random.uniform(0.0, 0.3)
            src_type = random.choice(["internal", "dmz"])
        
        source_ip = self.generate_ip(src_type)
        dest_ip = self.generate_ip(random.choice(["internal", "dmz"]))
        
        # Get port based on protocol
        if protocol in self.common_ports:
            dest_port = random.choice(self.common_ports[protocol])
        else:
            dest_port = random.randint(1024, 65535)
        
        source_port = random.randint(1024, 65535)
        
        return NetworkFlow(
            source_ip=source_ip,
            dest_ip=dest_ip,
            source_port=source_port,
            dest_port=dest_port,
            protocol=protocol,
            packets=packets,
            bytes=bytes_data,
            duration=duration,
            anomaly_score=anomaly_score
        )
    
    def generate_batch(self, count: int = 100, profile: Dict = None, 
                       normal_ratio: float = 0.8) -> List[NetworkFlow]:
        """Generate batch of network flows"""
        profile = profile or self._get_default_profile()
        flows = []
        
        num_malicious = int(count * (1 - normal_ratio))
        
        # Generate normal flows
        for _ in range(count - num_malicious):
            flows.append(self.generate_flow(profile, is_malicious=False))
        
        # Generate malicious flows
        for _ in range(num_malicious):
            flows.append(self.generate_flow(profile, is_malicious=True))
        
        # Shuffle
        random.shuffle(flows)
        
        logger.info(f"Generated {count} flows: {count - num_malicious} normal, {num_malicious} malicious")
        return flows
    
    def generate_attack_pattern(self, attack_type: str, duration_sec: int = 10) -> List[NetworkFlow]:
        """Generate specific attack patterns"""
        flows = []
        
        if attack_type == "DDoS":
            # Many flows from different sources to same target
            target = self.generate_ip("internal")
            for _ in range(100):
                flow = NetworkFlow(
                    source_ip=self.generate_ip("external"),
                    dest_ip=target,
                    source_port=random.randint(1024, 65535),
                    dest_port=80,
                    protocol="TCP",
                    packets=random.randint(1000, 5000),
                    bytes=random.randint(1000000, 50000000),
                    duration=duration_sec,
                    anomaly_score=0.95
                )
                flows.append(flow)
        
        elif attack_type == "PortScan":
            # Sequential port scans
            scanner = self.generate_ip("external")
            target = self.generate_ip("internal")
            for port in range(80, 85):
                flow = NetworkFlow(
                    source_ip=scanner,
                    dest_ip=target,
                    source_port=random.randint(1024, 65535),
                    dest_port=port,
                    protocol="TCP",
                    packets=5,
                    bytes=500,
                    duration=0.5,
                    anomaly_score=0.85
                )
                flows.append(flow)
        
        elif attack_type == "DataExfiltration":
            # Large outbound data transfer
            flow = NetworkFlow(
                source_ip=self.generate_ip("internal"),
                dest_ip=self.generate_ip("external"),
                source_port=random.randint(1024, 65535),
                dest_port=443,
                protocol="TCP",
                packets=random.randint(5000, 50000),
                bytes=random.randint(100000000, 1000000000),
                duration=duration_sec,
                anomaly_score=0.92
            )
            flows.append(flow)
        
        elif attack_type == "BruteForce":
            # Many failed login attempts
            target = self.generate_ip("internal")
            for _ in range(50):
                flow = NetworkFlow(
                    source_ip=self.generate_ip("external"),
                    dest_ip=target,
                    source_port=random.randint(1024, 65535),
                    dest_port=22,
                    protocol="TCP",
                    packets=10,
                    bytes=5000,
                    duration=1,
                    anomaly_score=0.88
                )
                flows.append(flow)
        
        return flows
    
    def _get_default_profile(self) -> Dict:
        """Get default traffic profile"""
        return {
            "pps_min": 100,
            "pps_max": 5000,
            "normal_ratio": 0.8,
            "malicious_ratio": 0.2,
            "protocols": {"TCP": 50, "UDP": 30, "ICMP": 10, "DNS": 10}
        }
    
    def reset_stats(self):
        """Reset generator statistics (called on dashboard refresh)"""
        # No persistent stats to reset in this implementation
        # But this method exists for compatibility with state reset
        logger.info("Traffic generator stats reset")
    
    def flow_to_dict(self, flow: NetworkFlow) -> Dict:
        """Convert flow to dictionary"""
        return {
            "source_ip": flow.source_ip,
            "dest_ip": flow.dest_ip,
            "source_port": flow.source_port,
            "dest_port": flow.dest_port,
            "protocol": flow.protocol,
            "packets": flow.packets,
            "bytes": flow.bytes,
            "duration": round(flow.duration, 2),
            "anomaly_score": round(flow.anomaly_score, 4)
        }
