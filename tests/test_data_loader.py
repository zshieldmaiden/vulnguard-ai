import pytest
from src.data_loader import load_csv
import os


def test_load_missing_file():
    with pytest.raises(FileNotFoundError):
        load_csv('nonexistent_file.csv')


def test_load_sample(tmp_path):
    p = tmp_path / 'sample.csv'
    p.write_text('a,b\n1,2')
    df = load_csv(str(p))
    assert df.shape[0] == 1
