# Q-IDS Dashboard Documentation

## Overview

The Q-IDS Dashboard is a professional, real-time web-based interface for monitoring and managing a Quantum-Enhanced Intrusion Detection System. It provides security analysts, researchers, and system administrators with:

- **Real-time threat visualization** with live traffic monitoring
- **Quantum model insights** explaining quantum advantages in attack detection
- **Model training & experimentation** interface for ML researchers
- **Alert management** with severity-based filtering and export capabilities
- **Performance metrics** comparing quantum vs classical approaches

## Technology Stack

### Frontend
- **Framework:** React 18.2 + TypeScript
- **Styling:** Tailwind CSS 3.3
- **State Management:** React Hooks & Context API
- **Charts:** Recharts 2.10
- **HTTP Client:** Axios 1.6
- **Icons:** Lucide React 0.29

### Backend
- **Framework:** FastAPI 0.104
- **Server:** Uvicorn 0.24
- **Data Validation:** Pydantic 2.4
- **WebSocket:** Built-in FastAPI WebSocket support
- **Integration:** Q-IDS Python modules (numpy, qiskit, sklearn)

## Project Structure

```
dashboard/
├── frontend/                 # React application
│   ├── src/
│   │   ├── components/      # Reusable UI components
│   │   │   ├── Common.tsx   # Card, Button, Badge, Alert
│   │   │   └── Charts.tsx   # Chart components
│   │   ├── pages/           # Page components
│   │   │   ├── LandingDashboard.tsx
│   │   │   ├── AlertsPage.tsx
│   │   │   ├── QuantumInsights.tsx
│   │   │   └── TrainingPage.tsx
│   │   ├── services/        # API client
│   │   │   └── api.ts
│   │   ├── hooks/           # Custom React hooks
│   │   │   └── useApi.ts
│   │   ├── App.tsx          # Main app with navigation
│   │   ├── main.tsx         # React entry point
│   │   └── index.css        # Global styles
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── index.html
│
└── backend/                 # FastAPI server
    ├── main.py             # API endpoints & WebSocket
    └── requirements.txt
```

## Getting Started

### Prerequisites
- Node.js 16+ (for frontend)
- Python 3.8+ (for backend)

### Installation

#### 1. Install Backend Dependencies
```bash
cd dashboard/backend
pip install -r requirements.txt
cd ../..
```

#### 2. Install Frontend Dependencies
```bash
cd dashboard/frontend
npm install
cd ../..
```

### Running the Application

#### Start Backend (Terminal 1)
```bash
cd dashboard/backend
python main.py
# Server will run on http://localhost:8000
```

#### Start Frontend (Terminal 2)
```bash
cd dashboard/frontend
npm run dev
# Dev server will run on http://localhost:3000
```

#### Access Dashboard
Open browser and navigate to: `http://localhost:3000`

## Pages & Features

### 1. Landing Dashboard (Overview)
**Purpose:** System health and high-level threat visibility

**Components:**
- Live packet counter with malicious traffic highlighting
- Model status (QUANTUM/CLASSICAL) with active model name
- Real-time alert count breakdown
- Performance metrics snapshot (Accuracy, Precision, Recall, F1-Score)
- Alert severity distribution pie chart
- Protocol distribution bar chart
- Traffic trend line chart (Normal vs Malicious)
- System status indicators

**Key Metrics:**
- Total traffic monitored
- Malicious packets count & percentage
- Model accuracy: 95% (Quantum) vs 88% (Classical)
- Active alerts by severity

### 2. Alerts & Logs
**Purpose:** Detailed intrusion alert management

**Features:**
- Real-time alert table with sorting by severity
- Expandable rows for packet details
- Color-coded severity levels (CRITICAL/HIGH/MEDIUM/LOW)
- Confidence scores for each alert
- Export alerts as CSV or JSON
- Mark false positives
- Alert statistics summary

**Columns:**
- Timestamp (auto-updates)
- Source IP & Destination IP
- Attack Type (DDoS, PortScan, SQLInjection, Bruteforce)
- Severity badge
- Confidence % score
- Action buttons

### 3. Quantum Insights (Key Page)
**Purpose:** Explain quantum enhancement clearly to non-experts

