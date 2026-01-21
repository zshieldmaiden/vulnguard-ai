"""
VulnGuard AI - AI-powered vulnerability risk scoring and security analysis platform

Main package for core security analysis modules.
"""

__version__ = "1.0.0"
__author__ = "Security Team"
__license__ = "MIT"

# Import key classes and functions for easier access
from src.blockchain import CVEBlockchain, CVERecord, Block
from src.phishing_analyzer import PhishingAnalyzer, AnalysisHistory
from src.security_analyzer import SecurityAnalyzer, PlatformType, RiskLevel
from src.model import build_model, initialize_blockchain
from src.utils import save_processed, load_processed, log_execution, save_json

__all__ = [
    # Blockchain
    'CVEBlockchain',
    'CVERecord',
    'Block',
    # Phishing Detection
    'PhishingAnalyzer',
    'AnalysisHistory',
    # Security Analysis
    'SecurityAnalyzer',
    'PlatformType',
    'RiskLevel',
    # Model
    'build_model',
    'initialize_blockchain',
    # Utilities
    'save_processed',
    'load_processed',
    'log_execution',
    'save_json',
]
