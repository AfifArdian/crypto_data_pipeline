from datetime import datetime, timezone

def transform_crypto_data(raw_data: dict) -> dict:
    """
    Transform raw cryptocurrency market data into a standardized format.

    This function processes raw cryptocurrency data by validating
    the timestamp and converting the OHLCV (Open, High, Low, Close,
    Volume) values from strings into floating-point numbers.

    The timestamp must be a datetime object using the UTC timezone.
    Each OHLCV field is also validated to ensure that it does not
    contain a None value or an invalid numeric value.

    The transformed data is returned as a dictionary containing
    the original timestamp and the converted OHLCV values.

    :param raw_data: A dictionary containing the raw cryptocurrency market data.
    :type raw_data: dict

    :return: A dictionary containing the transformed cryptocurrency data with a UTC timestamp and floating-point OHLCV values.
    :rtype: dict

    :raises KeyError: If a required key is missing from the input dictionary.
    :raises TypeError: If the timestamp is not a datetime object.
    :raises ValueError: If the timestamp does not use UTC timezone.
    :raises ValueError: If any OHLCV field contains a None value or an invalid numeric value.

    :Example:

    >>> raw_data = {
    ...     "timestamp": datetime(2026, 12, 20, tzinfo=timezone.utc),
    ...     "open": "88000.00",
    ...     "high": "89000.00",
    ...     "low": "87000.00",
    ...     "close": "88500.00",
    ...     "volume": "125.50"
    ... }
    >>> transformed_data = transform_crypto_data(raw_data)

    {
        "timestamp": datetime.datetime(2026, 12, 20, 0, 0, tzinfo=datetime.timezone.utc),
        "open": 88000.0,
        "high": 89000.0,
        "low": 87000.0,
        "close": 88500.0,
        "volume": 125.5
    }
    """
    
    transformed_data = {}
    
    if not isinstance(raw_data["timestamp"], datetime):
        raise TypeError("Timestamp harus berupa datetime")
    
    if raw_data["timestamp"].tzinfo != timezone.utc:
        raise ValueError("Timestamp harus menggunakan UTC")
    
    transformed_data["timestamp"] = raw_data["timestamp"]
        
    for col in ["open", "high", "low", "close", "volume"]:
        if raw_data[col] is None:
            raise ValueError(
                f"Kolom {col} memiliki nilai kosong"
            )
            
        try:
            transformed_data[col] = float(raw_data[col])
        except ValueError as error:
            raise ValueError(
                f"Kolom {col} memiliki nilai numerik yang tidak valid"
            ) from error
            
    return transformed_data

# Feature branch practice