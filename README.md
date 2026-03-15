# Q-IDS

Quantum-Enhanced Intrusion Detection System (Q-IDS) is a hybrid cybersecurity project that combines classical machine learning, quantum-inspired feature selection, quantum kernel methods, and a real-time monitoring dashboard for network traffic analysis.

This repository includes:

- A Python-based IDS experimentation and detection pipeline
- Classical and quantum-enhanced model components
- File-based traffic inspection utilities for CSV, JSON, and PCAP inputs
- A FastAPI + React dashboard for live monitoring, alerts, and model insights
- Sample data and supporting documentation for local evaluation

## Overview

Q-IDS is organized around two main deliverables:

| Area | Purpose |
| --- | --- |
| Core Python modules | Data loading, preprocessing, model training, quantum kernels, and real-time detection |
| Dashboard | Web interface for live traffic metrics, alert handling, model status, and quantum insights |

The project is suitable for:

- Intrusion detection experiments and prototyping
- Comparing classical baselines with quantum-enhanced approaches
- Demonstrating IDS workflows with synthetic or benchmark datasets
- Showcasing results through a browser-based dashboard

## Key Capabilities

- Synthetic dataset generation for fast local testing
- Support for NSL-KDD, CIC-IDS2017, and UNSW-NB15 style workflows
- Feature preprocessing with scaling, missing value handling, and optional PCA
- Classical baseline models including SVM, Random Forest, and MLP
- Quantum kernel and quantum-inspired feature selection components
- Real-time detector with severity-based alert generation
- Traffic file ingestion from CSV, JSON, and PCAP sources
- Optional web dashboard with REST API and WebSocket updates

## Repository Layout

```text
Q-IDS/
|-- src/
|   |-- data_ingestion/       # Dataset and traffic-file loaders
|   |-- preprocessing/        # Feature engineering and preprocessing
|   |-- classical_ml/         # Classical and hybrid model wrappers
|   |-- quantum_core/         # Quantum feature maps and kernel logic
|   |-- detection/            # Detection pipeline and alert handling
|   `-- utils.py              # Configuration and helper utilities
|-- experiments/              # Extended experiment script(s)
|-- dashboard/
|   |-- backend/              # FastAPI backend
|   `-- frontend/             # React + Vite frontend
|-- data/                     # Sample data and benchmark dataset location
|-- results/                  # Generated outputs
|-- examples_quickstart.py    # Minimal end-to-end example
|-- run_demo.py               # Verified quick demo from repo root
|-- detect_from_file.py       # Threat detection from traffic files
|-- DATASET_GUIDE.md          # Dataset setup reference
`-- START_HERE.md             # Additional project summary
```

## Getting Started

### Prerequisites

- Python 3.10 or newer
- `pip`
- Node.js 18 or newer for the dashboard frontend

### Install Core Python Dependencies

PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Bash:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Quick Start

### 1. Run the Core Demo

This is the fastest verified path to confirm the project is working from the repository root.

```bash
python run_demo.py
```

What it does:

- Generates synthetic traffic data
- Preprocesses the dataset
- Trains a classical SVM baseline
- Evaluates model performance
- Runs the real-time detector on sample flows

### 2. Run the Python Quickstart Example

```bash
python examples_quickstart.py
```

This example is useful if you want a smaller script that demonstrates the data loading, preprocessing, model training, evaluation, and alerting flow in code.

### 3. Detect Threats From a Traffic File

The repository includes sample traffic inputs in the `data/` directory.

```bash
python detect_from_file.py data/sample_traffic.csv --output results/detection_results.csv
```

Supported input formats:

- CSV
- JSON
- PCAP

If no trained model is supplied, the script trains a temporary model on synthetic data and then scans the provided file.

## Common Commands

Use these commands from the repository root unless noted otherwise.

### Core Project

```bash
pip install -r requirements.txt
python run_demo.py
python examples_quickstart.py
python detect_from_file.py data/sample_traffic.csv --output results/detection_results.csv
python experiments/run_experiment.py
```

### Dashboard Backend

```bash
pip install -r dashboard/backend/requirements.txt
cd dashboard/backend
python main.py
```

### Dashboard Frontend

```bash
cd dashboard/frontend
npm install
npm run dev
npm run build
```

## Optional Dashboard

The `dashboard/` folder contains a web interface for monitoring, alerts, authentication flows, traffic generation, and quantum model visualizations.

### Backend Setup

```bash
pip install -r dashboard/backend/requirements.txt
cd dashboard/backend
python main.py
```

Backend endpoints:

- API base: `http://localhost:8000/api/`
- Interactive docs: `http://localhost:8000/docs`

### Frontend Setup

```bash
cd dashboard/frontend
npm install
npm run dev
```

Frontend URL:

- Dashboard UI: `http://localhost:3000`

For more dashboard details, see [dashboard/README.md](dashboard/README.md) and [dashboard/QUICKSTART.md](dashboard/QUICKSTART.md).

## Using the Python Modules

Example workflow:

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path("src")))

from data_ingestion.dataset_loader import load_synthetic_data
from preprocessing.preprocessor import preprocess_dataset, DataPreprocessor
from classical_ml.models import ClassicalSVM, ModelEvaluator
from detection.detector import RealTimeDetector

X, y = load_synthetic_data(n_samples=5000, n_features=20)
X_train, X_test, y_train, y_test = preprocess_dataset(X, y, test_size=0.2)

model = ClassicalSVM(kernel="rbf", C=1.0)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
metrics = ModelEvaluator.evaluate(y_test, y_pred)

preprocessor = DataPreprocessor()
preprocessor.fit(X_train)

detector = RealTimeDetector(model, preprocessor, threshold=0.6)
alert = detector.process_flow("sample_flow", X_test[0])

print(metrics)
print(alert)
```

## Datasets

Q-IDS supports both generated and benchmark datasets.

| Dataset | Status | Notes |
| --- | --- | --- |
| Synthetic | Ready to use | Best option for demos, testing, and dashboard initialization |
| NSL-KDD | Supported | Place `KDDTrain+.txt` and `KDDTest+.txt` in `data/` |
| CIC-IDS2017 | Supported | Load from CSV via the dataset loader |
| UNSW-NB15 | Supported | Load from CSV via the dataset loader |

See [DATASET_GUIDE.md](DATASET_GUIDE.md) for expected file names, example usage, and dataset-specific notes.

## Main Scripts

| Script | Purpose |
| --- | --- |
| `run_demo.py` | Verified end-to-end demo from the repo root |
| `examples_quickstart.py` | Minimal code example for training and detection |
| `detect_from_file.py` | Scan traffic files and export detection results |
| `generate_sample_traffic.py` | Generate traffic samples for local use |
| `test_api_upload.py` | API upload testing helper |
| `experiments/run_experiment.py` | Extended experimentation pipeline |

## Documentation

Additional documentation included in this repository:

- [START_HERE.md](START_HERE.md)
- [DATASET_GUIDE.md](DATASET_GUIDE.md)
- [dashboard/README.md](dashboard/README.md)
- [dashboard/DEPLOYMENT.md](dashboard/DEPLOYMENT.md)
- [dashboard/ARCHITECTURE.md](dashboard/ARCHITECTURE.md)

## Notes

- Sample data files are already present under `data/` for local testing.
- The dashboard backend depends on the core Python modules in `src/`.
- Some supplementary documents in the repository were generated separately over time; this README reflects the current workspace structure and verified root-level workflows.

## License

No license file is currently included in this repository. Add one if you intend to distribute the project externally.