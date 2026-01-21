import pandas as pd
from src.preprocessing import basic_clean, split_train_val_test


def test_basic_clean():
    df = pd.DataFrame({'a': [1,1], 'text': ['  hello ', None]})
    out = basic_clean(df)
    assert out.shape[0] == 1


def test_split():
    df = pd.DataFrame({'x': list(range(100)), 'y': [0]*50 + [1]*50})
    tr, va, te = split_train_val_test(df, 'y')
    assert len(tr) + len(va) + len(te) == 100
