from tabulate import tabulate
from bot.client import BinanceFuturesClient, BinanceAPIError
from bot.logging_config import setup_logger

logger = setup_logger("bot.orders")

def place_market_order(client: BinanceFuturesClient, symbol: str, side: str, quantity: float) -> dict:
    """
    Place a MARKET order on Binance Futures Testnet.

    Constructs the minimal required params for a market order:
    { symbol, side, type='MARKET', quantity }

    Logs a structured summary before placing and after receiving response.

    Args:
        client (BinanceFuturesClient): Authenticated Binance client instance.
        symbol (str): Validated futures pair, e.g. 'BTCUSDT'.
        side (str): 'BUY' or 'SELL'.
        quantity (float): Amount of base asset to trade.

    Returns:
        dict: Binance order response.

    Raises:
        BinanceAPIError: Propagated from client if the order is rejected.
    """
    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": quantity
    }
    
    logger.info(f"PLACING MARKET ORDER | {side} {quantity} {symbol}")
    
    try:
        response = client.place_order(params)
        order_id = response.get("orderId")
        logger.info(f"ORDER PLACED | MARKET {side} {quantity} {symbol} | orderId={order_id}")
        return response
    except BinanceAPIError as e:
        logger.error(f"ORDER FAILED | MARKET {side} {quantity} {symbol} | error={str(e)}")
        raise

def place_limit_order(client: BinanceFuturesClient, symbol: str, side: str, quantity: float, price: float) -> dict:
    """
    Place a LIMIT order (GTC) on Binance Futures Testnet.

    Constructs params: { symbol, side, type='LIMIT', quantity, price, timeInForce='GTC' }

    Logs a structured summary before placing and after receiving response.

    Args:
        client (BinanceFuturesClient): Authenticated Binance client instance.
        symbol (str): Validated futures pair.
        side (str): 'BUY' or 'SELL'.
        quantity (float): Amount of base asset to trade.
        price (float): Limit price. Must be > 0.

    Returns:
        dict: Binance order response.

    Raises:
        BinanceAPIError: Propagated from client if the order is rejected.
        ValueError: If price is not provided or is <= 0.
    """
    if price is None or price <= 0:
        raise ValueError("Price is required and must be greater than zero for LIMIT orders.")

    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": "GTC"
    }

    logger.info(f"PLACING LIMIT ORDER | {side} {quantity} {symbol} @ {price}")

    try:
        response = client.place_order(params)
        order_id = response.get("orderId")
        logger.info(f"ORDER PLACED | LIMIT {side} {quantity} {symbol} @ {price} | orderId={order_id}")
        return response
    except BinanceAPIError as e:
        logger.error(f"ORDER FAILED | LIMIT {side} {quantity} {symbol} @ {price} | error={str(e)}")
        raise

def place_stop_market_order(client: BinanceFuturesClient, symbol: str, side: str, quantity: float, stop_price: float) -> dict:
    """
    Place a STOP_MARKET order on Binance Futures Testnet. (Bonus order type)

    Constructs params: { symbol, side, type='STOP_MARKET', quantity, stopPrice }

    A stop-market triggers a market order when the mark price hits stopPrice.
    No price param is needed — execution happens at market upon trigger.

    Logs a structured summary before placing and after receiving response.

    Args:
        client (BinanceFuturesClient): Authenticated Binance client instance.
        symbol (str): Validated futures pair.
        side (str): 'BUY' or 'SELL'.
        quantity (float): Amount of base asset to trade.
        stop_price (float): Price level that triggers the market order.

    Returns:
        dict: Binance order response.

    Raises:
        BinanceAPIError: Propagated from client.
    """
    if stop_price is None or stop_price <= 0:
        raise ValueError("Stop price is required and must be greater than zero for STOP_MARKET orders.")

    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP_MARKET",
        "quantity": quantity,
        "stopPrice": stop_price
    }

    logger.info(f"PLACING STOP_MARKET ORDER | {side} {quantity} {symbol} stop @ {stop_price}")

    try:
        response = client.place_order(params)
        order_id = response.get("orderId")
        logger.info(f"ORDER PLACED | STOP_MARKET {side} {quantity} {symbol} stop @ {stop_price} | orderId={order_id}")
        return response
    except BinanceAPIError as e:
        logger.error(f"ORDER FAILED | STOP_MARKET {side} {quantity} {symbol} stop @ {stop_price} | error={str(e)}")
        raise

def format_order_response(response: dict) -> str:
    """
    Format a Binance order response dict into a human-readable summary string.

    Extracts and presents: orderId, symbol, side, type, status,
    origQty, executedQty, avgPrice (if present), and price (for LIMIT).

    Uses tabulate for aligned key-value output if available.

    Args:
        response (dict): Raw Binance order response JSON.

    Returns:
        str: Multiline formatted string ready for stdout printing.
    """
    fields = [
        ("Order ID", response.get("orderId")),
        ("Status", response.get("status")),
        ("Symbol", response.get("symbol")),
        ("Side", response.get("side")),
        ("Type", response.get("type")),
        ("Orig Qty", response.get("origQty")),
        ("Executed Qty", response.get("executedQty")),
        ("Avg Price", response.get("avgPrice", "0.00")),
    ]
    
    # Add Price for LIMIT orders or if explicitly present
    if "price" in response and float(response["price"]) > 0:
        fields.append(("Price", response["price"]))
        
    # Add Stop Price for STOP_MARKET
    if "stopPrice" in response and float(response["stopPrice"]) > 0:
        fields.append(("Stop Price", response["stopPrice"]))

    return tabulate(fields, tablefmt="plain")
