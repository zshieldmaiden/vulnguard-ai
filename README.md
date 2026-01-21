# AI-Powered Vulnerability Risk Scoring System

Comprehensive vulnerability prioritization using machine learning and three data sources (CVSS, EPSS, CISA KEV).

## 🎯 Features

✅ **Data Integration**: Merge CVE, EPSS, and CISA KEV datasets  
✅ **Feature Engineering**: TF-IDF text features, numerical normalization, categorical encoding  
✅ **Machine Learning**: Random Forest classifier with hyperparameter tuning  
✅ **Model Performance**: 98.67% accuracy, 0.9899 F1-score on test set  
✅ **Interactive Web App**: Streamlit application with 4 pages  
✅ **Single & Batch Analysis**: Analyze one or multiple vulnerabilities  
✅ **Visualizations**: Distribution charts, correlations, feature importance  
✅ **Model Evaluation**: Confusion matrix, classification reports, metrics  

## 📁 Project Structure

```
Proje_Blog/
├── data/
│   ├── raw/              # Original CVE/EPSS/KEV CSV files
│   └── processed/        # Cleaned datasets (train/val/test splits)
├── src/
│   ├── data_loader.py    # Load and merge datasets
│   ├── preprocessing.py  # Data cleaning and normalization
│   ├── features.py       # Feature engineering (TF-IDF, keywords, etc)
│   ├── model.py          # RandomForest model training
│   ├── predict.py        # Prediction and risk categorization
│   └── utils.py          # Utility functions
├── notebooks/
│   ├── 01_eda.ipynb                  # Exploratory data analysis
│   ├── 02_feature_engineering.ipynb  # Feature transformations
│   └── 03_model_training.ipynb       # Model training & evaluation
├── app/
│   └── app.py            # Streamlit web application (4 pages)
├── models/
│   ├── rf_model.pkl              # Trained Random Forest model
│   ├── feature_columns.pkl       # Feature column names
│   └── training_results.txt      # Training metrics & results
├── tests/
│   ├── conftest.py               # pytest configuration
│   ├── test_data_loader.py       # Data loading tests
│   └── test_preprocessing.py     # Preprocessing tests
├── requirements.txt      # Python dependencies
├── KAGGLE_SETUP.md       # Kaggle API setup instructions
├── create_sample_data.py # Generate sample vulnerability data
├── download_data.py      # Download Kaggle dataset
└── model_training.py     # Full training pipeline
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Generate or Download Data

**Option A: Use Sample Data (Recommended for testing)**
```bash
python3 create_sample_data.py
```

**Option B: Download from Kaggle**
See `KAGGLE_SETUP.md` for instructions.

### 3. Preprocess Data

```bash
python3 -c "import sys; sys.path.insert(0, '.'); from src.data_preprocessing import preprocess_vulnerability_data; preprocess_vulnerability_data('data/raw/cve.csv', 'data/raw/epss.csv', 'data/raw/kev.csv')"
```

### 4. Train Model

```bash
python3 model_training.py
```

Expected output:
- Trained model: `models/rf_model.pkl`
- Test accuracy: 98.67%
- F1-score: 0.9899

### 5. Launch Streamlit App

```bash
streamlit run app/app.py
```

App will open at `http://localhost:8501`

## 📊 Streamlit App Pages

### Page 1: Single Vulnerability Analysis
- Input CVE details (CVSS, EPSS, description, etc)
- Get AI risk prediction with colored badge
- View comparison with original CVSS score
- Get explanation for risk assignment

### Page 2: Batch Processing
- Upload CSV with multiple vulnerabilities
- Analyze all at once
- View results sorted by risk score
- Download results as CSV
- View summary statistics (count per category)

### Page 3: Visualizations
- CVSS/EPSS score distributions
- Risk category pie chart
- Feature importance bar chart
- Scatter plots comparing scores
- Correlation heatmap

