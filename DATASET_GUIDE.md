# Q-IDS Dataset Guide

## 📊 Dataset Overview

The Q-IDS project supports multiple benchmark IDS (Intrusion Detection System) datasets and synthetic data generation. This guide explains where datasets are located, which datasets are supported, and how to use them.

---

## 📁 Dataset Location

### Primary Data Directory
```
d:\Projects\Q-IDS\data/
```
**Status**: Currently EMPTY (user-provided datasets should be placed here)

### Data Loading Module
```
d:\Projects\Q-IDS\src\data_ingestion\dataset_loader.py
```
**Lines**: 207 lines  
**Class**: `DatasetLoader`  
**Functions**: Dataset loading and synthetic data generation

---

## 🎯 Supported Datasets

### 1. **NSL-KDD Dataset**
- **Description**: Network Intrusion Detection dataset (enhanced KDD'99)
- **Type**: Benchmark IDS dataset
- **Files Required**:
  - `KDDTrain+.txt` (training set)
  - `KDDTest+.txt` (test set)
- **Expected Location**: `data/KDDTrain+.txt`, `data/KDDTest+.txt`
- **Method**: `load_nsl_kdd(train_file, test_file)`
- **Columns**: 41 features + 1 label column
- **Attack Categories**:
  - 0: Normal
  - 1: DoS (Denial of Service)
  - 2: Probe
  - 3: R2L (Remote to Local)
  - 4: U2R (User to Root)
- **Download Link**: https://www.unb.ca/cic/datasets/nsl-kdd/
- **Code Example**:
  ```python
  from src.data_ingestion.dataset_loader import DatasetLoader
  
  loader = DatasetLoader()
  X_train, X_test = loader.load_nsl_kdd(
      train_file="KDDTrain+.txt",
      test_file="KDDTest+.txt"
  )
  ```

### 2. **CIC-IDS2017 Dataset**
- **Description**: Canadian Institute for Cybersecurity IDS 2017
- **Type**: Benchmark IDS dataset (network flow data)
- **Files Required**:
  - `CIC_IDS2017.csv` (single CSV file)
- **Expected Location**: `data/CIC_IDS2017.csv`
- **Method**: `load_cic_ids2017(filepath)`
- **Characteristics**:
  - Network flow-based features
  - Multiple attack types
  - Binary classification (normal/attack)
- **Download Link**: https://www.unb.ca/cic/datasets/ids-2017/
- **Code Example**:
  ```python
  from src.data_ingestion.dataset_loader import DatasetLoader
  
  loader = DatasetLoader()
  df = loader.load_cic_ids2017(filepath="data/CIC_IDS2017.csv")
  ```

### 3. **UNSW-NB15 Dataset**
- **Description**: UNSW Sydney Network Behavior dataset 2015
- **Type**: Benchmark IDS dataset
- **Files Required**:
  - `UNSW_NB15.csv` (single CSV file)
- **Expected Location**: `data/UNSW_NB15.csv`
- **Method**: `load_unsw_nb15(filepath)`
- **Characteristics**:
  - 49 features (network and payload-based)
  - 10 attack categories
  - Binary classification (normal/attack)
- **Download Link**: https://www.unsw.adfa.edu.au/unsw-canberra-cyber/cybersecurity/UNSW-NB15-Datasets/
- **Code Example**:
  ```python
  from src.data_ingestion.dataset_loader import DatasetLoader
  
  loader = DatasetLoader()
  df = loader.load_unsw_nb15(filepath="data/UNSW_NB15.csv")
  ```

### 4. **Synthetic Dataset** ⭐ (Currently Used in Dashboard)
- **Description**: Procedurally generated dataset for testing and development
- **Type**: Artificial data (no real network traffic)
- **Generation Method**: `load_synthetic_dataset()` or `load_synthetic_data()`
- **Parameters**:
  - `n_samples`: Number of samples (default: 10,000)
  - `n_features`: Number of features (default: 20)
  - `malicious_ratio`: Ratio of malicious samples (default: 0.2 = 20%)
  - `random_state`: Random seed (default: 42)
- **Characteristics**:
  - Normal traffic: Gaussian distribution (μ=0.5, σ=0.3)
  - Malicious traffic: Gaussian distribution (μ=-0.3, σ=0.4)
  - Values clipped to [0, 1] range
- **Status**: ✅ Currently used in the dashboard backend
- **Code Example**:
  ```python
  from src.data_ingestion.dataset_loader import load_synthetic_data
  
  # Quick method
  X, y = load_synthetic_data(n_samples=5000, n_features=20)
  
  # Class method
  from src.data_ingestion.dataset_loader import DatasetLoader
  loader = DatasetLoader()
  X, y = loader.load_synthetic_dataset(
      n_samples=1000,
      n_features=20,
      n_malicious_ratio=0.3
  )
  ```

---

## 📊 Dataset Usage in Q-IDS Dashboard

### Current Implementation
The dashboard **uses synthetic data** by default because:
1. ✅ No external dataset dependencies
2. ✅ Fast testing and development
3. ✅ Reproducible results
4. ✅ Works offline without downloads

### Backend Integration
**File**: `d:\Projects\Q-IDS\dashboard\backend\main.py`

```python
# Line 23: Import synthetic data loader
from src.data_ingestion.dataset_loader import load_synthetic_data

# Lines 133-136: Generate synthetic data for initialization
def initialize_models():
    X, y = load_synthetic_data(n_samples=500, n_features=20)
```

### API Endpoint Usage
- **Training Endpoint**: `POST /api/model/train`
  - Uses synthetic data (500 samples, 20 features)
  - Supports configurable test/train split

- **Inference Endpoint**: `POST /api/predict`
  - Accepts feature vectors (20 dimensions)
  - Returns anomaly scores

---

## 🔄 How to Switch to Real Datasets

### Step 1: Download Dataset
Download any of the benchmark datasets:
- NSL-KDD: https://www.unb.ca/cic/datasets/nsl-kdd/
- CIC-IDS2017: https://www.unb.ca/cic/datasets/ids-2017/
- UNSW-NB15: https://www.unsw.adfa.edu.au/unsw-canberra-cyber/cybersecurity/UNSW-NB15-Datasets/

### Step 2: Place in Data Directory
```
d:\Projects\Q-IDS\data\
├── KDDTrain+.txt          # For NSL-KDD
├── KDDTest+.txt           # For NSL-KDD
├── CIC_IDS2017.csv        # For CIC-IDS2017
└── UNSW_NB15.csv          # For UNSW-NB15
```

### Step 3: Modify Backend Code
**File**: `d:\Projects\Q-IDS\dashboard\backend\main.py`

**Change From** (Line ~135):
```python
X, y = load_synthetic_data(n_samples=500, n_features=20)
```

**Change To** (For NSL-KDD):
```python
loader = DatasetLoader()
X_train, X_test = loader.load_nsl_kdd()
X = np.vstack([X_train, X_test])
y = np.hstack([X_train['label'], X_test['label']])
```

**Or** (For CIC-IDS2017):
```python
loader = DatasetLoader()
df = loader.load_cic_ids2017()
X = df.drop('label', axis=1).values
y = df['label'].values
```

---

## 📈 Dataset Characteristics

| Dataset | Size | Features | Classes | Type | Status |
|---------|------|----------|---------|------|--------|
| **NSL-KDD** | ~125K rows | 41 | 5 (normal + 4 attacks) | CSV/TXT | Download required |
| **CIC-IDS2017** | ~225K rows | ~80 | 2-15 | CSV | Download required |
| **UNSW-NB15** | ~257K rows | 49 | 10 | CSV | Download required |
| **Synthetic** | Configurable | 20 (default) | 2 (normal/attack) | Generated | ✅ Ready to use |

---

## 🛠️ Data Preprocessing

### Available Preprocessing Functions
**File**: `d:\Projects\Q-IDS\src\preprocessing\preprocessor.py`

```python
from src.preprocessing.preprocessor import DataPreprocessor

preprocessor = DataPreprocessor()

# Fit and transform data
X_processed = preprocessor.fit_transform(X)

# Scale data
X_scaled = preprocessor.scaler.fit_transform(X)

# Encode categorical features
from src.data_ingestion.dataset_loader import DatasetLoader
df_encoded = DatasetLoader.encode_categorical_features(df)
```

---

## 📝 Testing Dataset Loading

### Run Tests
```bash
cd d:\Projects\Q-IDS
python -m pytest tests_test_all.py::TestDataLoading -v
```

### Test Cases Available
- `test_synthetic_data_generation()` - Tests synthetic data generation
- `test_synthetic_data_malicious_ratio()` - Tests malicious ratio in synthetic data
- Other preprocessing and detection tests

---

## 🔧 Configuration

### Dataset Configuration
**File**: `d:\Projects\Q-IDS\config_default.json`

```json
{
  "data": {
    "dataset": "synthetic",
    "data_dir": "data/",
    "n_samples": 10000,
    "n_features": 20,
    "malicious_ratio": 0.2,
    "test_size": 0.2
  }
}
```

---

## 📚 Code References

### Dataset Loader Class
**Location**: `src/data_ingestion/dataset_loader.py` (Lines 1-207)

**Key Methods**:
- `load_nsl_kdd()` - Load NSL-KDD dataset
- `load_cic_ids2017()` - Load CIC-IDS2017 dataset
- `load_unsw_nb15()` - Load UNSW-NB15 dataset
- `load_synthetic_dataset()` - Generate synthetic data
- `encode_categorical_features()` - Encode categorical columns

### Convenience Functions
**Location**: `src/data_ingestion/dataset_loader.py` (Lines 195-207)

```python
def load_synthetic_data(
    n_samples: int = 10000,
    n_features: int = 20,
    malicious_ratio: float = 0.2
) -> Tuple[np.ndarray, np.ndarray]:
    """Load synthetic IDS dataset for quick prototyping."""
    loader = DatasetLoader()
    return loader.load_synthetic_dataset(
        n_samples=n_samples,
        n_features=n_features,
        n_malicious_ratio=malicious_ratio
    )
```

---

## ✅ Current Status

| Component | Status | Details |
|-----------|--------|---------|
| **Synthetic Data** | ✅ Ready | Used in dashboard |
| **Data Module** | ✅ Ready | 207 lines, fully implemented |
| **NSL-KDD Support** | ⚠️ Available | Requires dataset download |
| **CIC-IDS2017 Support** | ⚠️ Available | Requires dataset download |
| **UNSW-NB15 Support** | ⚠️ Available | Requires dataset download |
| **Data Directory** | 📁 Empty | Ready for user datasets |

---

## 🚀 Quick Start

### Option 1: Use Synthetic Data (No Downloads)
```bash
# Already configured in dashboard
# Just run: npm run dev (frontend) and python main.py (backend)
```

### Option 2: Use Real Datasets
```bash
# 1. Download dataset from provided links
# 2. Extract to d:\Projects\Q-IDS\data\
# 3. Modify dashboard/backend/main.py to use real dataset
# 4. Restart backend server
```

---

## 📞 Support

For dataset issues:
1. Check documentation links above
2. Verify files are in correct location: `d:\Projects\Q-IDS\data\`
3. Ensure column names match expected format
4. Check data preprocessing in `src/preprocessing/preprocessor.py`

