import pytest
from datetime import datetime, timezone, timedelta
from src.transform import transform_crypto_data

def test_transform_crypto_data():
    date = datetime.strptime("2026-01-01", '%Y-%m-%d')
    
    raw_record = {
        "timestamp": date.replace(tzinfo=timezone.utc),
        "open": "90000",
        "high": "95000",
        "low": "89000",
        "close": "93000",
        "volume": "1500"
    }

    list_columns = ["open", "high", "low", "close", "volume"]

    result = transform_crypto_data(raw_record)

    # Memeriksa tipe data
    assert isinstance(result["timestamp"], datetime)

    for col in list_columns:
        assert isinstance(result[col], float)

    expected_values = {
        "open": 90000.0,
        "high": 95000.0,
        "low": 89000.0,
        "close": 93000.0,
        "volume": 1500.0
    }

    for col, expected in expected_values.items():
        assert result[col] == expected

    for col in list_columns:
        assert isinstance(raw_record[col], str)
        
def test_transform_crypto_data_with_invalid_numeric_value():
    date = datetime.strptime("2026-01-01", '%Y-%m-%d')
    
    raw_record = {
        "timestamp": date.replace(tzinfo=timezone.utc),
        "open": "abc",
        "high": "95000",
        "low": "89000",
        "close": "93000",
        "volume": "1500"
    }
    
    with pytest.raises(ValueError, match="Kolom open memiliki nilai numerik yang tidak valid"):
        transform_crypto_data(raw_record)
        
def test_transform_crypto_data_with_empty_value():
    date = datetime.strptime("2026-01-01", '%Y-%m-%d')
    
    raw_record = {
        "timestamp": date.replace(tzinfo=timezone.utc),
        "open": "90000",
        "high": "95000",
        "low": None,
        "close": "93000",
        "volume": "1500"
    }
    
    with pytest.raises(ValueError, match="Kolom low memiliki nilai kosong"):
        transform_crypto_data(raw_record)
        
def test_transform_invalid_timestamp_type():
    raw_record = {
        "timestamp": "2026-12-25",
        "open": "abc",
        "high": "95000",
        "low": "89000",
        "close": "93000",
        "volume": "1500"
    }
    
    with pytest.raises(TypeError, match="Timestamp harus berupa datetime"):
        transform_crypto_data(raw_record)
        
def test_transform_invalid_timestamp_timezone():
    date = datetime.strptime("2026-01-01", '%Y-%m-%d')
        
    raw_record = {
        "timestamp": date,
        "open": "90000",
        "high": "95000",
        "low": "89000",
        "close": "93000",
        "volume": "1500"
    }
    
    with pytest.raises(ValueError, match="Timestamp harus menggunakan UTC"):
        transform_crypto_data(raw_record)
        
def test_transform_invalid_timestamp_timezone_offset():
    raw_record = {
        "timestamp": datetime(2026, 1, 1, tzinfo=timezone(timedelta(hours=7))),
        "open": "90000",
        "high": "95000",
        "low": "89000",
        "close": "93000",
        "volume": "1500"
    }
        
    with pytest.raises(ValueError, match="Timestamp harus menggunakan UTC"):
        transform_crypto_data(raw_record)