**Components:**

#### Quantum Architecture Overview
- Qubit count (typically 4-8 NISQ-era qubits)
- Circuit depth (number of gate layers)
- Encoding method: "Angle Encoding (R_Y rotations)"
- Kernel type: "Fidelity-Based Quantum Kernel"

#### Performance Comparison
- Classical vs Quantum accuracy bars
- F1-Score improvement percentage
- Inference time metrics
- Quantum advantage indicator

#### Quantum Kernel Matrix
- Visual heatmap showing feature similarity
- Formula: K(x_i, x_j) = |⟨φ(x_i)|φ(x_j)⟩|²
- Interactive hover to see exact values

#### Feature Importance
- Top 10 features ranked by quantum influence
- Progress bars showing relative importance
- Quantum-aware feature selection

#### Circuit Explanation
- ASCII quantum circuit diagram
- Explanation of each layer:
  - **Angle Encoding:** Features encoded as R_Y rotation angles
  - **Entanglement:** CNOT gates creating quantum correlations
  - **Kernel Computation:** Fidelity measurement for classification

#### Educational Section
- Why quantum helps intrusion detection
- Quantum vs classical advantages list
- Current NISQ-era approach explanation

### 4. Model Training & Experimentation
**Purpose:** Train and evaluate models for ML researchers

**Configuration Options:**

| Option | Values | Description |
|--------|--------|-------------|
| Dataset | Synthetic, NSL-KDD, CIC-IDS2017 | Training data source |
| Use Quantum | Yes/No | Enable quantum kernel |
| Feature Selection | Classical, Quantum-Inspired, PCA | Feature engineering method |
| Test Size | 0.1-0.5 | Train/test split ratio |
| Epochs | 10-500 | Training iterations |

**Advanced Options:**
- Enable Quantum Kernel
- Apply Noise Mitigation
- Use Quantum Feature Selection
- Train Classical Baselines
- Generate Comparison Reports

**Training Output:**
- Real-time training progress in console-style output
- Model metrics (Accuracy, Precision, Recall, F1)
- Current model status update

## API Endpoints

### Traffic Endpoints
- `GET /api/traffic/metrics` - Current traffic statistics
- `GET /api/traffic/live` - Live traffic data (packets/sec, connections)
- `GET /api/traffic/flows?limit=100` - Traffic flow details

### Alert Endpoints
- `GET /api/alerts?limit=100` - Recent alerts
- `GET /api/alerts/stats` - Alert statistics
- `POST /api/alerts/{id}/false-positive` - Mark as false positive
- `GET /api/alerts/export?format=csv|json` - Export alerts

### Model Endpoints
- `GET /api/model/status` - Current model status
- `POST /api/model/switch` - Switch active model
- `POST /api/model/train` - Train new model
- `GET /api/model/metrics` - Model performance metrics

### Quantum Endpoints
- `GET /api/quantum/insights` - Quantum model details
- `GET /api/quantum/kernel-matrix` - Kernel matrix visualization
- `GET /api/quantum/comparison` - Quantum vs classical comparison

### System Endpoints
- `GET /api/system/health` - System health status
- `WS /ws/live` - WebSocket for live updates

## Design Philosophy

### Dark Theme (SOC Style)
- Professional security operations center aesthetic
- High contrast for clarity in high-stress environments
- Color scheme:
  - **Primary:** `#0f172a` (dark background)
  - **Secondary:** `#1e293b` (card background)
  - **Accent:** `#a78bfa` (quantum purple)
  - **Severity:** Red (Critical), Orange (High), Yellow (Medium), Green (Low)

### Component Architecture
- **Common Components:** Reusable Card, Button, Badge, Alert, Spinner
- **Chart Components:** Recharts wrappers with consistent styling
- **Page Components:** Full-page views with data fetching
- **Custom Hooks:** useApi, usePolling, useWebSocket

### Data Flow
```
React Component
    ↓
useApi/usePolling Hook
    ↓
API Service (Axios)
    ↓
FastAPI Backend
    ↓
Q-IDS Python Modules
```

## Customization Guide

### Adding a New Page

