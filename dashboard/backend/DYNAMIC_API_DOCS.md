# Q-IDS Dynamic Configuration API Documentation

## Overview
This document describes the new configuration APIs that make the Q-IDS system 100% dynamic. All hardcoded values can now be configured via APIs and persisted in SQLite database.

---

## 1. Configuration Management API

### Get All Configuration
```
GET /api/config
```
Returns all system configuration values.

**Response:**
```json
{
  "packets_per_second_min": 100,
  "packets_per_second_max": 5000,
  "connections_active": 156,
  "alert_simulation_enabled": true,
  "alert_probability": 0.3,
  "model_type": "QSVM",
  "network_monitoring": false
}
```

### Get Specific Configuration
```
GET /api/config/{key}
```
Example: `GET /api/config/packets_per_second_max`

**Response:**
```json
{
  "key": "packets_per_second_max",
  "value": 5000
}
```

### Update Configuration
```
POST /api/config
```
Update a single configuration value.

**Request Body:**
```json
{
  "key": "packets_per_second_max",
  "value": 10000,
  "data_type": "integer",
  "description": "Maximum packets per second for traffic generation"
}
```

**Response:**
```json
{
  "success": true,
  "key": "packets_per_second_max",
  "value": 10000
}
```

### Batch Update Configuration
```
PUT /api/config/batch
```
Update multiple configuration values at once.

**Request Body:**
```json
[
  {
    "key": "alert_probability",
    "value": 0.5,
    "data_type": "float"
  },
  {
    "key": "packets_per_second_max",
    "value": 8000,
    "data_type": "integer"
  }
]
```

---

## 2. Alert Configuration API

### Get All Alert Configurations
```
GET /api/config/alerts
```
Get all configured alert types and their probabilities.

**Response:**
```json
{
  "alerts": [
    {
      "type": "DDoS",
      "probability": 0.3,
      "severity": "CRITICAL"
    },
    {
      "type": "PortScan",
      "probability": 0.2,
      "severity": "HIGH"
    }
  ]
}
```

### Add Alert Configuration
```
POST /api/config/alerts
```
Add or update an alert type configuration.

**Request Body:**
```json
{
  "alert_type": "SQLInjection",
  "probability": 0.15,
  "severity": "HIGH"
}
```

**Response:**
```json
{
  "success": true,
  "alert_type": "SQLInjection"
}
```

---

## 3. Traffic Profile API

### Create Traffic Profile
```
POST /api/config/traffic-profiles
```
Create a custom traffic profile for realistic traffic generation.

**Request Body:**
```json
{
  "name": "heavy_load",
  "packets_per_sec_min": 1000,
  "packets_per_sec_max": 50000,
  "normal_traffic_ratio": 0.7,
  "malicious_traffic_ratio": 0.3,
  "protocols": {
    "TCP": 60,
    "UDP": 25,
    "ICMP": 15
  }
}
```

**Response:**
```json
{
  "success": true,
  "profile": "heavy_load"
}
```

### Get Traffic Profile
```
GET /api/config/traffic-profiles/{name}
```
Example: `GET /api/config/traffic-profiles/heavy_load`

**Response:**
```json
{
  "pps_min": 1000,
  "pps_max": 50000,
  "normal_ratio": 0.7,
  "malicious_ratio": 0.3,
  "protocols": {
    "TCP": 60,
    "UDP": 25,
    "ICMP": 15
  }
}
```

---

## 4. Dynamic Traffic Generation API

### Generate Traffic
```
POST /api/traffic/generate?count=100&profile_name=heavy_load
```
Generate realistic network traffic flows dynamically.

**Query Parameters:**
- `count` (int): Number of flows to generate (default: 100)
- `profile_name` (string): Traffic profile to use (default: default)

**Response:**
```json
{
  "success": true,
  "count": 100,
  "flows": [
    {
      "source_ip": "192.168.45.123",
      "dest_ip": "172.16.12.45",
      "source_port": 54321,
      "dest_port": 443,
      "protocol": "TCP",
      "packets": 245,
      "bytes": 98765,
      "duration": 45.2,
      "anomaly_score": 0.15
    }
  ]
}
```

### Generate Attack Pattern
```
POST /api/traffic/attack?attack_type=DDoS&duration=10
```
Generate specific attack patterns for testing detection.

**Query Parameters:**
- `attack_type` (string): Type of attack (DDoS, PortScan, DataExfiltration, BruteForce)
- `duration` (int): Attack duration in seconds

**Attack Types:**
- **DDoS**: Multiple external sources flooding single target
- **PortScan**: Sequential port scanning on target
- **DataExfiltration**: Large outbound data transfer
- **BruteForce**: Multiple failed login attempts

**Response:**
```json
{
  "success": true,
  "attack_type": "DDoS",
  "flows": [
    {
      "source_ip": "203.45.67.89",
      "dest_ip": "192.168.1.1",
      "protocol": "TCP",
      "packets": 2500,
      "bytes": 5000000,
      "duration": 10,
      "anomaly_score": 0.95
    }
  ]
}
```

