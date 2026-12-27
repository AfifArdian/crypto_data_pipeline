import sqlite3
from datetime import datetime
from collections.abc import Iterable

def create_crypto_table(connection: sqlite3.Connection) -> None:
    """
    Create the crypto_prices table in the SQLite database.

    This function creates a table named crypto_prices to store
    historical cryptocurrency OHLCV (Open, High, Low, Close,
    Volume) data.

    The table contains six columns: timestamp, open, high, low,
    close, and volume. The timestamp column is defined as the
    primary key to ensure that each record has a unique timestamp.

    All OHLCV numerical columns are defined as NOT NULL to prevent
    the insertion of missing values.

    :param connection: An active SQLite database connection.
    :type connection: sqlite3.Connection

    :return: None.
    :rtype: None

    :raises sqlite3.OperationalError: If the table already exists or an SQL execution error occurs.

    :Example:

    >>> connection = sqlite3.connect("crypto.db")
    >>> create_crypto_table(connection)
    >>> connection.execute(
    ...     "SELECT name FROM sqlite_master WHERE type='table'"
    ... ).fetchall()
    [('crypto_prices',)]
    """
    
    cursor = connection.cursor()
    cursor.execute(""" 
        CREATE TABLE crypto_prices (
            timestamp TEXT PRIMARY KEY,
            open REAL NOT NULL,
            high REAL NOT NULL,
            low REAL NOT NULL,
            close REAL NOT NULL,
            volume REAL NOT NULL
        ) 
    """)

def insert_crypto_data(connection: sqlite3.Connection, crypto_data: dict) -> None:
    cursor = connection.cursor()
    
    values = (
        crypto_data["timestamp"],
        crypto_data["open"],
        crypto_data["high"],
        crypto_data["low"],
        crypto_data["close"],
        crypto_data["volume"]
    )
    
    cursor.execute("""
        INSERT INTO crypto_prices 
        (timestamp, open, high, low, close, volume)
        VALUES (?, ?, ?, ?, ?, ?)
    """, values)
    
    connection.commit()
    
def insert_crypto_batch(connection: sqlite3.Connection, crypto_data: list[dict]) -> None:
    cursor = connection.cursor()
    
    try:
        values = [
            (
                data["timestamp"],
                data["open"],
                data["high"],
                data["low"],
                data["close"],
                data["volume"]
            )
            for data in crypto_data 
        ]
        
        cursor.executemany(""" 
            INSERT INTO crypto_prices
            (timestamp, open, high, low, close, volume)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(timestamp) DO NOTHING
        """, values)
        
        connection.commit()
    
    except Exception:
        connection.rollback()
        raise
    
    
def upsert_crypto_batch(connection: sqlite3.Connection, crypto_data: list[dict]) -> None:
    """
    Insert or update multiple cryptocurrency records in the SQLite database.

    This function performs a batch upsert operation on the crypto_prices
    table using the provided cryptocurrency data.

    Each record is converted into a tuple containing its timestamp
    and OHLCV values. If the timestamp is a datetime object, it is
    converted into an ISO 8601 formatted string using isoformat().

    The records are then inserted into the database using executemany().
    If a record with an existing timestamp is found, its OHLCV values
    are updated instead of inserting a duplicate record.

    All database operations are executed within a transaction.
    If the operation completes successfully, the transaction is
    committed. If an exception occurs, the transaction is rolled
    back and the original exception is re-raised.

    :param connection: An active SQLite database connection.
    :type connection: sqlite3.Connection
    :param crypto_data: A list of dictionaries containing cryptocurrency timestamp and OHLCV data.
    :type crypto_data: list[dict]

    :return: None.
    :rtype: None

    :raises KeyError: If a required key is missing from any data dictionary.
    :raises AttributeError: If a timestamp value does not support the isoformat() method when it is a datetime instance.
    :raises sqlite3.Error: If a database operation fails, such as an SQL execution or constraint error.
    :raises Exception: If any other exception occurs during data preparation or database execution. The transaction is rolled back before the exception is re-raised.

    :Example:

    >>> connection = sqlite3.connect("crypto.db")
    >>> crypto_data = [
    ...     {
    ...         "timestamp": datetime(2026, 12, 20, tzinfo=timezone.utc),
    ...         "open": 88000.0,
    ...         "high": 89000.0,
    ...         "low": 87000.0,
    ...         "close": 88500.0,
    ...         "volume": 125.5
    ...     },
    ...     {
    ...         "timestamp": datetime(2026, 12, 21, tzinfo=timezone.utc),
    ...         "open": 88500.0,
    ...         "high": 89500.0,
    ...         "low": 88000.0,
    ...         "close": 89000.0,
    ...         "volume": 140.25
    ...     }
    ... ]
    >>> upsert_crypto_batch(connection, crypto_data)
    >>> connection.execute(
    ...     "SELECT * FROM crypto_prices"
    ... ).fetchall()

    [
        ('2026-12-20T00:00:00+00:00', 88000.0, 89000.0, 87000.0, 88500.0, 125.5),
        ('2026-12-21T00:00:00+00:00', 88500.0, 89500.0, 88000.0, 89000.0, 140.25)
    ]
    """
    
    cursor = connection.cursor()
    
    try:
        values = [
            (
                data["timestamp"].isoformat()
                if isinstance(data["timestamp"], datetime)
                else data["timestamp"],
                data["open"],
                data["high"],
                data["low"],
                data["close"],
                data["volume"]
            )
            for data in crypto_data 
        ]
        
        cursor.executemany(""" 
            INSERT INTO crypto_prices
            (timestamp, open, high, low, close, volume)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(timestamp) DO UPDATE SET
                open = excluded.open,
                high = excluded.high,
                low = excluded.low,
                close = excluded.close,
                volume = excluded.volume
        """, values)
        
        connection.commit()
    
    except Exception:
        connection.rollback()
        raise