import pytest
import numpy as np

from src.validation import validate_ohlcv

def test_validation_with_valid_data():
    valid_data = {
        "open": 100.0,
        "high": 120.0,
        "low": 90.0,
        "close": 110.0,
        "volume": 1000.0
    }
    
    assert validate_ohlcv(valid_data) is True
    
@pytest.mark.parametrize(
    "data, expected_error, error_message",
    [
        (
            {
                "open": np.nan,
                "high": 120.0,
                "low": 90.0,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom open mengandung nilai nan"
        ),
        (   
            {
                "open": 100.0,
                "high": np.nan,
                "low": 90.0,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom high mengandung nilai nan"
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": np.nan,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom low mengandung nilai nan"
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": 90.0,
                "close": np.nan,
                "volume": 1000.0
            },
            ValueError,
            "Kolom close mengandung nilai nan"
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": 90.0,
                "close": 110.0,
                "volume": np.nan
            },
            ValueError,
            "Kolom volume mengandung nilai nan"
        )
    ]
)
def test_validation_with_nan(data, expected_error, error_message):
    with pytest.raises(expected_error, match=error_message):
        validate_ohlcv(data)
        

@pytest.mark.parametrize(
    "data, expected_error, error_message",
    [
        (
            {
                "open": np.inf,
                "high": 120.0,
                "low": 90.0,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom open mengandung nilai infinity"
        ),
        (   
            {
                "open": 100.0,
                "high": np.inf,
                "low": 90.0,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom high mengandung nilai infinity"
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": np.inf,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom low mengandung nilai infinity"
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": 90.0,
                "close": np.inf,
                "volume": 1000.0
            },
            ValueError,
            "Kolom close mengandung nilai infinity"
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": 90.0,
                "close": 110.0,
                "volume": np.inf
            },
            ValueError,
            "Kolom volume mengandung nilai infinity"
        ),
        (
            {
                "open": -np.inf,
                "high": 120.0,
                "low": 90.0,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom open mengandung nilai infinity"
        ),
        (   
            {
                "open": 100.0,
                "high": -np.inf,
                "low": 90.0,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom high mengandung nilai infinity"
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": -np.inf,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom low mengandung nilai infinity"
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": 90.0,
                "close": -np.inf,
                "volume": 1000.0
            },
            ValueError,
            "Kolom close mengandung nilai infinity"
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": 90.0,
                "close": 110.0,
                "volume": -np.inf
            },
            ValueError,
            "Kolom volume mengandung nilai infinity"
        )
    ],
    ids=[
        "positive-infinity-open",
        "positive-infinity-high",
        "positive-infinity-low",
        "positive-infinity-close",
        "positive-infinity-volume",
        "negative-infinity-open",
        "negative-infinity-high",
        "negative-infinity-low",
        "negative-infinity-close",
        "negative-infinity-volume"
    ]
)
def test_validation_with_infinity(data, expected_error, error_message):
    with pytest.raises(expected_error, match=error_message):
        validate_ohlcv(data)

@pytest.mark.parametrize(
    "data, expected_error, error_message",
    [
        (
            {
                "open": 0,
                "high": 120.0,
                "low": 90.0,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom open harus lebih besar dari nol"
        ),
        (   
            {
                "open": 100.0,
                "high": 0,
                "low": 90.0,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom high harus lebih besar dari nol"
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": 0,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom low harus lebih besar dari nol"
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": 90.0,
                "close": 0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom close harus lebih besar dari nol"
        ),
        (
            {
                "open": -100.0,
                "high": 120.0,
                "low": 90.0,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom open harus lebih besar dari nol"
        ),
        (
            {
                "open": 100.0,
                "high": -100.0,
                "low": 90.0,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom high harus lebih besar dari nol"
        ),
        (   
            {
                "open": 100.0,
                "high": 120.0,
                "low": -100.0,
                "close": 110.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom low harus lebih besar dari nol"
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": 90.0,
                "close": -100.0,
                "volume": 1000.0
            },
            ValueError,
            "Kolom close harus lebih besar dari nol"
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": 90.0,
                "close": 110.0,
                "volume": 0
            },
            True,
            None
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": 90.0,
                "close": 110.0,
                "volume": -100.0
            },
            ValueError,
            "Kolom volume tidak boleh negatif"
        )
    ],
    ids=[
        "zero-value-open",
        "zero-value-high",
        "zero-value-low",
        "zero-value-close",
        "negative-value-open",
        "negative-value-high",
        "negative-value-low",
        "negative-value-close",
        "valid-value-volume",
        "negative-value-volume"
    ]
)
def test_validation_with_price_and_volume(data, expected_error, error_message):
    if error_message is not None:
        with pytest.raises(expected_error, match=error_message):
            validate_ohlcv(data)
    else:
        result = validate_ohlcv(data)
        
        assert result is True


@pytest.mark.parametrize(
    "data, expected_error, error_message",
    [
        (
            {
                "open": 100,
                "high": 95,
                "low": 90.0,
                "close": 92,
                "volume": 1000.0
            },
            ValueError,
            "Harga High tidak boleh lebih kecil dari Open, Low, atau Close"
        ),
        (   
            {
                "open": 100.0,
                "high": 120,
                "low": 90.0,
                "close": 110.0,
                "volume": 1000.0
            },
            True,
            None
        ),
        (
            {
                "open": 100.0,
                "high": 110,
                "low": 90,
                "close": 110.0,
                "volume": 1000.0
            },
            True,
            None
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": 105,
                "close": 110,
                "volume": 1000.0
            },
            ValueError,
            "Harga Low tidak boleh lebih besar dari Open, High, atau Close"
        ),
        (
            {
                "open": 100.0,
                "high": 120.0,
                "low": 90.0,
                "close": 110.0,
                "volume": 1000.0
            },
            True,
            None
        ),
        (
            {
                "open": 100.0,
                "high": 110,
                "low": 100.0,
                "close": 110.0,
                "volume": 1000.0
            },
            True,
            None
        )
    ],
    ids=[
        "invalid-high-below-open",
        "valid-high",
        "valid-high-equals-close",
        "invalid-low-above-open",
        "valid-low",
        "valid-low-equals-open"
    ]
)
def test_validation_with_ohlc_consistency(data, expected_error, error_message):
    if error_message is None:
        result = validate_ohlcv(data)
        
        assert result is True
    else:
        with pytest.raises(expected_error, match=error_message):
            validate_ohlcv(data)