---

## 5. Network Monitoring API

### Start Network Monitoring
```
POST /api/monitor/start?interface=eth0
```
Start real network traffic monitoring using scapy.

**Query Parameters:**
- `interface` (string): Network interface to monitor (default: eth0)

**Response:**
```json
{
  "success": true,
  "interface": "eth0"
}
```

### Stop Network Monitoring
```
POST /api/monitor/stop
```
Stop network monitoring.

**Response:**
```json
{
  "success": true
}
```

### Get Monitoring Status
```
GET /api/monitor/status
```
Get current monitoring status.

**Response:**
```json
{
  "monitoring": true,
  "interface": "eth0",
  "available": true
}
```

### Get Monitor Statistics
```
GET /api/monitor/statistics
```
Get network traffic statistics from monitoring.

**Response:**
```json
{
  "total_packets": 45632,
  "total_bytes": 123456789,
  "active_flows": 45,
  "average_packet_size": 2702,
  "packets_per_second": 1023.4
}
```

### Get Traffic Flows
```
GET /api/traffic/flows?limit=100&source=monitor
```
Get traffic flows from monitoring or generated.

**Query Parameters:**
- `limit` (int): Max flows to return (default: 100)
- `source` (string): Source type - "monitor" for real traffic, "generated" for synthetic

**Response:**
```json
{
  "flows": [...],
  "source": "monitor"
}
```

---

## 6. Updated Live Traffic Endpoint

### Get Live Traffic
```
GET /api/traffic/live
```
Returns live traffic metrics with dynamic values.

**Response:**
```json
{
  "timestamp": "2026-01-20T09:30:45.123456",
  "packets_per_second": 3456,
  "connections_active": 89,
  "anomalies_detected": 5,
  "configuration": {
    "pps_range": "100-5000",
    "alert_probability": 0.3,
    "monitoring_enabled": false
  }
}
```

---

## Configuration Persistence

All configurations are stored in SQLite database (`config.db`) with automatic JSON backup (`config_backup.json`).

### Stored Configuration Types:
- **string**: Text values
- **integer**: Whole numbers
- **float**: Decimal numbers
- **boolean**: True/False values
- **json**: Complex JSON objects

---

## Example Usage Scenarios

### Scenario 1: Change Alert Probability
```bash
curl -X POST http://localhost:8000/api/config \
  -H "Content-Type: application/json" \
  -d '{
    "key": "alert_probability",
    "value": 0.5,
    "data_type": "float",
    "description": "Increase alert generation probability"
  }'
```

### Scenario 2: Create Custom Traffic Profile
```bash
curl -X POST http://localhost:8000/api/config/traffic-profiles \
  -H "Content-Type: application/json" \
  -d '{
    "name": "peak_hours",
    "packets_per_sec_min": 5000,
    "packets_per_sec_max": 50000,
    "normal_traffic_ratio": 0.75,
    "malicious_traffic_ratio": 0.25
  }'
```

### Scenario 3: Generate DDoS Traffic
```bash
curl -X POST "http://localhost:8000/api/traffic/attack?attack_type=DDoS&duration=10"
```

### Scenario 4: Start Real Network Monitoring
```bash
curl -X POST "http://localhost:8000/api/monitor/start?interface=eth0"
```

---

## Database Schema

### config table
```sql
CREATE TABLE config (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL,
  data_type TEXT DEFAULT 'string',
  description TEXT,
  last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### alert_config table
```sql
CREATE TABLE alert_config (
  id INTEGER PRIMARY KEY,
  alert_type TEXT NOT NULL,
  probability REAL DEFAULT 0.3,
  enabled INTEGER DEFAULT 1,
  severity TEXT DEFAULT 'MEDIUM',
  last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### traffic_profiles table
```sql
CREATE TABLE traffic_profiles (
  id INTEGER PRIMARY KEY,
  name TEXT UNIQUE NOT NULL,
  packets_per_sec_min INTEGER DEFAULT 100,
  packets_per_sec_max INTEGER DEFAULT 5000,
  normal_traffic_ratio REAL DEFAULT 0.8,
  malicious_traffic_ratio REAL DEFAULT 0.2,
  protocol_distribution TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

---

## Features Enabled by Configuration APIs

✅ **100% Dynamic System** - No more hardcoded values  
✅ **Persistent Storage** - All settings saved to database  
✅ **Real-time Updates** - Changes apply immediately  
✅ **Multiple Profiles** - Support custom traffic patterns  
✅ **Network Monitoring** - Real packet capture support  
✅ **Attack Simulation** - Generate specific attack types  
✅ **Batch Operations** - Update multiple configs at once  
✅ **JSON Backup** - Automatic configuration backup  

---

## Interactive API Documentation

Visit: `http://localhost:8000/docs` for interactive Swagger UI with all endpoints!
