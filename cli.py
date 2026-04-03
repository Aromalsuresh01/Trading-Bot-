import sys
import argparse
import requests
import json
from bot.logging_config import setup_logger
from bot.validators import (
    validate_symbol, validate_side, validate_order_type, 
    validate_quantity, validate_price, validate_stop_price
)
from bot.client import BinanceFuturesClient, BinanceAPIError
from bot.orders import (
    place_market_order, place_limit_order, 
    place_stop_market_order, format_order_response
)

logger = setup_logger("cli")

def build_parser() -> argparse.ArgumentParser:
    """
    Construct and return the argparse ArgumentParser for the trading bot CLI.

    Sets up the top-level parser and registers the 'place-order' subcommand
    with all its arguments (symbol, side, order-type, quantity, price, stop-price).

    Returns:
        argparse.ArgumentParser: Fully configured parser instance.
    """
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot CLI"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # place-order subcommand
    place_order_parser = subparsers.add_parser(
        "place-order", help="Place a new order on Binance Futures Testnet"
    )
    place_order_parser.add_argument(
        "--symbol", type=str, required=True, help="Trading pair (e.g., BTCUSDT)"
    )
    place_order_parser.add_argument(
        "--side", type=str, required=True, choices=["BUY", "SELL", "buy", "sell"], 
        help="Order side (BUY or SELL)"
    )
    place_order_parser.add_argument(
        "--order-type", type=str, required=True, 
        choices=["MARKET", "LIMIT", "STOP_MARKET", "market", "limit", "stop_market"],
        help="Order type (MARKET, LIMIT, or STOP_MARKET)"
    )
    place_order_parser.add_argument(
        "--quantity", type=str, required=True, help="Order quantity (e.g., 0.001)"
    )
    place_order_parser.add_argument(
        "--price", type=str, help="Limit price (Required for LIMIT order)"
    )
    place_order_parser.add_argument(
        "--stop-price", type=str, help="Stop trigger price (Required for STOP_MARKET order)"
    )

    return parser

def print_order_summary(symbol: str, side: str, order_type: str, quantity: float, price: float = None, stop_price: float = None) -> None:
    """
    Print a formatted pre-submission order request summary to stdout.

    Displays all validated order parameters in a clean box before
    the API call is made. Useful for user confirmation awareness.

    Args:
        symbol (str): Trading pair, e.g. 'BTCUSDT'.
        side (str): 'BUY' or 'SELL'.
        order_type (str): 'MARKET', 'LIMIT', or 'STOP_MARKET'.
        quantity (float): Order quantity.
        price (float, optional): Limit price. Only shown for LIMIT orders.
        stop_price (float, optional): Stop trigger. Only shown for STOP_MARKET.

    Returns:
        None
    """
    print("\n===========================")
    print("    ORDER REQUEST SUMMARY")
    print("===========================")
    print(f"  Symbol    : {symbol}")
    print(f"  Side      : {side}")
    print(f"  Type      : {order_type}")
    print(f"  Quantity  : {quantity}")
    if order_type == "LIMIT":
        print(f"  Price     : {price:.2f}")
    if order_type == "STOP_MARKET":
        print(f"  Stop Price: {stop_price:.2f}")
    print("===========================\n")

def handle_place_order(args: argparse.Namespace) -> None:
    """
    Handler for the 'place-order' CLI subcommand.

    Orchestrates the full order placement flow:
    1. Validate all user inputs via validators.py
    2. Print a formatted order request summary to stdout
    3. Instantiate BinanceFuturesClient
    4. Dispatch to the correct order function (market/limit/stop_market)
    5. Print formatted order response on success
    6. Print a clear SUCCESS or FAILURE message

    Handles BinanceAPIError, ValueError, and unexpected exceptions
    with user-friendly error messages and non-zero exit codes.

    Args:
        args (argparse.Namespace): Parsed CLI arguments from argparse.

    Returns:
        None
    """
    try:
        # 1. Validation
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        
        price = None
        if order_type == "LIMIT":
            if not args.price:
                logger.warning("Validation failure: Price missing for LIMIT order")
                print("ERROR: Price is required for LIMIT orders. Use --price <value>", file=sys.stderr)
                sys.exit(1)
            price = validate_price(args.price)
            
        stop_price = None
        if order_type == "STOP_MARKET":
            if not args.stop_price:
                logger.warning("Validation failure: Stop price missing for STOP_MARKET order")
                print("ERROR: Stop price is required for STOP_MARKET orders. Use --stop-price <value>", file=sys.stderr)
                sys.exit(1)
            stop_price = validate_stop_price(args.stop_price)

        # 2. Pre-submission summary
        print_order_summary(symbol, side, order_type, quantity, price, stop_price)

        # 3. Client instantiation
        client = BinanceFuturesClient()

        # 4. Dispatch
        if order_type == "MARKET":
            response = place_market_order(client, symbol, side, quantity)
        elif order_type == "LIMIT":
            response = place_limit_order(client, symbol, side, quantity, price)
        elif order_type == "STOP_MARKET":
            response = place_stop_market_order(client, symbol, side, quantity, stop_price)
        else:
            raise ValueError(f"Unknown order type: {order_type}")

        # 5. Success Output
        print("Order placed successfully!\n")
        print(format_order_response(response))

    except ValueError as e:
        logger.warning(f"Validation failure: {str(e)}")
        print(f"ERROR: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except BinanceAPIError as e:
        print(f"ERROR: Binance API Error [{e.code}]: {e.message}", file=sys.stderr)
        sys.exit(1)
    except requests.exceptions.ConnectionError:
        logger.error("Network Error: Could not reach Binance Testnet")
        print("ERROR: Network Error: Could not reach Binance Testnet. Check your internet connection.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        logger.exception("Unexpected error occurred")
        print(f"ERROR: Unexpected error: {type(e).__name__}: {str(e)}. See logs/trading_bot.log for details.", file=sys.stderr)
        sys.exit(1)

def main() -> None:
    """
    Entry point for the trading bot CLI.

    Parses sys.argv, dispatches to the appropriate subcommand handler,
    or prints help if no subcommand is provided.

    Returns:
        None
    """
    logger.info("CLI starting up")
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "place-order":
        handle_place_order(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