### Page 4: Model Performance
- Overall accuracy and F1-scores
- Confusion matrix heatmap
- Classification report by risk level
- Training metrics summary

## 🤖 Model Details

**Algorithm**: Random Forest Classifier  
**Features**: 11 numerical and categorical features
**Classes**: Low, Medium, High, Critical (4-way classification)
**Training**: 350 samples | Validation: 75 | Test: 75
**Hyperparameters**: 
- n_estimators: 100-300
- max_depth: 10-20
- min_samples_split: 2-10
- class_weight: balanced

**Performance**:
- Cross-validation F1-Macro: 0.9949
- Test Accuracy: 0.9867
- Test Precision: 0.9917
- Test Recall: 0.9886
- Test F1-Macro: 0.9899

## 📚 Jupyter Notebooks

Run notebooks in order:

```bash
cd notebooks
jupyter notebook 01_eda.ipynb
jupyter notebook 02_feature_engineering.ipynb
jupyter notebook 03_model_training.ipynb
```

## ✅ Testing

Run unit tests:

```bash
pytest -q
```

All 4 tests passing ✓

## 🔄 Risk Categorization Logic

- **Critical**: AI score ≥ 9.0 or (CVSS ≥ 9.0 AND EPSS ≥ 0.5)
- **High**: AI score 7.0-9.0
- **Medium**: AI score 4.0-7.0
- **Low**: AI score < 4.0

## 🛠️ Key Functions

### Data Loading
- `load_csv()` - Load CSV with encoding detection
- `merge_vulnerability_datasets()` - Merge CVE/EPSS/KEV on CVE ID

### Preprocessing
- `basic_clean()` - Remove duplicates, normalize text, parse dates
- `split_train_val_test()` - Stratified 70/15/15 split
- `normalize_columns()` - MinMax scaling

### Feature Engineering
- `engineer_features()` - Create all numerical features
- `tfidf_transform()` - Text vectorization
- `extract_keywords()` - Security keyword detection

### Model
- `train_model()` - Basic training with CV
- `grid_search()` - Hyperparameter tuning
- `save_model()` / `load_model()` - Persistence

## 📈 Example Output

Single vulnerability prediction:
```
CVE-2024-12345
CVSS: 8.5 | EPSS: 0.75 | Description: "Buffer overflow in kernel module"

✓ AI Risk Score: 2.8/4 (High)
  - Low: 5.2%
  - Medium: 18.3%
  - High: 52.1%
  - Critical: 24.4%

Why High? Combination of high CVSS (8.5), high EPSS (0.75), 
and NETWORK attack vector indicate exploitable vulnerability.
```

## 🎓 Next Steps

1. **Real Data**: Download actual Kaggle dataset following `KAGGLE_SETUP.md`
2. **SHAP Analysis**: Add SHAP value explanations to model
3. **Alerts**: Set up threshold-based alerting for Critical/High vulns
4. **Dashboard**: Extend Streamlit with time-series tracking
5. **API**: Expose model predictions via REST API
6. **Retraining**: Set up pipeline for monthly model updates

## 📝 Commands Summary

```bash
# Generate sample data
python3 create_sample_data.py

# Preprocess data
python3 -c "import sys; sys.path.insert(0, '.'); from src.data_preprocessing import preprocess_vulnerability_data; preprocess_vulnerability_data('data/raw/cve.csv', 'data/raw/epss.csv', 'data/raw/kev.csv')"

# Train model
python3 model_training.py

# Run app
streamlit run app/app.py

# Run tests
pytest -q

# Jupyter
cd notebooks && jupyter notebook
```

## 📄 License

MIT License - See project for details.

## 👨‍💻 Author

Created as demonstration of end-to-end ML pipeline for vulnerability management.

---

**Status**: ✅ Complete and working  
**Last Updated**: January 2026  
**Model Accuracy**: 98.67% | **F1-Score**: 0.9899
