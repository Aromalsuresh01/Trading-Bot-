# Binance Futures Testnet Trading Bot

## Overview
A lightweight, modular Python CLI tool for placing orders on the Binance Futures Testnet (USDT-M). This bot uses raw `requests` calls with HMAC-SHA256 signing for secure communication, as per the Project Requirements Document (PRD).

## Requirements
- Python 3.10+
- `requests==2.31.0`
- `python-dotenv==1.0.1`
- `colorama==0.4.6`
- `tabulate==0.9.0`

## Setup

### 1. Clone the repo
```bash
git clone <repository-url>
cd tradingbot
```

### 2. Install dependencies
It is recommended to use a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure API credentials
Copy the example environment file and add your Binance Futures Testnet API Key and Secret:
```bash
cp .env.example .env
# Edit .env and paste your credentials
```

## Running the Bot

### Place a MARKET order
```bash
python cli.py place-order --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001
```

### Place a LIMIT order
```bash
python cli.py place-order --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.001 --price 65000.00
```

### Place a STOP_MARKET order (Bonus)
```bash
python cli.py place-order --symbol BTCUSDT --side SELL --order-type STOP_MARKET --quantity 0.001 --stop-price 62000.00
```

## CLI Reference

| Arg           | Flag            | Type   | Required | Notes                                  |
|---------------|-----------------|--------|----------|----------------------------------------|
| Symbol        | `--symbol`      | str    | Yes      | e.g. BTCUSDT                           |
| Side          | `--side`        | str    | Yes      | BUY or SELL                            |
| Order type    | `--order-type`  | str    | Yes      | MARKET, LIMIT, or STOP_MARKET          |
| Quantity      | `--quantity`    | str    | Yes      | e.g. 0.001                             |
| Price         | `--price`       | str    | No       | Required if order-type is LIMIT        |
| Stop price    | `--stop-price`  | str    | No       | Required if order-type is STOP_MARKET  |

## Example Output
```text
===========================
    ORDER REQUEST SUMMARY
===========================
  Symbol    : BTCUSDT
  Side      : BUY
  Type      : LIMIT
  Quantity  : 0.001
  Price     : 65000.00
===========================

Order placed successfully!

Order ID      4611685018427387903
Status        NEW
Symbol        BTCUSDT
Side          BUY
Type          LIMIT
Orig Qty      0.001
Executed Qty  0.000
Avg Price     0.00
Price         65000.00
```

## Log File
The bot maintains a detailed log at `logs/trading_bot.log`.
- **DEBUG** level: Raw API requests and responses (masked secrets).
- **INFO** level: Order status and CLI operations.
- **ERROR** level: API rejections, network failures, and unexpected errors.

## Assumptions
1. **Testnet only**: The bot is hardcoded to `https://testnet.binancefuture.com`.
2. **USDT-M**: Only supports USDT-margined futures.
3. **No local limit checks**: Order size and notional limits are validated by Binance server-side.
4. **Time in Force**: LIMIT orders default to `GTC` (Good 'Til Canceled).

## Error Handling
- **Validation errors**: Caught before the API call; prints to stderr and exits.
- **Binance API errors**: Parsed from response bodies; displays Binance error codes (e.g., -1121).
- **Network errors**: Handles timeouts and connection issues with friendly messages.
