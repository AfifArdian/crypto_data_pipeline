import numpy as np

def validate_ohlcv(data: dict) -> bool:
    """
    Validate cryptocurrency OHLCV data to ensure data integrity.

    This function validates cryptocurrency market data by checking
    for invalid numerical values and ensuring that price and volume
    values satisfy the required constraints.

    The validation process includes checking for NaN and Infinity
    values across all OHLCV fields, ensuring that price values are
    greater than zero, and verifying that volume is non-negative.

    It also validates the relationship between OHLC prices to ensure
    that the High price is not lower than Open, Low, or Close, and
    that the Low price is not higher than Open, High, or Close.

    If all validation checks pass, the function returns True.

    :param data: A dictionary containing cryptocurrency OHLCV data.
    :type data: dict

    :return: True if all OHLCV validation checks pass.
    :rtype: bool

    :raises KeyError: If a required OHLCV key is missing from the input dictionary.
    :raises ValueError: If any OHLCV field contains NaN or Infinity.
    :raises ValueError: If any price value is less than or equal to zero.
    :raises ValueError: If the volume value is negative.
    :raises ValueError: If the High price is lower than Open, Low, or Close.
    :raises ValueError: If the Low price is higher than Open, High, or Close.
    :raises TypeError: If the input values are incompatible with the numerical validation operations.

    :Example:

    >>> data = {
    ...     "open": 88000.0,
    ...     "high": 89000.0,
    ...     "low": 87000.0,
    ...     "close": 88500.0,
    ...     "volume": 125.5
    ... }
    >>> validate_ohlcv(data)
    True

    >>> invalid_data = {
    ...     "open": 88000.0,
    ...     "high": 87000.0,
    ...     "low": 86000.0,
    ...     "close": 88500.0,
    ...     "volume": 125.5
    ... }
    >>> validate_ohlcv(invalid_data)
    ValueError: Harga High tidak boleh lebih kecil dari Open, Low, atau Close
    """
    
    numeric_columns = ["open", "high", "low", "close", "volume"]
    price_columns = ["open", "high", "low", "close"]

    # Validasi NaN dan Infinity
    for col in numeric_columns:
        if np.isnan(data[col]):
            raise ValueError(f"Kolom {col} mengandung nilai nan")

        if np.isinf(data[col]):
            raise ValueError(f"Kolom {col} mengandung nilai infinity")

    # Validasi harga
    for col in price_columns:
        if data[col] <= 0:
            raise ValueError(f"Kolom {col} harus lebih besar dari nol")

    # Validasi volume
    if data["volume"] < 0:
        raise ValueError("Kolom volume tidak boleh negatif")

    # Validasi High
    if data["high"] < max(data["open"], data["low"], data["close"]):
        raise ValueError("Harga High tidak boleh lebih kecil dari Open, Low, atau Close")

    # Validasi Low
    if data["low"] > min(data["open"], data["high"], data["close"]):
        raise ValueError("Harga Low tidak boleh lebih besar dari Open, High, atau Close")

    return True