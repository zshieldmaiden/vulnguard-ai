"""utils.py

Small utility functions for logging and saving intermediate data.
"""
import pandas as pd
import os
import logging
from pathlib import Path
from typing import Optional
from functools import wraps
import json

# Configure logging
logger = logging.getLogger(__name__)

# Setup logging handlers if not already configured
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


def save_processed(df: pd.DataFrame, name: str) -> str:
    """
    Save processed DataFrame to CSV file.
    
    Args:
        df: DataFrame to save
        name: Filename to save as
        
    Returns:
        Path to saved file
        
    Raises:
        ValueError: If DataFrame is empty
        IOError: If file write fails
    """
    if df is None or df.empty:
        raise ValueError("Cannot save empty DataFrame")
    
    try:
        os.makedirs('data/processed', exist_ok=True)
        path = os.path.join('data/processed', name)
        df.to_csv(path, index=False)
        logger.info(f"✅ Saved {len(df)} rows to {path}")
        return path
    except IOError as e:
        logger.error(f"❌ Failed to save file {name}: {e}")
        raise


def load_processed(name: str) -> pd.DataFrame:
    """
    Load processed DataFrame from CSV file.
    
    Args:
        name: Filename to load
        
    Returns:
        Loaded DataFrame
        
    Raises:
        FileNotFoundError: If file doesn't exist
        IOError: If file read fails
    """
    path = os.path.join('data/processed', name)
    
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    
    try:
        df = pd.read_csv(path)
        logger.info(f"✅ Loaded {len(df)} rows from {path}")
        return df
    except IOError as e:
        logger.error(f"❌ Failed to load file {name}: {e}")
        raise


def log_execution(func):
    """Decorator to log function execution with timing."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        import time
        logger.info(f"🚀 Starting {func.__name__}")
        start = time.time()
        try:
            result = func(*args, **kwargs)
            duration = time.time() - start
            logger.info(f"✅ Completed {func.__name__} in {duration:.2f}s")
            return result
        except Exception as e:
            duration = time.time() - start
            logger.error(f"❌ Failed {func.__name__} after {duration:.2f}s: {e}")
            raise
    return wrapper


def save_json(data: dict, filename: str, directory: str = "data/") -> str:
    """Save dictionary as JSON file."""
    try:
        Path(directory).mkdir(parents=True, exist_ok=True)
        path = os.path.join(directory, filename)
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
        logger.info(f"✅ Saved JSON to {path}")
        return path
    except IOError as e:
        logger.error(f"❌ Failed to save JSON: {e}")
        raise
