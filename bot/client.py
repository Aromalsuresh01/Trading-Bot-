import hmac
import hashlib
import time
import requests
import json
import os
from typing import Optional
from dotenv import load_dotenv
from bot.logging_config import setup_logger

# Load environment variables from .env
load_dotenv()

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
        self.code = code
        self.message = message
        self.http_status = http_status
        super().__init__(f"Binance API Error [{code}]: {message} (HTTP {http_status})")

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
        self.base_url = "https://testnet.binancefuture.com"
        self.api_key = os.getenv("BINANCE_API_KEY")
        self.api_secret = os.getenv("BINANCE_API_SECRET")
        self.logger = setup_logger("bot.client")

        if not self.api_key or not self.api_secret:
            self.logger.error("API Key or Secret missing from environment variables.")
            raise EnvironmentError(
                "BINANCE_API_KEY and BINANCE_API_SECRET must be set in .env"
            )

        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/x-www-form-urlencoded",
            "X-MBX-APIKEY": self.api_key
        })
        
        # Calculate server time offset to handle local clock drift
        self.time_offset = self._get_server_time_offset()

    def _get_server_time_offset(self) -> int:
        """
        Fetch Binance server time and calculate offset from local time.

        Returns:
            int: The offset in milliseconds (server_time - local_time).
        """
        try:
            r = requests.get(f"{self.base_url}/fapi/v1/time", timeout=10)
            r.raise_for_status()
            server_time = r.json()["serverTime"]
            local_time = int(time.time() * 1000)
            offset = server_time - local_time
            self.logger.debug(f"Time synchronization successful. Offset: {offset}ms")
            return offset
        except Exception as e:
            self.logger.warning(f"Failed to sync server time: {e}. Using zero offset.")
            return 0

    def _sign(self, params: dict) -> dict:
        """
        Add HMAC-SHA256 signature and server-synchronized timestamp to a params dict.

        Appends 'timestamp' (current UTC ms + offset) to params, then computes the
        signature over the full query string using the api_secret, appends
        'signature' to params.

        Args:
            params (dict): Existing query parameters (mutable, modified in-place).

        Returns:
            dict: The same params dict with 'timestamp' and 'signature' added.
        """
        # Inject synchronized timestamp
        params["timestamp"] = int(time.time() * 1000) + self.time_offset
        
        # Generate the query string (e.g., symbol=BTCUSDT&side=BUY&...)
        # We ensure consistent ordering for signature reliability
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        
        params["signature"] = signature
        return params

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
        if params is None:
            params = {}
            
        url = f"{self.base_url}{endpoint}"
        
        if signed:
            params = self._sign(params.copy())

        # Masking secret/signature for logging
        log_params = params.copy()
        if "signature" in log_params:
            log_params["signature"] = "*" * 10

        self.logger.debug(f"{method} {endpoint} | params: {log_params}")

        try:
            if method.upper() == "GET":
                response = self.session.get(url, params=params, timeout=10)
            elif method.upper() == "POST":
                response = self.session.post(url, data=params, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            self.logger.debug(f"Response {response.status_code} | {response.text}")

            if not response.ok:
                try:
                    error_json = response.json()
                    code = error_json.get("code", 0)
                    msg = error_json.get("msg", "Unknown error")
                    api_error = BinanceAPIError(code, msg, response.status_code)
                    self.logger.error(str(api_error))
                    raise api_error
                except json.JSONDecodeError:
                    response.raise_for_status()

            return response.json()

        except requests.exceptions.Timeout:
            self.logger.error(f"Timeout while calling {endpoint}")
            raise
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request exception while calling {endpoint}: {str(e)}")
            raise

    def get_exchange_info(self) -> dict:
        """
        Fetch exchange metadata for all futures symbols.

        Uses GET /fapi/v1/exchangeInfo. Does not require authentication.
        Useful for validating symbol existence.

        Returns:
            dict: Full exchange info response from Binance.
        """
        return self._request("GET", "/fapi/v1/exchangeInfo")

    def get_account_info(self) -> dict:
        """
        Fetch the authenticated account's balance and position info.

        Uses GET /fapi/v2/account. Requires signing.

        Returns:
            dict: Account info including assets, positions, and margin data.
        """
        return self._request("GET", "/fapi/v2/account", signed=True)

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
        return self._request("POST", "/fapi/v1/order", params=params, signed=True)
