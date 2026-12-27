import pytest
import requests
from datetime import datetime, timezone
from unittest.mock import Mock, patch

from src.extract import extract_crypto_data

# def test_extract_crypto_data():
#     result = extract_crypto_data()
    
#     assert isinstance(result, list)
#     assert isinstance(result[0]["timestamp"], datetime)
#     assert result[0]["timestamp"].tzinfo == timezone.utc
#     assert len(result) == 10
#     assert set(result[0].keys()) == {
#         "timestamp",
#         "open",
#         "high",
#         "low",
#         "close",
#         "volume"
#     }
    
def test_extract_crypto_data():
    mock_response = Mock()

    mock_response.json.return_value = [
        [
            1798070400000,
            "95000.00",
            "97000.00",
            "94000.00",
            "96000.00",
            "120.50",
            1499644799999,    
            "2434.19055334",   
            308,               
            "1756.87402397",  
            "28.46694368",     
            "0"                        ]
    ]

    with patch("src.extract.requests.get") as mock_get:
        mock_get.return_value = mock_response

        result = extract_crypto_data()

        assert isinstance(result, list)
        assert len(result) == 1
        mock_get.assert_called_once_with(
            "https://api.binance.com/api/v3/klines",
            params = {
                "symbol": "BTCUSDT",
                "interval": "1d",
                "limit": 10
            },
            timeout=10
        )
        assert result[0]["close"] == "96000.00"
        
def test_extract_http_error():
    mock_response = Mock()

    mock_response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("HTTP 500")
    )

    with patch("src.extract.requests.get") as mock_get:
        mock_get.return_value = mock_response

        with pytest.raises(requests.exceptions.HTTPError):
            extract_crypto_data()
            

def test_extract_connection_error():
    with patch("src.extract.requests.get") as mock_get:
        
        mock_get.side_effect = requests.exceptions.ConnectionError(
            "Connection Failed"
        )
        
        with pytest.raises(requests.exceptions.ConnectionError):
            extract_crypto_data()
            
def test_extract_timeout_error():
    with patch("src.extract.requests.get") as mock_get:
        
        mock_get.side_effect = requests.exceptions.Timeout(
            "Response past the deadline."
        )
        
        with pytest.raises(requests.exceptions.Timeout):
            extract_crypto_data()

def test_extract_invalid_json():
    mock_response = Mock()
    
    mock_response.json.side_effect = (
        requests.exceptions.JSONDecodeError(
            "This is not a valid JSON response",
            "{'price': 90000",
            15
        )
    )
    
    with patch("src.extract.requests.get") as mock_get:
        mock_get.return_value = mock_response
        
        with pytest.raises(requests.exceptions.JSONDecodeError):
            extract_crypto_data()
            
def test_extract_invalid_response_structure():
    mock_response = Mock()
    
    mock_response.json.return_value = {
        "timestamp": 1798070400000,
        "open": "95000.00",
        "high": "97000.00",
        "low": "94000.00",
        "close": "96000.00",
        "volume": "120.50"
    }
    
    with patch("src.extract.requests.get") as mock_get:
        mock_get.return_value = mock_response
        
        with pytest.raises(TypeError, match="Response harus berbentuk list"):
            extract_crypto_data()
            
def test_extract_invalid_candle_type():
    mock_response = Mock()
    
    mock_response.json.return_value = [
        {
            "timestamp": 1798070400000,
            "open": "95000.00",
            "high": "97000.00",
            "low": "94000.00",
            "close": "96000.00",
            "volume": "120.50"
        }
    ]
    
    with patch("src.extract.requests.get") as mock_get:
        mock_get.return_value = mock_response
        
        with pytest.raises(TypeError, match="Candlenya harus berbentuk list"):
            extract_crypto_data()
            
def test_extract_invalid_candle_length():
    mock_response = Mock()
    
    mock_response.json.return_value = [
        [
            1798070400000,
            "95000.00",
            "97000.00",
            "94000.00",
            "96000.00",
            "120.50",
        ]
    ]
    
    with patch("src.extract.requests.get") as mock_get:
        mock_get.return_value = mock_response
        
        with pytest.raises(ValueError, match="Jumlah elemen candle harus 12"):
            extract_crypto_data()