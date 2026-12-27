import requests
from datetime import datetime, timezone

def extract_crypto_data(symbol: str = "BTCUSDT", interval: str = "1d", limit: int = 10) -> list[dict]:
    """
    Extract historical cryptocurrency market data from Binance API.

    This function retrieves historical candlestick (kline) data
    for the specified cryptocurrency trading pair using the Binance API.
    It fetches data based on the specified interval and limit.

    The retrieved data is validated to ensure that the API response
    has the expected structure and that each candlestick contains
    exactly 12 elements.

    Each candlestick is then converted into a dictionary containing
    its timestamp, opening price, highest price, lowest price,
    closing price, and trading volume. The timestamp is converted
    into a timezone-aware datetime object in UTC.

    :param symbol: The cryptocurrency trading pair to retrieve data for. Defaults to "BTCUSDT".
    :type symbol: str
    :param interval: The candlestick interval. Defaults to "1d".
    :type interval: str
    :param limit: The maximum number of candlesticks to retrieve. Defaults to 10.
    :type limit: int

    :return: A list of dictionaries containing historical cryptocurrency market data.
    :rtype: list[dict]

    :raises requests.exceptions.HTTPError: If the API returns an unsuccessful HTTP status code.
    :raises requests.exceptions.ConnectionError: If a connection error occurs while sending the request.
    :raises requests.exceptions.Timeout: If the request exceeds the specified timeout.
    :raises TypeError: If the API response or an individual candlestick is not a list.
    :raises ValueError: If a candlestick does not contain exactly 12 elements.

    :Example:

    >>> data = extract_crypto_data()
    >>> data = extract_crypto_data("ETHUSDT", interval="1h", limit=5)

    [
        {
            "timestamp": datetime.datetime(2026, 12, 20, 0, 0, tzinfo=datetime.timezone.utc),
            "open": "88000.00",
            "high": "89000.00",
            "low": "87000.00",
            "close": "88500.00",
            "volume": "125.50"
        },
        {
            "timestamp": datetime.datetime(2026, 12, 21, 0, 0, tzinfo=datetime.timezone.utc),
            "open": "88500.00",
            "high": "89500.00",
            "low": "88000.00",
            "close": "89000.00",
            "volume": "140.25"
        }
    ]
    """
    url = "https://api.binance.com/api/v3/klines"
    
    params = {
        "symbol": symbol,
        "interval": interval,
        "limit": limit
    }
    
    response = requests.get(
        url,
        params=params,
        timeout=10
    )
    
    response.raise_for_status()
    
    data = response.json()
    
    if not isinstance(data, list):
        raise TypeError("Response harus berbentuk list")
    
    raw_data = []
    
    for candle in data:
        if not isinstance(candle, list):
            raise TypeError("Candlenya harus berbentuk list")
        
        if len(candle) != 12:
            raise ValueError("Jumlah elemen candle harus 12")
        
        timestamp = datetime.fromtimestamp(
            candle[0] / 1000,
            tz=timezone.utc
        )
        
        data_dict = {
            "timestamp": timestamp,
            "open": candle[1],
            "high": candle[2],
            "low": candle[3],
            "close": candle[4],
            "volume": candle[5]
        }
        
        raw_data.append(data_dict)
        
    return raw_data