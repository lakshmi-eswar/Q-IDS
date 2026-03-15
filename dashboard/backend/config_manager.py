"""
Configuration Manager - Persistent storage and management of system settings
Supports SQLite database and JSON file fallback
"""

import json
import sqlite3
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ConfigManager:
    """Manage system configuration with SQLite persistence"""
    
    def __init__(self, db_path: str = "config.db"):
        """Initialize configuration manager"""
        self.db_path = db_path
        self.json_path = "config_backup.json"
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database schema"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create tables
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS config (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    data_type TEXT DEFAULT 'string',
                    description TEXT,
                    last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create alert configuration table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS alert_config (
                    id INTEGER PRIMARY KEY,
                    alert_type TEXT NOT NULL,
                    probability REAL DEFAULT 0.3,
                    enabled INTEGER DEFAULT 1,
                    severity TEXT DEFAULT 'MEDIUM',
                    last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create traffic profile table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS traffic_profiles (
                    id INTEGER PRIMARY KEY,
                    name TEXT UNIQUE NOT NULL,
                    packets_per_sec_min INTEGER DEFAULT 100,
                    packets_per_sec_max INTEGER DEFAULT 5000,
                    normal_traffic_ratio REAL DEFAULT 0.8,
                    malicious_traffic_ratio REAL DEFAULT 0.2,
                    protocol_distribution TEXT DEFAULT '{"TCP": 50, "UDP": 30, "ICMP": 20}',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info(f"Configuration database initialized: {self.db_path}")
            
            # Initialize default configuration if empty
            self._initialize_defaults()
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
    
    def _initialize_defaults(self):
        """Initialize default configuration values"""
        defaults = {
            "packets_per_second_min": ("100", "integer", "Minimum packets per second"),
            "packets_per_second_max": ("5000", "integer", "Maximum packets per second"),
            "connections_active": ("156", "integer", "Active connections count"),
            "alert_simulation_enabled": ("true", "boolean", "Enable alert simulation"),
            "alert_probability": ("0.3", "float", "Probability of alert generation"),
            "model_type": ("QSVM", "string", "Active model type"),
            "network_monitoring": ("false", "boolean", "Enable real network monitoring"),
            "monitoring_interface": ("eth0", "string", "Network interface to monitor"),
            "features_dimension": ("20", "integer", "Feature vector dimension"),
            "traffic_profile": ("balanced", "string", "Current traffic profile"),
        }
        
        for key, (value, dtype, desc) in defaults.items():
            if not self.get(key):
                self.set(key, value, dtype, desc)
    
    def set(self, key: str, value: Any, data_type: str = "string", description: str = "") -> bool:
        """Set configuration value"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO config (key, value, data_type, description, last_modified)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (key, str(value), data_type, description))
            
            conn.commit()
            conn.close()
            logger.info(f"Configuration updated: {key} = {value}")
            self._backup_to_json()
            return True
        except Exception as e:
            logger.error(f"Error setting config {key}: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT value, data_type FROM config WHERE key = ?', (key,))
            result = cursor.fetchone()
            conn.close()
            
            if result:
                value, data_type = result
                return self._parse_value(value, data_type)
            return default
        except Exception as e:
            logger.error(f"Error getting config {key}: {e}")
            return default
    
    def get_all(self) -> Dict[str, Any]:
        """Get all configuration values"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT key, value, data_type FROM config')
            results = cursor.fetchall()
            conn.close()
            
            config = {}
            for key, value, data_type in results:
                config[key] = self._parse_value(value, data_type)
            return config
        except Exception as e:
            logger.error(f"Error getting all config: {e}")
            return {}
    
    def _parse_value(self, value: str, data_type: str) -> Any:
        """Parse value based on data type"""
        try:
            if data_type == "integer":
                return int(value)
            elif data_type == "float":
                return float(value)
            elif data_type == "boolean":
                return value.lower() in ['true', '1', 'yes']
            elif data_type == "json":
                return json.loads(value)
            else:
                return value
        except Exception as e:
            logger.error(f"Error parsing value {value} as {data_type}: {e}")
            return value
    
    def add_alert_config(self, alert_type: str, probability: float = 0.3, severity: str = "MEDIUM") -> bool:
        """Add alert type configuration"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO alert_config (alert_type, probability, severity, last_modified)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ''', (alert_type, probability, severity))
            
            conn.commit()
            conn.close()
            logger.info(f"Alert config added: {alert_type} (prob={probability})")
            return True
        except Exception as e:
            logger.error(f"Error adding alert config: {e}")
            return False
    
    def get_alert_configs(self, enabled_only: bool = True) -> list:
        """Get alert configurations"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if enabled_only:
                cursor.execute('SELECT alert_type, probability, severity FROM alert_config WHERE enabled = 1')
            else:
                cursor.execute('SELECT alert_type, probability, severity FROM alert_config')
            
            results = cursor.fetchall()
            conn.close()
            
            return [{"type": r[0], "probability": r[1], "severity": r[2]} for r in results]
        except Exception as e:
            logger.error(f"Error getting alert configs: {e}")
            return []
    
    def create_traffic_profile(self, name: str, pps_min: int = 100, pps_max: int = 5000, 
                              normal_ratio: float = 0.8, malicious_ratio: float = 0.2, 
                              protocols: Dict[str, int] = None) -> bool:
        """Create traffic profile"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            protocol_dist = json.dumps(protocols or {"TCP": 50, "UDP": 30, "ICMP": 20})
            
            cursor.execute('''
                INSERT OR REPLACE INTO traffic_profiles 
                (name, packets_per_sec_min, packets_per_sec_max, normal_traffic_ratio, 
                 malicious_traffic_ratio, protocol_distribution, last_modified)
                VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (name, pps_min, pps_max, normal_ratio, malicious_ratio, protocol_dist))
            
            conn.commit()
            conn.close()
            logger.info(f"Traffic profile created: {name}")
            return True
        except Exception as e:
            logger.error(f"Error creating traffic profile: {e}")
            return False
    
    def get_traffic_profile(self, name: str) -> Optional[Dict]:
        """Get traffic profile"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT packets_per_sec_min, packets_per_sec_max, normal_traffic_ratio, 
                       malicious_traffic_ratio, protocol_distribution 
                FROM traffic_profiles WHERE name = ?
            ''', (name,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    "pps_min": result[0],
                    "pps_max": result[1],
                    "normal_ratio": result[2],
                    "malicious_ratio": result[3],
                    "protocols": json.loads(result[4])
                }
            return None
        except Exception as e:
            logger.error(f"Error getting traffic profile: {e}")
            return None
    
    def _backup_to_json(self):
        """Backup configuration to JSON file"""
        try:
            config = self.get_all()
            with open(self.json_path, 'w') as f:
                json.dump(config, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error backing up config to JSON: {e}")


# Global instance
config_manager = ConfigManager()