1. Create component in `src/pages/NewPage.tsx`:
```typescript
export const NewPage: React.FC = () => {
  const { data, loading } = usePolling(() => apiService.getNewData(), 5000);
  
  return (
    <div className="space-y-6">
      {/* Your content */}
    </div>
  );
};
```

2. Add to navigation in `App.tsx`:
```typescript
const navItems = [
  // ... existing items
  { id: 'newpage', label: 'New Page', icon: NewIcon },
];
```

### Adding a New API Endpoint

1. Add route in `backend/main.py`:
```python
@app.get("/api/new/endpoint")
async def get_new_data():
    return {"data": "value"}
```

2. Add API client method in `src/services/api.ts`:
```typescript
getNewData: () => apiClient.get<DataType>('/new/endpoint'),
```

### Styling Components

Use Tailwind classes with custom color definitions:
```typescript
className={clsx(
  'card-base',  // Custom component class
  'bg-quantum/20',  // Custom quantum color
  isActive && 'border-quantum/50'
)}
```

## Performance Optimization

### Frontend
- React code splitting with lazy loading
- Recharts with ResponsiveContainer for efficient rendering
- usePolling hook with configurable intervals
- Memoization of expensive components

### Backend
- FastAPI async/await for non-blocking operations
- WebSocket broadcasting for efficient real-time updates
- Alert simulation with background tasks
- Graceful error handling

## Security Considerations

### Current Implementation
- CORS enabled for development (production should restrict)
- WebSocket connections without auth (add token-based auth for production)
- No rate limiting (add in production)
- Demo data only (no real security data)

### Production Recommendations
- Implement JWT authentication
- Add role-based access control (RBAC)
- Enable HTTPS/WSS for encrypted connections
- Implement rate limiting & API key management
- Add audit logging for all operations
- Validate all user inputs server-side
- Implement CSRF protection

## Troubleshooting

### Frontend Won't Connect to Backend
- Ensure backend is running on port 8000
- Check CORS is enabled in FastAPI
- Check browser console for detailed errors
- Verify API routes match between frontend and backend

### Charts Not Rendering
- Check that data is being fetched (usePolling hook)
- Verify Recharts is installed: `npm list recharts`
- Check browser console for JavaScript errors
- Ensure ResponsiveContainer parent has defined height

### WebSocket Connection Issues
- Verify `ws://localhost:8000/ws/live` is accessible
- Check backend WebSocket implementation
- Monitor network tab in browser dev tools
- Ensure firewalls allow WebSocket connections

### Model Training Hangs
- Training may take time with large datasets
- Check backend logs for errors
- Verify Q-IDS dependencies are installed
- Try with smaller dataset first

## Testing

### Frontend Tests
```bash
cd dashboard/frontend
npm run test
```

### Backend Tests
```bash
cd dashboard/backend
pytest tests/
```

### Manual Testing
1. Start both servers
2. Navigate through all pages
3. Verify real-time updates (alerts, traffic metrics)
4. Test model training with different configs
5. Check WebSocket connectivity with browser dev tools

## Deployment

### Docker (Frontend + Backend)
```dockerfile
# Build frontend
cd dashboard/frontend
npm run build

# Deploy backend with uvicorn
cd ../backend
gunicorn -w 4 -b 0.0.0.0:8000 main:app
```

### Production Checklist
- [ ] Set environment variables (API keys, secrets)
- [ ] Enable HTTPS/WSS
- [ ] Implement authentication/authorization
- [ ] Add rate limiting
- [ ] Configure CORS properly
- [ ] Set up logging & monitoring
- [ ] Use production-grade ASGI server (gunicorn)
- [ ] Add database for persistent alert storage
- [ ] Implement real-time data simulation or live data source
- [ ] Set up SSL certificates

## API Documentation

Full interactive API documentation available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Contributing

1. Create feature branch: `git checkout -b feature/new-feature`
2. Make changes with appropriate TypeScript types
3. Test changes locally
4. Submit pull request

## License

This project is part of the Q-IDS system and follows the same license terms.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review API documentation at `/docs`
3. Check backend logs for detailed error messages
4. Consult Q-IDS main documentation

---

**Dashboard Version:** 1.0.0  
**Last Updated:** December 2025  
**Maintainer:** Q-IDS Development Team
