"""
client.py
Low-level Binance Futures Testnet client.
Handles HMAC signing, HTTP requests, and raw error surfacing.
All network / API concerns live here — nothing above this layer
should know about HTTP headers or HMAC.
"""

import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from bot.logging_config import setup_logger

BASE_URL = "https://testnet.binancefuture.com"
logger = setup_logger("trading_bot.client")


class BinanceAPIError(Exception):
    """Raised when the Binance API returns a non-2xx response or an error payload."""

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API error {code}: {message}")


class BinanceClient:
    def __init__(self, api_key: str, api_secret: str, timeout: int = 10):
        self.api_key = api_key
        self.api_secret = api_secret
        self.timeout = timeout
        self._session = requests.Session()
        self._session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _sign(self, params: Dict[str, Any]) -> str:
        query = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _get_timestamp(self) -> int:
        return int(time.time() * 1000)

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = True,
    ) -> Dict[str, Any]:
        url = BASE_URL + endpoint
        params = params or {}

        if signed:
            params["timestamp"] = self._get_timestamp()
            params["signature"] = self._sign(params)

        logger.debug("→ %s %s  params=%s", method.upper(), endpoint, params)

        try:
            resp = self._session.request(
                method,
                url,
                params=params if method.upper() == "GET" else None,
                data=params if method.upper() == "POST" else None,
                timeout=self.timeout,
            )
        except requests.exceptions.ConnectionError as exc:
            logger.error("Network error while calling %s: %s", endpoint, exc)
            raise ConnectionError(
                f"Could not reach Binance testnet. Check your internet connection.\nDetails: {exc}"
            ) from exc
        except requests.exceptions.Timeout as exc:
            logger.error("Request timed out for %s", endpoint)
            raise TimeoutError(
                f"Request to {endpoint} timed out after {self.timeout}s."
            ) from exc

        logger.debug("← HTTP %s  body=%s", resp.status_code, resp.text[:500])

        try:
            data = resp.json()
        except ValueError:
            logger.error("Non-JSON response from %s: %s", endpoint, resp.text[:200])
            raise BinanceAPIError(-1, f"Unexpected non-JSON response: {resp.text[:200]}")

        if not resp.ok or (isinstance(data, dict) and "code" in data and data["code"] < 0):
            code = data.get("code", resp.status_code)
            msg = data.get("msg", resp.reason)
            logger.error("API error %s from %s: %s", code, endpoint, msg)
            raise BinanceAPIError(code, msg)

        return data

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------

    def get_exchange_info(self) -> Dict[str, Any]:
        """Fetch exchange info (useful for symbol precision checks)."""
        return self._request("GET", "/fapi/v1/exchangeInfo", signed=False)

    def get_account_info(self) -> Dict[str, Any]:
        """Fetch account balances and positions."""
        return self._request("GET", "/fapi/v2/account")

    def place_order(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Submit a new order.  `params` should already be validated by orders.py.
        Returns the raw Binance order response dict.
        """
        return self._request("POST", "/fapi/v1/order", params=params)

    def get_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Fetch details of a specific order."""
        return self._request(
            "GET",
            "/fapi/v1/order",
            params={"symbol": symbol, "orderId": order_id},
        )
