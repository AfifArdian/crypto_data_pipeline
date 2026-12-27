import pytest
import sqlite3
import numpy as np
from unittest.mock import Mock, patch
from datetime import datetime, timezone

from src.extract import extract_crypto_data
from src.transform import transform_crypto_data
from src.validation import validate_ohlcv
from src.pipeline import process_crypto_batch, run_crypto_pipeline
from src.database import create_crypto_table


def test_extract_transform_integration():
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
            "0"
        ],
        [
            1499040000000,     
            "85000.00",      
            "87000.00",     
            "84000.00",      
            "86000.00",      
            "120.50", 
            1499644799999,     
            "2434.19055334",   
            308,               
            "1756.87402397",   
            "28.46694368",    
            "0"               
        ]
    ]

    with patch("src.extract.requests.get") as mock_get:
        mock_get.return_value = mock_response

        raw_data = extract_crypto_data()

        result = [transform_crypto_data(record)for record in raw_data]

        list_columns = [
            "open", "high", "low", "close", "volume"
        ]

        assert isinstance(result, list)
        assert len(result) == 2
        assert result[0]["close"] == 96000.00
        assert result[1]["close"] == 86000.00

        for record in result:
            assert isinstance(record, dict)
            assert isinstance(record["timestamp"], datetime)
            assert record["timestamp"].tzinfo == timezone.utc

            for col in list_columns:
                assert isinstance(record[col], float)
                
        mock_get.assert_called_once_with(
            "https://api.binance.com/api/v3/klines",
            params={
                "symbol": "BTCUSDT",
                "interval": "1d",
                "limit": 10
            },
            timeout=10
        )

def test_extract_transform_integration_invalid_data():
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
            "0"
        ],
        [
            1699040000000,     
            "85000.00",      
            "87000.00",     
            "84000.00",      
            "abc",      
            "120.50", 
            1499644799999,     
            "2434.19055334",   
            308,               
            "1756.87402397",   
            "28.46694368",    
            "0"               
        ]
    ]
    
    with patch("src.extract.requests.get") as mock_get:
        mock_get.return_value = mock_response
        
        raw_data = extract_crypto_data()
        
        with pytest.raises(ValueError, match="Kolom close memiliki nilai numerik yang tidak valid"):
            result = [transform_crypto_data(record) for record in raw_data]
            
            
def test_extract_transform_validation_integration():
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
            "0"
        ]
    ]
    
    with patch("src.extract.requests.get") as mock_get:
        mock_get.return_value = mock_response
        
        raw_data = extract_crypto_data()
        
        transformed_data = [transform_crypto_data(record) for record in raw_data]
        
        for record in transformed_data:
            assert validate_ohlcv(record) is True
            

def test_extract_transform_validation_integration_invalid_data():
    mock_response = Mock()

    mock_response.json.return_value = [
        [
            1798070400000,
            "96000.00",
            "95000.00",
            "93000.00",
            "94000.00",
            "120.50",
            1499644799999,
            "2434.19055334",
            308,
            "1756.87402397",
            "28.46694368",
            "0"
        ]
    ]
    
    with patch("src.extract.requests.get") as mock_get:
        mock_get.return_value = mock_response
        
        raw_data = extract_crypto_data()
        
        transformed_data = [transform_crypto_data(record) for record in raw_data]
        
        with pytest.raises(ValueError, match="Harga High tidak boleh lebih kecil dari Open, Low, atau Close"):
            for record in transformed_data:
                validate_ohlcv(record)    

def test_run_crypto_pipeline():
    try:
        connection = sqlite3.connect(":memory:")
        
        create_crypto_table(connection)
        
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
                "0"
            ],
            [
                1778070400000,     
                "85000.00",      
                "87000.00",     
                "84000.00",      
                "86000.00",      
                "120.50", 
                1499644799999,     
                "2434.19055334",   
                308,               
                "1756.87402397",   
                "28.46694368",    
                "0"               
            ]
        ]
        
        with patch("src.extract.requests.get") as mock_get:
            mock_get.return_value = mock_response
            
            run_crypto_pipeline(connection)
            
            cursor = connection.cursor()
            
            cursor.execute("""
                SELECT *
                FROM crypto_prices
                ORDER BY timestamp
            """)
            
            result = cursor.fetchall()
            
            assert len(result) == 2
            assert result[0][1:] == (85000.00, 87000.00, 84000.00, 86000.00, 120.50)
            assert result[1][1:] == (95000.00, 97000.00, 94000.00, 96000.00, 120.50)
            mock_get.assert_called_once_with(
                "https://api.binance.com/api/v3/klines",
                params={
                    "symbol": "BTCUSDT",
                    "interval": "1d",
                    "limit": 10
                },
                timeout=10
            )
    
    finally:
        connection.close()
        
def test_run_crypto_pipeline_invalid_data():
    try:
        connection = sqlite3.connect(":memory:")
        
        create_crypto_table(connection)
        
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
                "0"
            ],
            [
                1778070400000,     
                "86000.00",      
                "85000.00",     
                "83000.00",      
                "84000.00",      
                "120.50", 
                1499644799999,     
                "2434.19055334",   
                308,               
                "1756.87402397",   
                "28.46694368",    
                "0"               
            ]
        ]
        
        with patch("src.extract.requests.get") as mock_get:
            mock_get.return_value = mock_response
            
            with pytest.raises(ValueError, match="Harga High tidak boleh lebih kecil dari Open, Low, atau Close"):
                run_crypto_pipeline(connection)
                
            cursor = connection.cursor()
            
            cursor.execute("SELECT * FROM crypto_prices")
            result = cursor.fetchall()
            
            assert len(result) == 0
            mock_get.assert_called_once_with(
                "https://api.binance.com/api/v3/klines",
                params={
                    "symbol": "BTCUSDT",
                    "interval": "1d",
                    "limit": 10
                },
                timeout=10
            )
        
    finally:
        connection.close()