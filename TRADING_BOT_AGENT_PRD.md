# 🤖 Agent Implementation Guide — Binance Futures Testnet Trading Bot

> **For AI Coding Agents (Cursor, Copilot, Claude Code, etc.)**
> Read this file in full before writing any code. Follow each task in order.
> Every function MUST have a docstring. No exceptions.

---

## Project Identity

| Field         | Value                                                   |
|---------------|---------------------------------------------------------|
| Project Name  | `trading_bot`                                           |
| Language      | Python 3.10+                                            |
| Exchange      | Binance Futures Testnet (USDT-M)                        |
| Base URL      | `https://testnet.binancefuture.com`                     |
| Entry Point   | `cli.py`                                                |
| Log Output    | `logs/trading_bot.log`                                  |

---

## Directory Structure to Create

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST client wrapper
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # Input validation helpers
│   └── logging_config.py  # Logging setup
├── logs/                  # Auto-created at runtime
│   └── trading_bot.log
├── cli.py                 # CLI entry point (argparse)
├── README.md
├── requirements.txt
└── .env.example
```

---

## Environment & Dependencies

### `requirements.txt` — write this file exactly:

```
requests==2.31.0
python-dotenv==1.0.1
colorama==0.4.6
tabulate==0.9.0
```

> Do NOT use `python-binance`. Use raw `requests` calls only.

### `.env.example` — write this file exactly:

```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

---

## Ordered Implementation Tasks

Complete tasks in this exact sequence. Validate each before proceeding.

---

### TASK 1 — `bot/logging_config.py`

**Goal:** Set up dual logging — console (INFO level, colored) and rotating file (DEBUG level).

**Write one function:**

```python
def setup_logger(name: str) -> logging.Logger:
    """
    Configure and return a named logger with dual output:
    - StreamHandler to stdout at INFO level (colored via colorama)
    - RotatingFileHandler to logs/trading_bot.log at DEBUG level (plain text)

    Log format:
      [YYYY-MM-DD HH:MM:SS] [LEVEL   ] [logger_name] message

    Args:
        name (str): Logger name, typically __name__ of the calling module.

    Returns:
        logging.Logger: Configured logger instance.

    Side effects:
        Creates the logs/ directory if it does not exist.
        Appends to existing log file (does not truncate).
    """
```

**Implementation notes for agent:**
- Use `logging.handlers.RotatingFileHandler` with `maxBytes=5_000_000`, `backupCount=3`
- Format: `%(asctime)s [%(levelname)-8s] [%(name)s] %(message)s`
- Date format: `%Y-%m-%d %H:%M:%S`
- Do NOT use basicConfig — configure root logger only through named loggers
- colorama `init(autoreset=True)` at module level

---

### TASK 2 — `bot/validators.py`

**Goal:** Validate all CLI inputs before any API call is made.

**Write these functions — each must have a full docstring:**

```python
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
```

---

### TASK 3 — `bot/client.py`

**Goal:** Wrap all Binance Futures REST API communication. Handle auth (HMAC-SHA256 signatures), request building, response parsing, and error propagation.

**Write these functions — each must have a full docstring:**

