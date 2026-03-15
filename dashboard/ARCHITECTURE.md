# Q-IDS Dashboard Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────┐
│                    User Browser                         │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │        React Frontend (React 18 + TS)            │  │
│  │  ┌─────────────┐  ┌──────────────┐  ┌────────┐  │  │
│  │  │ Components  │  │  Pages       │  │ Styles │  │  │
│  │  │ - Cards     │  │ - Dashboard  │  │Tailwind│  │  │
│  │  │ - Charts    │  │ - Alerts     │  │ CSS    │  │  │
│  │  │ - Buttons   │  │ - Quantum    │  │        │  │  │
│  │  │             │  │ - Training   │  │        │  │  │
│  │  └─────────────┘  └──────────────┘  └────────┘  │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
         │                          │
         │ REST API                 │ WebSocket
         │ (HTTP)                   │ (WS)
         ▼                          ▼
┌─────────────────────────────────────────────────────────┐
│              FastAPI Backend Server                     │
│              (localhost:8000)                           │
│                                                         │
│  ┌────────────────────────────────────────────────┐   │
│  │         API Endpoints                          │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐    │   │
│  │  │ /traffic │  │ /alerts  │  │ /model   │    │   │
│  │  └──────────┘  └──────────┘  └──────────┘    │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐    │   │
│  │  │ /quantum │  │ /system  │  │ /train   │    │   │
│  │  └──────────┘  └──────────┘  └──────────┘    │   │
│  └────────────────────────────────────────────────┘   │
│                                                         │
│  ┌────────────────────────────────────────────────┐   │
│  │         WebSocket Handlers                     │   │
│  │  - /ws/live (Real-time traffic & alerts)      │   │
│  │  - Broadcast to connected clients              │   │
│  │  - Auto-reconnect on disconnect                │   │
│  └────────────────────────────────────────────────┘   │
│                                                         │
│  ┌────────────────────────────────────────────────┐   │
│  │    Background Tasks                            │   │
│  │  - Alert simulation (async)                   │   │
│  │  - Data generation                             │   │
│  │  - Metrics aggregation                         │   │
│  └────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
         │
         │ Python Integration Layer
         │
         ▼
┌─────────────────────────────────────────────────────────┐
│           Q-IDS Core Python Modules                     │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  src/data_ingestion/dataset_loader.py            │  │
│  │  - load_synthetic_data()                         │  │
│  │  - load_nsl_kdd()                               │  │
│  │  - load_cic_ids2017()                           │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  src/preprocessing/preprocessor.py               │  │
│  │  - DataPreprocessor (scaling, balancing)         │  │
│  │  - FeatureEngineer                              │  │
│  │  - DatasetSplitter                              │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  src/classical_ml/models.py                      │  │
│  │  - ClassicalSVM                                  │  │
│  │  - RandomForest, MLP                             │  │
│  │  - ModelEvaluator                                │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  src/quantum_core/quantum_kernel.py              │  │
│  │  - QuantumFeatureMap (angle encoding)            │  │
│  │  - QuantumKernel (fidelity-based)                │  │
│  │  - QuantumFeatureSelector                        │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  src/detection/detector.py                       │  │
│  │  - RealTimeDetector                              │  │
│  │  - PolicyEngine                                  │  │
│  │  - Alert generation & management                 │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  External Libraries                              │  │
│  │  - NumPy, Pandas, Scikit-learn                   │  │
│  │  - Qiskit, Qiskit-Aer                            │  │
│  │  - Matplotlib, Seaborn                           │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## Data Flow

### Real-Time Alert Flow
```
1. Background Task (simulate_alerts)
   ├─ Generate synthetic alert
   ├─ Add to state.alerts list
   └─ Broadcast via WebSocket
   
2. WebSocket Handler (/ws/live)
   ├─ Client connects
   ├─ Receive broadcasts
   └─ Update frontend in real-time
   
3. React Component
   ├─ Receive WebSocket message
   ├─ Update component state
   └─ Re-render with new alert
```

### API Request Flow
```
1. React Component (e.g., LandingDashboard)
   └─ Call usePolling hook
   
2. usePolling Hook
   ├─ Set interval (e.g., 3000ms)
   └─ Call apiService method
   
3. API Service (axios)
   └─ HTTP GET to /api/traffic/metrics
   
4. FastAPI Endpoint
   ├─ GET /api/traffic/metrics
   ├─ Access state.traffic_metrics
   └─ Return JSON response
   
5. React Component
   ├─ Update state with response
   └─ Re-render with new data
```

### Model Training Flow
```
1. User clicks "Start Training"
   └─ TrainingPage component
   
2. Training Configuration
   ├─ Collect form values
   └─ POST to /api/model/train
   
3. FastAPI Handler
   ├─ Load synthetic data (1000 samples)
   ├─ Initialize preprocessor
   ├─ Train ClassicalSVM
   ├─ Evaluate metrics
   └─ Stream output via HTTP response
   
4. Frontend
   ├─ Receive training output
   ├─ Display in console
   └─ Update model status
```

## Component Hierarchy

