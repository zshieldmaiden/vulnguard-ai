# VulnGuard AI - Project Configuration

## Project Structure

```
├── app/                    # Streamlit web application
│   ├── app.py             # Main application entry point
│   ├── blockchain_page.py # Blockchain visualization
│   └── vulnerability_prioritization_page.py
├── src/                   # Core modules
│   ├── blockchain.py      # CVE blockchain implementation
│   ├── model.py          # ML model for vulnerability prediction
│   ├── security_analyzer.py  # Security analysis engine
│   ├── phishing_analyzer.py  # Phishing detection
│   ├── data_loader.py    # Data loading utilities
│   ├── preprocessing.py  # Data preprocessing
│   ├── features.py       # Feature engineering
│   └── utils.py          # Utility functions
├── tests/                # Unit tests
├── data/                 # Data directory
│   ├── raw/             # Raw data files
│   └── processed/       # Processed datasets
├── models/              # Trained models
└── notebooks/           # Jupyter notebooks for EDA
```

## Setup Instructions

### 1. Clone and Install Dependencies
```bash
git clone <repository>
cd Proje_Blog
pip install -r requirements.txt
```

### 2. Download Data
```bash
python download_data.py
```

### 3. Prepare Data
```bash
python create_sample_data.py
python generate_extended_dataset.py
```

### 4. Train Model
```bash
python model_training_new.py
```

### 5. Run Application
```bash
streamlit run app/app.py
```

## Key Features

### 🛡️ Vulnerability Risk Scoring
- Machine Learning-based CVE risk prediction
- CVSS/EPSS score integration
- Real-time risk assessment

### 🔗 Blockchain Audit Trail
- Immutable audit trail for predictions
- SHA-256 cryptographic security
- Full chain verification

### 🎣 Phishing Detection
- Multi-technique email analysis
- URL validation and verification
- Sender authentication checks

### 🔍 Security Analysis
- Multi-platform security scanning
- Dependency vulnerability detection
- Permission-based risk assessment

## Configuration

### Environment Variables
```bash
export STREAMLIT_SERVER_PORT=8501
export KAGGLE_USERNAME=your_username
export KAGGLE_KEY=your_key
```

### Logging Configuration
Logs are configured globally in `src/utils.py`:
```python
logger = logging.getLogger(__name__)
```

## Testing

Run all tests with pytest and coverage:
```bash
pytest tests/ --cov=src --cov-report=html
```

Run specific test modules:
```bash
pytest tests/test_phishing_analyzer.py -v
pytest tests/test_blockchain.py -v
pytest tests/test_model.py -v
```

## Development Guidelines

### Code Quality
- Use type hints for all functions
- Include comprehensive docstrings
- Follow PEP 8 style guide
- Add error handling with logging

### Error Handling
```python
try:
    result = process_data(data)
except ValueError as e:
    logger.error(f"Invalid input: {e}")
    raise
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    raise
```

### Logging
```python
from src.utils import logger

logger.info("Process started")
logger.warning("Warning message")
logger.error("Error message")
```

## Performance Optimization

- Model inference is cached with joblib
- Blockchain verification is parallelized
- Data processing uses vectorized NumPy/Pandas operations
- Streamlit session state reduces redundant computations

## Security Considerations

- No credentials stored in code (use .env files)
- Input validation on all user-facing functions
- Type checking prevents injection attacks
- Blockchain immutability ensures audit integrity

## Troubleshooting

### Import Errors
If you see "module not found" errors:
```bash
pip install -r requirements.txt
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Model Loading Issues
Ensure model file exists in `models/` directory:
```bash
ls -la models/
```

### Blockchain Verification Failed
Check `blockchain_data/` directory permissions:
```bash
chmod 755 blockchain_data/
```

## API Reference

### PhishingAnalyzer
```python
from src.phishing_analyzer import PhishingAnalyzer

analyzer = PhishingAnalyzer()
result = analyzer.analyze_text("Email text here")
# Returns: {'score': int, 'level': str, 'issues': list}
```

### CVEBlockchain
```python
from src.blockchain import CVEBlockchain, CVERecord

blockchain = CVEBlockchain()
record = CVERecord(cve_id="CVE-2024-001", ...)
blockchain.add_cve_record(record)
blockchain.create_block()
```

### SecurityAnalyzer
```python
from src.security_analyzer import SecurityAnalyzer

analyzer = SecurityAnalyzer()
result = analyzer.analyze_source_code("path/to/code")
# Returns: SecurityAnalysisResult
```

## Contributing

1. Create feature branch: `git checkout -b feature/my-feature`
2. Write tests for new code
3. Ensure all tests pass: `pytest tests/`
4. Submit pull request

## License

MIT License - See LICENSE file for details
