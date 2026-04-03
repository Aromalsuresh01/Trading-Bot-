import re

def validate_symbol(symbol: str) -> str:
    """
    Normalize and validate a Binance futures trading pair symbol.

    Converts to uppercase. Checks that the string is alphanumeric and
    between 3-12 characters. Does NOT hit the API (offline check only).

    Args:
        symbol (str): Raw symbol input from the user, e.g. 'btcusdt'.

    Returns:
        str: Uppercased symbol, e.g. 'BTCUSDT'.

    Raises:
        ValueError: If symbol is empty, non-alphanumeric, or out of length range.
    """
    if not symbol:
        raise ValueError("Symbol cannot be empty.")
    
    symbol_upper = symbol.upper()
    
    if not re.match(r'^[A-Z0-9]{3,12}$', symbol_upper):
        raise ValueError(
            f"Invalid symbol: '{symbol}'. Must be alphanumeric and 3-12 characters."
        )
        
    return symbol_upper

def validate_side(side: str) -> str:
    """
    Validate and normalize the order side.

    Args:
        side (str): Raw side input from the user. Case-insensitive.

    Returns:
        str: One of 'BUY' or 'SELL'.

    Raises:
        ValueError: If side is not 'buy', 'sell', 'BUY', or 'SELL'.
    """
    if not side:
        raise ValueError("Side cannot be empty.")
        
    side_upper = side.upper()
    if side_upper not in ['BUY', 'SELL']:
        raise ValueError(f"Invalid side: '{side}'. Must be 'BUY' or 'SELL'.")
        
    return side_upper

def validate_order_type(order_type: str) -> str:
    """
    Validate and normalize the order type.

    Accepted values (case-insensitive): 'market', 'limit', 'stop_market'.

    Args:
        order_type (str): Raw order type from the user.

    Returns:
        str: Uppercased order type, e.g. 'MARKET', 'LIMIT', 'STOP_MARKET'.

    Raises:
        ValueError: If order_type is not one of the accepted values.
    """
    if not order_type:
        raise ValueError("Order type cannot be empty.")
        
    type_upper = order_type.upper()
    allowed_types = ['MARKET', 'LIMIT', 'STOP_MARKET']
    
    if type_upper not in allowed_types:
        raise ValueError(
            f"Invalid order type: '{order_type}'. Must be one of {allowed_types}."
        )
        
    return type_upper

def validate_quantity(quantity: str) -> float:
    """
    Parse and validate order quantity.

    Must be a positive float. Rounds to 3 decimal places.

    Args:
        quantity (str): Raw quantity string from the user, e.g. '0.001'.

    Returns:
        float: Validated quantity, e.g. 0.001.

    Raises:
        ValueError: If quantity cannot be parsed as a float, is zero, or is negative.
    """
    try:
        q_float = float(quantity)
    except (ValueError, TypeError):
        raise ValueError(f"Invalid quantity: '{quantity}'. Must be a number.")
        
    if q_float <= 0:
        raise ValueError("Quantity must be greater than zero.")
        
    return round(q_float, 3)

def validate_price(price: str) -> float:
    """
    Parse and validate order price for LIMIT or STOP_MARKET orders.

    Must be a positive float. Rounds to 2 decimal places.

    Args:
        price (str): Raw price string from the user, e.g. '65000.50'.

    Returns:
        float: Validated price, e.g. 65000.50.

    Raises:
        ValueError: If price cannot be parsed as a float, is zero, or is negative.
    """
    if price is None:
         raise ValueError("Price is required for LIMIT/STOP_MARKET orders.")
         
    try:
        p_float = float(price)
    except (ValueError, TypeError):
        raise ValueError(f"Invalid price: '{price}'. Must be a number.")
        
    if p_float <= 0:
        raise ValueError("Price must be greater than zero.")
        
    return round(p_float, 2)

def validate_stop_price(stop_price: str) -> float:
    """
    Parse and validate stop-trigger price for STOP_MARKET orders.

    Delegates to validate_price internally — same rules apply.

    Args:
        stop_price (str): Raw stop price string from the user.

    Returns:
        float: Validated stop price.

    Raises:
        ValueError: Same as validate_price.
    """
    return validate_price(stop_price)