```
App (Main Router & Navigation)
├── Sidebar Navigation
│   ├── Logo
│   ├── Nav Items (Dashboard, Alerts, Quantum, Training)
│   └── Status Indicator
│
├── Header
│   ├── Page Title
│   ├── Current Time
│   └── User Profile Icon
│
└── Page Content (Dynamic based on currentPage)
    ├── LandingDashboard
    │   ├── Stat Cards (Traffic, Alerts, Model, Status)
    │   ├── Charts Section
    │   │   ├── SeverityDistributionChart
    │   │   ├── ProtocolDistributionChart
    │   │   └── TrafficTrendChart
    │   └── System Status Card
    │
    ├── AlertsPage
    │   ├── Export Buttons
    │   ├── Alerts Table
    │   │   └── Expandable Rows (Packet Details)
    │   └── Alert Statistics Grid
    │
    ├── QuantumInsightsPage
    │   ├── Architecture Overview Cards
    │   ├── Performance Comparison
    │   ├── Kernel Matrix Heatmap
    │   ├── Feature Importance List
    │   ├── Quantum Circuit Explanation
    │   └── Educational Info Grid
    │
    └── TrainingPage
        ├── Training Configuration Form
        ├── Current Model Status Card
        ├── Training Output Console
        └── Advanced Options Section
```

## State Management

### Global State (AppState in backend)
```python
class AppState:
    alerts: List[Alert]                    # Recent alerts
    traffic_metrics: TrafficMetrics         # Current traffic stats
    model_status: ModelStatus              # Active model info
    quantum_insights: QuantumInsights      # Quantum model details
    detector: RealTimeDetector             # Detection pipeline
    model: ClassicalSVM                    # Active ML model
    preprocessor: DataPreprocessor         # Data preprocessing
    connected_clients: List[WebSocket]     # WebSocket clients
```

### React Component State
- **currentPage:** Current dashboard page
- **sidebarOpen:** Sidebar collapsed/expanded
- **expandedId:** Expanded alert row (in AlertsPage)
- **trainingConfig:** Model training parameters
- **isTraining:** Training in progress flag
- **trainingOutput:** Training logs output

### Data Fetching with Hooks
```typescript
// Auto-refreshing data (every 3-5 seconds)
const { data, loading, error, refetch } = usePolling(
  () => apiService.getTrafficMetrics(),
  3000
);

// One-time fetch
const { data, loading, error } = useApi(
  () => apiService.getModelStatus()
);

// WebSocket live updates
const { data, isConnected, error } = useWebSocket(
  'ws://localhost:8000/ws/live'
);
```

## API Layer

### Request Flow
```
Frontend (React + Axios)
         │
         ├─ GET /api/traffic/metrics
         ├─ GET /api/alerts
         ├─ POST /api/model/train
         └─ WS /ws/live
         │
FastAPI Backend
         │
         ├─ Call state objects
         ├─ Integrate Q-IDS modules
         ├─ Aggregate metrics
         └─ Stream data
         │
Q-IDS Python Core
         │
         ├─ Load/preprocess data
         ├─ Train/evaluate models
         ├─ Generate detections
         └─ Return results
```

### Error Handling
```
1. Network Error
   └─ Axios catch → Show error message
   
2. API Error (5xx)
   └─ FastAPI → Return error JSON
   
3. Validation Error (4xx)
   └─ Pydantic → Return validation errors
   
4. WebSocket Disconnect
   └─ Reconnect after 5 seconds
```

## Performance Considerations

### Frontend Optimization
- **Code Splitting:** Lazy load pages with React.lazy
- **Memoization:** useMemo for expensive calculations
- **Chart Optimization:** Recharts with ResponsiveContainer
- **Polling Interval:** 3-5 seconds for balance between freshness and load

### Backend Optimization
- **Async Processing:** FastAPI async/await for concurrency
- **Background Tasks:** asyncio tasks for alert simulation
- **In-Memory State:** Fast access without database queries
- **WebSocket Broadcasting:** Efficient multi-client updates

### Data Volume
- **Alerts:** Keep last 1000 in memory (auto-trim)
- **Metrics:** Real-time aggregation (no history storage)
- **Charts:** Pre-compute data with sample data

## Scalability Recommendations

### For Production
1. **Database Integration:** Replace in-memory state with PostgreSQL
2. **Message Queue:** Use RabbitMQ/Kafka for alert streaming
3. **Cache Layer:** Redis for metric caching
4. **Load Balancer:** Distribute requests across multiple API instances
5. **Monitoring:** Prometheus + Grafana for metrics
6. **Logging:** ELK Stack (Elasticsearch, Logstash, Kibana)

### Deployment Architecture
```
                      Load Balancer
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
    FastAPI 1          FastAPI 2          FastAPI 3
        │                   │                   │
        └───────────────────┼───────────────────┘
                            │
                        Redis Cache
                            │
                      PostgreSQL DB
```

## Security Architecture

### Current (Development)
- CORS: Allow all origins
- Auth: None (open API)
- WebSocket: No validation

### Production Requirements
```
Client
  │
  ├─ HTTPS (TLS 1.3)
  │
API Gateway
  ├─ JWT Token Validation
  ├─ Rate Limiting (100 req/min)
  ├─ CORS (whitelist origins)
  │
FastAPI
  ├─ Request validation (Pydantic)
  ├─ RBAC (Role-Based Access Control)
  ├─ Input sanitization
  │
Database
  ├─ SQL injection prevention (ORM)
  ├─ Encryption at rest
  └─ Access control
```

---

**Architecture Documentation v1.0**  
**Generated:** December 2025  
**Q-IDS Dashboard Team**
