import sqlite3

from src.extract import extract_crypto_data
from src.database import upsert_crypto_batch
from src.transform import transform_crypto_data
from src.validation import validate_ohlcv

def process_crypto_batch(connection: sqlite3.Connection, raw_data: list[dict]) -> None:
    transformed_data = [transform_crypto_data(data) for data in raw_data]
    
    for data in transformed_data:
        validate_ohlcv(data)
        
    upsert_crypto_batch(connection, transformed_data)
    
def run_crypto_pipeline(connection: sqlite3.Connection, symbol: str = "BTCUSDT", interval: str = "1d", limit: int = 10) -> None:
    raw_data = extract_crypto_data(symbol=symbol, interval=interval, limit=limit)
    
    process_crypto_batch(connection, raw_data)