```python
class BinanceFuturesClient:
    """
    Low-level HTTP client for Binance USDT-M Futures Testnet REST API.

    Handles:
    - HMAC-SHA256 request signing for authenticated endpoints
    - Timestamp injection
    - HTTP request execution with timeout and retry
    - Structured error parsing from Binance error response bodies

    Attributes:
        base_url (str): Testnet base URL, always 'https://testnet.binancefuture.com'
        api_key (str): Binance API key loaded from environment.
        api_secret (str): Binance API secret loaded from environment.
        session (requests.Session): Shared session with headers pre-set.
        logger (logging.Logger): Logger for this module.
    """

    def __init__(self):
        """
        Initialize the client by loading credentials from environment variables.

        Reads BINANCE_API_KEY and BINANCE_API_SECRET from .env file (via python-dotenv).
        Sets the X-MBX-APIKEY header on the shared session.

        Raises:
            EnvironmentError: If either API key or secret is missing from the environment.
        """

    def _sign(self, params: dict) -> dict:
        """
        Add HMAC-SHA256 signature and server timestamp to a params dict.

        Appends 'timestamp' (current UTC ms) to params, then computes the
        signature over the full query string using the api_secret, appends
        'signature' to params.

        Args:
            params (dict): Existing query parameters (mutable, modified in-place).

        Returns:
            dict: The same params dict with 'timestamp' and 'signature' added.
        """

    def _request(self, method: str, endpoint: str, params: dict = None, signed: bool = False) -> dict:
        """
        Execute an HTTP request against the Binance Futures Testnet API.

        Logs the full outgoing request (method, endpoint, params — masking secret).
        Logs the raw response (status code, body).
        Parses Binance error bodies (JSON with 'code' and 'msg') and raises BinanceAPIError.

        Args:
            method (str): HTTP method, 'GET' or 'POST'.
            endpoint (str): API path, e.g. '/fapi/v1/order'.
            params (dict, optional): Query or body parameters. Defaults to {}.
            signed (bool): If True, call _sign() before sending. Defaults to False.

        Returns:
            dict: Parsed JSON response body.

        Raises:
            BinanceAPIError: On non-2xx HTTP status or Binance error code in body.
            requests.exceptions.ConnectionError: On network failure.
            requests.exceptions.Timeout: If no response within 10 seconds.
        """

    def get_exchange_info(self) -> dict:
        """
        Fetch exchange metadata for all futures symbols.

        Uses GET /fapi/v1/exchangeInfo. Does not require authentication.
        Useful for validating symbol existence.

        Returns:
            dict: Full exchange info response from Binance.
        """

    def get_account_info(self) -> dict:
        """
        Fetch the authenticated account's balance and position info.

        Uses GET /fapi/v2/account. Requires signing.

        Returns:
            dict: Account info including assets, positions, and margin data.
        """

    def place_order(self, params: dict) -> dict:
        """
        Submit a new order to the Binance Futures Testnet.

        Uses POST /fapi/v1/order. Requires signing.
        Passes params directly — caller (orders.py) is responsible for
        constructing the correct param dict per order type.

        Args:
            params (dict): Order parameters. Required keys vary by order type
                           but always include: symbol, side, type, quantity.

        Returns:
            dict: Order response from Binance including orderId, status,
                  executedQty, avgPrice, etc.

        Raises:
            BinanceAPIError: On any Binance-side rejection.
        """


class BinanceAPIError(Exception):
    """
    Raised when Binance returns a non-success response.

    Attributes:
        code (int): Binance error code from response body (e.g. -1121).
        message (str): Human-readable error message from Binance.
        http_status (int): HTTP status code of the response.
    """

    def __init__(self, code: int, message: str, http_status: int):
        """
        Initialize BinanceAPIError with structured error details.

        Args:
            code (int): Binance internal error code.
            message (str): Binance error description.
            http_status (int): HTTP status from the response.
        """
```

---

### TASK 4 — `bot/orders.py`

**Goal:** Construct order parameter dicts for each order type and delegate to client. Format responses for clean display.

**Write these functions — each must have a full docstring:**

```python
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
```

---

### TASK 5 — `cli.py`

**Goal:** Parse CLI args, run validation, dispatch to the correct order function, print results.

**Structure:** Use `argparse` with subcommands. Top-level parser has one subcommand: `place-order`.

**Arguments for `place-order` subcommand:**

| Arg           | Flag            | Type   | Required | Notes                                  |
|---------------|-----------------|--------|----------|----------------------------------------|
| Symbol        | `--symbol`      | str    | Yes      | e.g. BTCUSDT                           |
| Side          | `--side`        | str    | Yes      | BUY or SELL                            |
| Order type    | `--order-type`  | str    | Yes      | MARKET, LIMIT, or STOP_MARKET          |
| Quantity      | `--quantity`    | str    | Yes      | e.g. 0.001                             |
| Price         | `--price`       | str    | No       | Required if order-type is LIMIT        |
| Stop price    | `--stop-price`  | str    | No       | Required if order-type is STOP_MARKET  |

**Write these functions in `cli.py` — each with a full docstring:**

```python
def build_parser() -> argparse.ArgumentParser:
    """
    Construct and return the argparse ArgumentParser for the trading bot CLI.

    Sets up the top-level parser and registers the 'place-order' subcommand
    with all its arguments (symbol, side, order-type, quantity, price, stop-price).

    Returns:
        argparse.ArgumentParser: Fully configured parser instance.
    """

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

    Side effects:
        Writes to stdout (order summary + response).
        Writes to logs/trading_bot.log.
        Calls sys.exit(1) on failure.
    """

def print_order_summary(symbol: str, side: str, order_type: str, quantity: float, price: float = None, stop_price: float = None) -> None:
    """
    Print a formatted pre-submission order request summary to stdout.

    Displays all validated order parameters in a clean box/table before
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

def main() -> None:
    """
    Entry point for the trading bot CLI.

    Parses sys.argv, dispatches to the appropriate subcommand handler,
    or prints help if no subcommand is provided.

    Returns:
        None
    """
```

---

### TASK 6 — `bot/__init__.py`

Write a module-level docstring only:

```python
"""
bot package — Binance Futures Testnet Trading Bot

Modules:
    client           - Low-level REST client with HMAC auth
    orders           - Order placement logic for MARKET, LIMIT, STOP_MARKET
    validators       - Input validation helpers
    logging_config   - Dual console + file logging setup
"""
```

---

### TASK 7 — `README.md`

Write a README with these exact sections:

