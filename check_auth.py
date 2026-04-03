import os
from bot.client import BinanceFuturesClient, BinanceAPIError
from dotenv import load_dotenv

def check_auth():
    load_dotenv()
    try:
        client = BinanceFuturesClient()
        print("Attempting to fetch account info to verify API keys...")
        account_info = client.get_account_info()
        print("SUCCESS! Account info retrieved.")
        print(f"Can Trade: {account_info.get('canTrade')}")
        print(f"Total Walnut Balance: {account_info.get('totalWalletBalance')}")
    except BinanceAPIError as e:
        print(f"FAILED! Binance API Error [{e.code}]: {e.message}")
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {str(e)}")

if __name__ == "__main__":
    check_auth()
