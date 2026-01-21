"""
Tests for data_loader module
"""
import pytest
import pandas as pd
from pathlib import Path
from src.data_loader import load_csv


class TestDataLoader:
    """Test suite for data loading functions"""
    
    def test_load_csv_success(self, tmp_path):
        """Test successful CSV loading"""
        # Create test CSV file
        csv_file = tmp_path / "test.csv"
        df = pd.DataFrame({'col1': [1, 2, 3], 'col2': ['a', 'b', 'c']})
        df.to_csv(csv_file, index=False)
        
        # Load and verify
        loaded_df = load_csv(str(csv_file))
        assert isinstance(loaded_df, pd.DataFrame)
        assert len(loaded_df) == 3
        assert list(loaded_df.columns) == ['col1', 'col2']
    
    def test_load_csv_missing_file(self):
        """Test loading non-existent file"""
        with pytest.raises(FileNotFoundError):
            load_csv('/nonexistent/path/file.csv')
    
    def test_load_csv_empty_file(self, tmp_path):
        """Test loading empty CSV"""
        csv_file = tmp_path / "empty.csv"
        csv_file.write_text("")
        
        with pytest.raises(Exception):  # Should raise error on empty file
            load_csv(str(csv_file))
    
    def test_load_csv_invalid_path(self):
        """Test with invalid path type"""
        with pytest.raises((TypeError, FileNotFoundError)):
            load_csv(None)
