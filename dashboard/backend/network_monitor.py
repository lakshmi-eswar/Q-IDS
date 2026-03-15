"""
Network Monitor - Real network traffic monitoring (with scapy)
Supports packet capture and traffic analysis with threat detection
"""

import logging
from typing import Dict, List, Optional, Tuple, Callable
import threading
import time
from datetime import datetime
from collections import defaultdict

logger = logging.getLogger(__name__)


class NetworkMonitor:
    """Monitor real network traffic using scapy with real-time threat detection"""
    
    def __init__(self, interface: Optional[str] = None, packet_count: int = 100):
        """Initialize network monitor"""
        self.packet_count = packet_count
        self.packets = []
        self.flows = {}
        self.monitoring = False
        self.monitor_thread = None
        self._interface = None  # Will be set after scapy loads
        
        # Threat detection thresholds
        self.port_scan_threshold = 10  # ports in 30 seconds
        self.ddos_threshold = 100  # packets per second from single source
        self.suspicious_ports = {23, 135, 139, 445, 1433, 3306, 3389, 5900}  # Telnet, SMB, SQL, RDP, VNC
        
        # Tracking for anomaly detection
        self.connection_tracker = defaultdict(lambda: {"ports": set(), "packets": 0, "last_seen": time.time()})
        self.alert_callback = None
        self.scapy_available = False
        
        try:
            from scapy.all import sniff, IP, TCP, UDP, ICMP, get_if_list, conf
            self.scapy_available = True
            self.sniff = sniff
            self.IP = IP
            self.TCP = TCP
            self.UDP = UDP
            self.ICMP = ICMP
            self.get_if_list = get_if_list
            self.conf = conf
            # Set interface after scapy is loaded
            self._interface = interface or self._get_default_interface()
        except ImportError:
            self.scapy_available = False
            self._interface = interface or "eth0"
            logger.warning("Scapy not available - network monitoring disabled")
    
    @property
    def interface(self) -> str:
        """Get interface name as string"""
        return str(self._interface) if self._interface else "eth0"
    
    @interface.setter
    def interface(self, value):
        """Set interface"""
        self._interface = value
    
    def _get_default_interface(self) -> str:
        """Get default network interface for the system"""
        try:
            from scapy.all import conf
            # conf.iface may be an interface object - convert to string
            return str(conf.iface) if conf.iface else "eth0"
        except:
            return "eth0"  # fallback
    
    def set_alert_callback(self, callback: Callable):
        """Set callback function for generating alerts"""
        self.alert_callback = callback
    
    def get_available_interfaces(self) -> List[Dict]:
        """Get list of available network interfaces with friendly names"""
        if not self.scapy_available:
            return []
        try:
            from scapy.all import IFACES, get_if_list
            import platform
            
            interfaces = []
            
            if platform.system() == "Windows":
                # On Windows, use IFACES to get friendly names
                try:
                    for iface_name, iface_obj in IFACES.items():
                        friendly_name = getattr(iface_obj, 'name', None) or getattr(iface_obj, 'description', None) or iface_name
                        description = getattr(iface_obj, 'description', '') or ''
                        interfaces.append({
                            "id": str(iface_name),
                            "name": friendly_name,
                            "description": description
                        })
                except Exception as e:
                    logger.debug(f"Error getting Windows interfaces: {e}")
                    # Fallback to basic list
                    for iface in get_if_list():
                        interfaces.append({
                            "id": str(iface),
                            "name": str(iface),
                            "description": ""
                        })
            else:
                # On Linux/Mac, interface names are usually friendly
                for iface in get_if_list():
                    interfaces.append({
                        "id": str(iface),
                        "name": str(iface),
                        "description": ""
                    })
            
            return interfaces
        except Exception as e:
            logger.error(f"Error getting interfaces: {e}")
            return []
    
    def start_monitoring(self, interface: Optional[str] = None):
        """Start packet capture in background thread"""
        if not self.scapy_available:
            logger.warning("Cannot start monitoring - scapy not available")
            return False
        
        if interface:
            self.interface = interface
        
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._capture_packets, daemon=True)
        self.monitor_thread.start()
        logger.info(f"Network monitoring started on interface {self.interface}")
        return True
    
    def stop_monitoring(self):
        """Stop packet capture"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        logger.info("Network monitoring stopped")
    
    def _capture_packets(self):
        """Capture packets from network"""
        try:
            self.sniff(
                iface=self.interface,
                prn=self._packet_callback,
                stop_filter=lambda x: not self.monitoring,
                store=False  # Don't store to reduce memory usage
            )
        except Exception as e:
            logger.error(f"Error capturing packets: {e}")
            self.monitoring = False
    
    def _analyze_threat(self, src_ip: str, dst_ip: str, dst_port: Optional[int], protocol: str):
        """Analyze packet for potential threats"""
        current_time = time.time()
        
        # Update connection tracker
        tracker = self.connection_tracker[src_ip]
        tracker["packets"] += 1
        tracker["last_seen"] = current_time
        
        if dst_port:
            tracker["ports"].add(dst_port)
        
        # Port scan detection
        if len(tracker["ports"]) >= self.port_scan_threshold:
            if self.alert_callback:
                self.alert_callback(
                    severity="CRITICAL",
                    alert_type="Port Scan",
                    source_ip=src_ip,
                    dest_ip=dst_ip,
                    description=f"Port scan detected: {src_ip} scanned {len(tracker['ports'])} ports"
                )
            # Reset after alert
            tracker["ports"].clear()
        
        # DDoS detection (high packet rate)
        if tracker["packets"] > self.ddos_threshold:
            if self.alert_callback:
                self.alert_callback(
                    severity="CRITICAL",
                    alert_type="DDoS Attack",
                    source_ip=src_ip,
                    dest_ip=dst_ip,
                    description=f"Potential DDoS: {src_ip} sent {tracker['packets']} packets rapidly"
                )
            tracker["packets"] = 0
        
        # Suspicious port access
        if dst_port and dst_port in self.suspicious_ports:
            if self.alert_callback:
                self.alert_callback(
                    severity="MEDIUM",
                    alert_type="Suspicious Port Access",
                    source_ip=src_ip,
                    dest_ip=dst_ip,
                    description=f"Access to suspicious port {dst_port} ({protocol})"
                )
    
    def _packet_callback(self, packet):
        """Callback for each captured packet"""
        try:
            # Extract flow information
            if self.IP in packet:
                src_ip = packet[self.IP].src
                dst_ip = packet[self.IP].dst
                protocol = packet[self.IP].proto
                dst_port = None
                
                # Get port information
                if self.TCP in packet:
                    protocol_name = "TCP"
                    dst_port = packet[self.TCP].dport
                elif self.UDP in packet:
                    protocol_name = "UDP"
                    dst_port = packet[self.UDP].dport
                elif self.ICMP in packet:
                    protocol_name = "ICMP"
                else:
                    protocol_name = self._get_protocol_name(protocol)
                
                flow_key = f"{src_ip}:{dst_ip}:{protocol}"
                
                if flow_key not in self.flows:
                    self.flows[flow_key] = {
                        "src_ip": src_ip,
                        "dst_ip": dst_ip,
                        "dst_port": dst_port,
                        "protocol": protocol_name,
                        "packets": 0,
                        "bytes": 0,
                        "start_time": time.time()
                    }
                
                self.flows[flow_key]["packets"] += 1
                self.flows[flow_key]["bytes"] += len(packet)
                
                # Analyze for threats
                self._analyze_threat(src_ip, dst_ip, dst_port, protocol_name)
        
        except Exception as e:
            logger.debug(f"Error processing packet: {e}")
    
    def _get_protocol_name(self, proto: int) -> str:
        """Convert protocol number to name"""
        protocol_map = {6: "TCP", 17: "UDP", 1: "ICMP"}
        return protocol_map.get(proto, f"Other({proto})")
    
    def get_flows(self) -> List[Dict]:
        """Get current network flows"""
        flows_list = []
        current_time = time.time()
        
        for flow_key, flow_info in self.flows.items():
            duration = current_time - flow_info["start_time"]
            flows_list.append({
                "source_ip": flow_info["src_ip"],
                "dest_ip": flow_info["dst_ip"],
                "dest_port": flow_info.get("dst_port"),
                "protocol": flow_info["protocol"],
                "packets": flow_info["packets"],
                "bytes": flow_info["bytes"],
                "duration": round(duration, 2),
                "packets_per_sec": round(flow_info["packets"] / max(duration, 1), 2)
            })
        
        return sorted(flows_list, key=lambda x: x["packets"], reverse=True)
    
    def get_statistics(self) -> Dict:
        """Get traffic statistics"""
        total_packets = sum(flow["packets"] for flow in self.flows.values())
        total_bytes = sum(flow["bytes"] for flow in self.flows.values())
        
        protocol_counts = defaultdict(int)
        for flow in self.flows.values():
            protocol_counts[flow["protocol"]] += flow["packets"]
        
        return {
            "total_packets": total_packets,
            "total_bytes": total_bytes,
            "active_flows": len(self.flows),
            "average_packet_size": round(total_bytes / total_packets if total_packets > 0 else 0, 2),
            "protocol_distribution": dict(protocol_counts),
            "monitoring": self.monitoring,
            "interface": str(self.interface) if self.interface else None
        }
    
    def reset(self):
        """Reset captured data"""
        self.packets = []
        self.flows = {}
        self.connection_tracker.clear()
        logger.info("Network monitor reset")

    def is_monitoring(self) -> bool:
        """Check if monitoring is active"""
        return self.monitoring