```markdown
# Binance Futures Testnet Trading Bot

## Overview
## Requirements
## Setup
### 1. Clone the repo
### 2. Install dependencies
### 3. Configure API credentials
## Running the Bot
### Place a MARKET order
### Place a LIMIT order
### Place a STOP_MARKET order (Bonus)
## CLI Reference
## Example Output
## Log File
## Assumptions
## Error Handling
```

**Include exact runnable commands:**

```bash
# MARKET order
python cli.py place-order --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001

# LIMIT order
python cli.py place-order --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.001 --price 65000.00

# STOP_MARKET order (bonus)
python cli.py place-order --symbol BTCUSDT --side SELL --order-type STOP_MARKET --quantity 0.001 --stop-price 62000.00
```

---

## Logging Specification

Every log entry must follow this format:

```
2024-12-01 14:23:45 [DEBUG   ] [bot.client] POST /fapi/v1/order | params: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.001}
2024-12-01 14:23:46 [DEBUG   ] [bot.client] Response 200 | {'orderId': 12345, 'status': 'FILLED', ...}
2024-12-01 14:23:46 [INFO    ] [bot.orders] ORDER PLACED | MARKET BUY 0.001 BTCUSDT | orderId=12345
```

**Log these events:**

| Event                     | Level   | Location       |
|---------------------------|---------|----------------|
| Outgoing API request      | DEBUG   | client.py      |
| Raw API response body     | DEBUG   | client.py      |
| BinanceAPIError received  | ERROR   | client.py      |
| Network error             | ERROR   | client.py      |
| Validation failure        | WARNING | cli.py         |
| Order placed successfully | INFO    | orders.py      |
| Order failed              | ERROR   | orders.py      |
| CLI startup               | INFO    | cli.py         |

**Do NOT log:**
- API secret or signature values (mask with `***`)
- Full account info response body (too noisy — log only status code)

---

## Error Handling Specification

**Validation errors** — print to stderr, exit code 1, do NOT hit the API:
```
ERROR: Price is required for LIMIT orders. Use --price <value>
```

**BinanceAPIError** — print Binance code and message, exit code 1:
```
ERROR: Binance API Error [-1121]: Invalid symbol.
```

**Network error** — print friendly message, exit code 1:
```
ERROR: Network Error: Could not reach Binance Testnet. Check your internet connection.
```

**Unexpected error** — print error type and message, exit code 1, full traceback to log only:
```
ERROR: Unexpected error: <type>: <message>. See logs/trading_bot.log for details.
```

---

## Output Format Specification

**Pre-submission summary (stdout):**
```
===========================
    ORDER REQUEST SUMMARY
===========================
  Symbol    : BTCUSDT
  Side      : BUY
  Type      : LIMIT
  Quantity  : 0.001
  Price     : 65000.00
===========================
```

**Post-submission response (stdout):**
```
Order placed successfully!

  Order ID     : 4611685018427387903
  Status       : NEW
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : LIMIT
  Orig Qty     : 0.001
  Executed Qty : 0.000
  Avg Price    : 0.00
  Price        : 65000.00
```

---

## Validation Checkpoints

After completing each task, verify before moving to the next:

- [ ] **Task 1:** `from bot.logging_config import setup_logger; logger = setup_logger('test'); logger.info('ok')` — creates `logs/trading_bot.log` with a timestamped entry
- [ ] **Task 2:** `from bot.validators import validate_symbol; validate_symbol('btcusdt')` returns `'BTCUSDT'`; `validate_symbol('')` raises `ValueError`
- [ ] **Task 3:** `from bot.client import BinanceFuturesClient` imports without error; `BinanceFuturesClient().get_exchange_info()` returns valid JSON (no credentials needed)
- [ ] **Task 4:** `from bot.orders import place_market_order, place_limit_order` imports without error
- [ ] **Task 5:** `python cli.py place-order --help` prints all flags with descriptions
- [ ] **Task 6:** `python -c "import bot; print(bot.__doc__)"` prints the package docstring
- [ ] **Task 7 (end-to-end):** `python cli.py place-order --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001` places a real order on testnet, prints orderId, and writes to the log file

---

## Assumptions

1. Testnet only — no mainnet support, no mainnet URL hardcoded anywhere
2. USDT-M futures only (`/fapi/` endpoints)
3. All orders are `reduceOnly=false` by default
4. LIMIT orders use `timeInForce=GTC` by default
5. No local validation of min order size or notional — Binance validates server-side
6. API credentials provided via `.env` file only — no CLI flags for secrets
7. No interactive/prompt mode — all params passed as CLI flags

---

## Grading Criteria Mapping

| Criterion            | Implemented In                        |
|----------------------|---------------------------------------|
| Correctness          | `bot/client.py` + `bot/orders.py`     |
| Code quality         | All modules — every function commented |
| Validation           | `bot/validators.py` + `cli.py`        |
| Error handling       | `bot/client.py` + `cli.py`            |
| Logging quality      | `bot/logging_config.py` + all modules |
| README + runnable    | `README.md`                           |
| Bonus order type     | STOP_MARKET in `bot/orders.py`        |
