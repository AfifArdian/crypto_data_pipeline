import sqlite3
import pytest
import numpy as np

from src.database import create_crypto_table, insert_crypto_data, insert_crypto_batch, upsert_crypto_batch

def test_database_is_exist():
    connection = sqlite3.connect(":memory:")

    try:
        create_crypto_table(connection)

        cursor = connection.cursor()
        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name = 'crypto_prices';
        """)

        result = cursor.fetchone()

        assert result == ("crypto_prices",)

    finally:
        connection.close()
        

def test_crypto_table_schema():
    connection = sqlite3.connect(":memory:")
    
    try:
        create_crypto_table(connection)
        
        cursor = connection.cursor()
        
        cursor.execute("PRAGMA table_info(crypto_prices)")
        result_columns = [row[1] for row in cursor.fetchall()]
        
        expected_result = ["timestamp", "open", "high", "low", "close", "volume"]
        
        assert result_columns == expected_result
        
    finally:
        connection.close()
        
def test_insert_crypto_data():
    connection = sqlite3.connect(":memory:")    
    
    crypto_data = {
        "timestamp": "2026-01-01",
        "open": 90000.0,
        "high": 95000.0,
        "low": 89000.0,
        "close": 93000.0,
        "volume": 1500.0
    }
    
    try:
        cursor = connection.cursor()
        
        create_crypto_table(connection)
        
        insert_crypto_data(connection, crypto_data)
        
        cursor.execute("""
            SELECT * FROM crypto_prices
            WHERE timestamp = ?
        """, ("2026-01-01",)
        )
        
        result = cursor.fetchone()
        
        expected_result = ("2026-01-01", 90000.0, 95000.0, 89000.0, 93000.0, 1500.0)
        
        assert result == expected_result
        
    finally:
        connection.close()
        

def test_insert_duplicate_timestamp():
    connection = sqlite3.connect(":memory:")    
    
    crypto_data = {
        "timestamp": "2026-01-01",
        "open": 90000.0,
        "high": 95000.0,
        "low": 89000.0,
        "close": 93000.0,
        "volume": 1500.0
    }
    
    duplicate_data = {
        "timestamp": "2026-01-01",
        "open": 91000.0,
        "high": 96000.0,
        "low": 90000.0,
        "close": 94000.0,
        "volume": 1600.0
    }
    
    try:        
        create_crypto_table(connection)
        
        insert_crypto_data(connection, crypto_data)
        
        with pytest.raises(sqlite3.IntegrityError):
            insert_crypto_data(connection, duplicate_data)
        
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()

        cursor.execute("SELECT * FROM crypto_prices")

        result = cursor.fetchall()

        assert len(result) == 1
        assert result[0]["timestamp"] == "2026-01-01"
        
    finally:
        connection.close()
        

#================================================================
# Test insert_crypto_batch()
#================================================================

def test_insert_crypto_batch_with_valid_data():
    connection = sqlite3.connect(":memory:")
    
    crypto_data = [
        {
            "timestamp": "2026-01-01",
            "open": 90000.0,
            "high": 95000.0,
            "low": 89000.0,
            "close": 93000.0,
            "volume": 1500.0
        },
        {
            "timestamp": "2026-01-02",
            "open": 93000.0,
            "high": 97000.0,
            "low": 92000.0,
            "close": 96000.0,
            "volume": 1800.0
        },
        {
            "timestamp": "2026-01-03",
            "open": 94000.0,
            "high": 98000.0,
            "low": 93000.0,
            "close": 97000.0,
            "volume": 2000.0
        }
    ]
    
    try:
        create_crypto_table(connection)
        
        insert_crypto_batch(connection, crypto_data)
        
        cursor = connection.cursor()
        
        cursor.execute("SELECT * FROM crypto_prices ORDER BY timestamp")
        result = cursor.fetchall()
        
        expected_result = [
            ("2026-01-01", 90000.0, 95000.0, 89000.0, 93000.0, 1500.0),
            ("2026-01-02", 93000.0, 97000.0, 92000.0, 96000.0, 1800.0),
            ("2026-01-03", 94000.0, 98000.0, 93000.0, 97000.0, 2000.0)
        ]
        
        assert result == expected_result
    
    finally:
        connection.close()
        
        
def test_insert_crypto_batch_with_invalid_data():
    connection = sqlite3.connect(":memory:")
    
    crypto_data = [
        {
            "timestamp": "2026-01-01",
            "open": 90000.0,
            "high": 95000.0,
            "low": 89000.0,
            "close": 93000.0,
            "volume": 1500.0
        },
        {
            "timestamp": "2026-01-02",
            "open": 93000.0,
            "high": 97000.0,
            "low": 92000.0,
            "close": 96000.0,
            "volume": 1800.0
        },
        {
            "timestamp": "2026-01-03",
            "open": np.nan,
            "high": 98000.0,
            "low": 93000.0,
            "close": 97000.0,
            "volume": 2000.0
        }
    ]
    
    try:
        create_crypto_table(connection)
        
        with pytest.raises(sqlite3.IntegrityError):
            insert_crypto_batch(connection, crypto_data)
        
        cursor = connection.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM crypto_prices")
        result = cursor.fetchone()
        
        assert result[0] == 0
        
    finally:
        connection.close()
        

def test_insert_crypto_batch_with_same_data():
    connection = sqlite3.connect(":memory:")
    
    crypto_data = [
        {
            "timestamp": "2026-01-01",
            "open": 90000.0,
            "high": 95000.0,
            "low": 89000.0,
            "close": 93000.0,
            "volume": 1500.0
        },
        {
            "timestamp": "2026-01-02",
            "open": 93000.0,
            "high": 97000.0,
            "low": 92000.0,
            "close": 96000.0,
            "volume": 1800.0
        },
        {
            "timestamp": "2026-01-03",
            "open": 94000.0,
            "high": 98000.0,
            "low": 93000.0,
            "close": 97000.0,
            "volume": 2000.0
        }
    ]
    
    try:
        create_crypto_table(connection)
        
        insert_crypto_batch(connection, crypto_data)
        insert_crypto_batch(connection, crypto_data)
        
        cursor = connection.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM crypto_prices")
        result = cursor.fetchone()

        assert result[0] == 3
    
    finally:
        connection.close()
        

#================================================================
# Test upsert_crypto_batch()
#================================================================
def test_upsert_crypto_batch_with_valid_data():
    connection = sqlite3.connect(":memory:")
    
    crypto_data = [
        {
            "timestamp": "2026-01-01",
            "open": 90000.0,
            "high": 95000.0,
            "low": 89000.0,
            "close": 93000.0,
            "volume": 1500.0
        },
        {
            "timestamp": "2026-01-02",
            "open": 93000.0,
            "high": 97000.0,
            "low": 92000.0,
            "close": 96000.0,
            "volume": 1800.0
        },
        {
            "timestamp": "2026-01-03",
            "open": 94000.0,
            "high": 98000.0,
            "low": 93000.0,
            "close": 97000.0,
            "volume": 2000.0
        }
    ]
    
    try:
        create_crypto_table(connection)
        
        upsert_crypto_batch(connection, crypto_data)
        
        cursor = connection.cursor()
        
        cursor.execute("SELECT * FROM crypto_prices ORDER BY timestamp")
        result = cursor.fetchall()
        
        expected_result = [
            ("2026-01-01", 90000.0, 95000.0, 89000.0, 93000.0, 1500.0),
            ("2026-01-02", 93000.0, 97000.0, 92000.0, 96000.0, 1800.0),
            ("2026-01-03", 94000.0, 98000.0, 93000.0, 97000.0, 2000.0)
        ]
        
        assert result == expected_result
    
    finally:
        connection.close()
        

def test_update_data_with_upsert_crypto_batch():
    connection = sqlite3.connect(":memory:")
    
    crypto_data = [
        {
            "timestamp": "2026-01-01",
            "open": 90000.0,
            "high": 95000.0,
            "low": 89000.0,
            "close": 93000.0,
            "volume": 1500.0
        },
        {
            "timestamp": "2026-01-02",
            "open": 93000.0,
            "high": 97000.0,
            "low": 92000.0,
            "close": 96000.0,
            "volume": 1800.0
        },
        {
            "timestamp": "2026-01-03",
            "open": 94000.0,
            "high": 98000.0,
            "low": 93000.0,
            "close": 97000.0,
            "volume": 2000.0
        }
    ]
    
    new_crypto_data = [
        {
            "timestamp": "2026-01-01",
            "open": 92000.0,
            "high": 96000.0,
            "low": 90000.0,
            "close": 94000.0,
            "volume": 1900.0
        }
    ]
    
    try:
        create_crypto_table(connection)
        
        upsert_crypto_batch(connection, crypto_data)
        upsert_crypto_batch(connection, new_crypto_data)
        
        cursor = connection.cursor()
        
        cursor.execute("SELECT * FROM crypto_prices ORDER BY timestamp")
        result = cursor.fetchall()
        
        expected_result = [
            ("2026-01-01", 92000.0, 96000.0, 90000.0, 94000.0, 1900.0),
            ("2026-01-02", 93000.0, 97000.0, 92000.0, 96000.0, 1800.0),
            ("2026-01-03", 94000.0, 98000.0, 93000.0, 97000.0, 2000.0)
        ]
        
        assert result == expected_result
    
    finally:
        connection.close()
        

def test_upsert_crypto_batch_with_invalid_data():
    connection = sqlite3.connect(":memory:")
    
    crypto_data = [
        {
            "timestamp": "2026-01-01",
            "open": 90000.0,
            "high": 95000.0,
            "low": 89000.0,
            "close": 93000.0,
            "volume": 1500.0
        },
        {
            "timestamp": "2026-01-02",
            "open": 93000.0,
            "high": 97000.0,
            "low": 92000.0,
            "close": 96000.0,
            "volume": 1800.0
        },
        {
            "timestamp": "2026-01-03",
            "open": None,
            "high": 98000.0,
            "low": 93000.0,
            "close": 97000.0,
            "volume": 2000.0
        }
    ]
    
    try:
        create_crypto_table(connection)
        
        with pytest.raises(sqlite3.IntegrityError):
            upsert_crypto_batch(connection, crypto_data)
        
        cursor = connection.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM crypto_prices")
        result = cursor.fetchone()
        
        assert result[0] == 0
        
    finally:
        connection.close()