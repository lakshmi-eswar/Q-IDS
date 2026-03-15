# Q-IDS Dashboard - Quick Start Guide

## 🚀 Get Running in 5 Minutes

### Step 1: Install Dependencies

#### Backend
```bash
cd dashboard/backend
pip install -r requirements.txt
```

#### Frontend
```bash
cd dashboard/frontend
npm install
```

### Step 2: Start Services

#### Terminal 1 - Backend
```bash
cd dashboard/backend
python main.py
# Output: "Uvicorn running on http://0.0.0.0:8000"
```

#### Terminal 2 - Frontend
```bash
cd dashboard/frontend
npm run dev
# Output: "VITE v5.0.0  ready in XXX ms"
```

### Step 3: Open Dashboard
Navigate to: **http://localhost:3000**

## 📊 Dashboard Pages

### Landing Dashboard
- High-level threat overview
- Traffic metrics and alerts
- Model performance snapshot
- System status

### Alerts & Logs
- Real-time alert table
- Severity-based filtering
- Export to CSV/JSON
- False positive marking

### Quantum Insights
- Quantum model architecture
- Quantum vs classical comparison
- Kernel similarity matrix
- Feature importance analysis

### Model Training
- Configure training parameters
- Select dataset and features
- Monitor training progress
- Compare model metrics

## 🔌 API & WebSocket

**REST API:** http://localhost:8000/api/
**Interactive Docs:** http://localhost:8000/docs
**WebSocket:** ws://localhost:8000/ws/live

## 🎨 Key Features

✅ Real-time alert streaming  
✅ Dark theme (SOC-style)  
✅ Responsive charts  
✅ Model training interface  
✅ Quantum explanations  
✅ Export capabilities  

## 🛠️ Common Commands

### Frontend
```bash
npm run dev      # Start dev server
npm run build    # Build for production
npm run preview  # Preview production build
```

### Backend
```bash
python main.py                           # Run server
python -m pytest tests/                  # Run tests
python -c "import fastapi; print(fastapi.__version__)"  # Check version
```

## 🔗 Integration with Q-IDS

The dashboard integrates with Q-IDS core modules:
- **Data Loading:** `src.data_ingestion.dataset_loader`
- **Preprocessing:** `src.preprocessing.preprocessor`
- **Classical ML:** `src.classical_ml.models`
- **Quantum Core:** `src.quantum_core.quantum_kernel`
- **Detection:** `src.detection.detector`

All via FastAPI endpoints that wrap the Python backend.

## 📁 Project Structure

```
dashboard/
├── frontend/          # React + Tailwind UI
│   ├── src/pages/     # Dashboard pages
│   ├── src/components/  # Reusable components
│   └── src/services/  # API integration
└── backend/           # FastAPI server
    └── main.py        # REST API & WebSocket
```

## ⚡ Quick Tips

1. **Real-time Updates:** Dashboard auto-refreshes every 3-5 seconds
2. **WebSocket Live Data:** Alerts stream via WebSocket for instant updates
3. **Model Training:** Click "🚀 Start Training" to run model experiments
4. **Quantum Insights:** See why quantum kernels improve detection
5. **Export Alerts:** Download alert logs for analysis

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Port 3000 already in use | `npm run dev -- --port 3001` |
| Port 8000 already in use | `python main.py --port 8001` |
| CORS errors | Ensure backend is running on :8000 |
| No data in dashboard | Check backend startup messages |
| Charts not showing | Try refreshing browser (F5) |

## 📖 Full Documentation

See [README.md](./README.md) for complete documentation including:
- Architecture details
- API endpoint reference
- Customization guide
- Security considerations
- Deployment instructions

## 🎯 Next Steps

1. ✅ Start both servers
2. ✅ Explore all dashboard pages
3. ✅ Review quantum model insights
4. ✅ Try model training
5. ✅ Check API docs at `/docs`
6. ✅ Read full README for advanced usage

---

**Q-IDS Dashboard v1.0** | Quantum-Enhanced Intrusion Detection System
