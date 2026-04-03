import os
import requests
import time
import hmac
import hashlib
from dotenv import load_dotenv

def test_testnet_connectivity():
    load_dotenv()
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        print("ERROR: Missing API Key or Secret in .env")
        return

    # 1. Test Futures Connectivity (Public)
    try:
        r = requests.get("https://testnet.binancefuture.com/fapi/v1/time")
        print(f"Futures Public Connectivity: {'OK' if r.ok else 'FAIL'}")
    except:
        print("Futures Public Connectivity: FAIL (Network)")

    # 2. Test Spot Connectivity (Public)
    try:
        r = requests.get("https://testnet.binance.vision/api/v3/time")
        print(f"Spot Public Connectivity: {'OK' if r.ok else 'FAIL'}")
    except:
        print("Spot Public Connectivity: FAIL (Network)")

    def sign_request(params, secret):
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        return hmac.new(secret.encode("utf-8"), query_string.encode("utf-8"), hashlib.sha256).hexdigest()

    # 3. Test Futures Auth (Account)
    ts = int(time.time() * 1000)
    # Applying the 15-day drift correction we found earlier (approx 1345197076890 ms)
    # Wait, instead of hardcoding, let's fetch it dynamically here for the test
    try:
        server_time = requests.get("https://testnet.binancefuture.com/fapi/v1/time").json()['serverTime']
        ts = server_time
    except:
        pass

    params = {"timestamp": ts}
    params["signature"] = sign_request(params, api_secret)
    headers = {"X-MBX-APIKEY": api_key}
    
    try:
        r = requests.get("https://testnet.binancefuture.com/fapi/v2/account", params=params, headers=headers)
        print(f"Futures Auth Result: {r.status_code} | {r.text[:50]}...")
    except Exception as e:
        print(f"Futures Auth Error: {e}")

    # 4. Test Spot Auth (Account)
    try:
        server_time_spot = requests.get("https://testnet.binance.vision/api/v3/time").json()['serverTime']
        ts_spot = server_time_spot
    except:
        ts_spot = int(time.time() * 1000)

    params_spot = {"timestamp": ts_spot}
    params_spot["signature"] = sign_request(params_spot, api_secret)
    
    try:
        # Note: Spot Testnet Key often works on Spot Testnet endpoints
        r = requests.get("https://testnet.binance.vision/api/v3/account", params=params_spot, headers=headers)
        print(f"Spot Auth (testnet.binance.vision) Result: {r.status_code} | {r.text[:50]}...")
    except Exception as e:
        print(f"Spot Auth Error: {e}")

if __name__ == "__main__":
    test_testnet_connectivity()
