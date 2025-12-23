from __future__ import annotations

import base64
import json
import os
import time
from dataclasses import dataclass
from typing import Any
from urllib.parse import urljoin

import requests
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa


class KalshiAuthError(RuntimeError):
    pass


@dataclass(frozen=True)
class KalshiConfig:
    base_url: str
    access_key_id: str | None = None
    private_key_path: str | None = None
    timeout_s: float = 10.0


def _load_private_key(path: str) -> rsa.RSAPrivateKey:
    with open(path, "rb") as f:
        data = f.read()
    try:
        key = serialization.load_pem_private_key(data, password=None)
    except Exception as e:  # noqa: BLE001
        raise KalshiAuthError(f"Failed to load private key at {path}: {e}") from e
    if not isinstance(key, rsa.RSAPrivateKey):
        raise KalshiAuthError("Private key is not RSA.")
    return key


class KalshiClient:
    """
    Thin REST client for Kalshi-like APIs.

    NOTE: Header names/signature scheme may differ by API version. The signing
    implementation here follows the common pattern:
      signature = RSA-SHA256( timestamp + method + path + body )
    and sends headers:
      KALSHI-ACCESS-KEY, KALSHI-ACCESS-TIMESTAMP, KALSHI-ACCESS-SIGNATURE

    If your docs specify different headers/canonical string, adjust `_auth_headers`.
    """

    def __init__(self, cfg: KalshiConfig):
        self.cfg = cfg
        self._session = requests.Session()
        self._private_key: rsa.RSAPrivateKey | None = None
        if cfg.private_key_path:
            self._private_key = _load_private_key(cfg.private_key_path)

    @staticmethod
    def from_env() -> "KalshiClient":
        base_url = os.getenv("KALSHI_API_BASE_URL", "https://trading-api.kalshi.com/trade-api/v2").rstrip("/")
        access_key_id = os.getenv("KALSHI_ACCESS_KEY_ID") or None
        private_key_path = os.getenv("KALSHI_PRIVATE_KEY_PATH") or None
        return KalshiClient(
            KalshiConfig(
                base_url=base_url,
                access_key_id=access_key_id,
                private_key_path=private_key_path,
            )
        )

    def _auth_headers(self, method: str, path: str, body: str) -> dict[str, str]:
        if not (self.cfg.access_key_id and self._private_key):
            return {}
        ts = str(int(time.time() * 1000))
        canonical = f"{ts}{method.upper()}{path}{body}".encode("utf-8")
        sig = self._private_key.sign(
            canonical,
            padding.PKCS1v15(),
            hashes.SHA256(),
        )
        sig_b64 = base64.b64encode(sig).decode("ascii")
        return {
            "KALSHI-ACCESS-KEY": self.cfg.access_key_id,
            "KALSHI-ACCESS-TIMESTAMP": ts,
            "KALSHI-ACCESS-SIGNATURE": sig_b64,
        }

    def _request(self, method: str, path: str, params: dict[str, Any] | None = None, json_body: Any | None = None) -> Any:
        url = urljoin(self.cfg.base_url + "/", path.lstrip("/"))
        body_str = ""
        headers: dict[str, str] = {"Accept": "application/json"}
        if json_body is not None:
            body_str = json.dumps(json_body, separators=(",", ":"), sort_keys=True)
            headers["Content-Type"] = "application/json"
        headers.update(self._auth_headers(method, "/" + path.lstrip("/"), body_str))
        resp = self._session.request(
            method=method.upper(),
            url=url,
            params=params,
            data=body_str if json_body is not None else None,
            headers=headers,
            timeout=self.cfg.timeout_s,
        )
        if resp.status_code >= 400:
            raise RuntimeError(f"Kalshi API error {resp.status_code}: {resp.text}")
        if not resp.text:
            return None
        return resp.json()

    # ---- Public-ish endpoints (adjust paths per docs) ----
    def list_markets(self, status: str = "open", limit: int = 200) -> list[dict[str, Any]]:
        data = self._request("GET", "/markets", params={"status": status, "limit": limit})
        # Common shapes: {"markets":[...]} or {"data":[...]} or list
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            for k in ("markets", "data", "items"):
                if isinstance(data.get(k), list):
                    return data[k]
        raise RuntimeError(f"Unexpected markets payload: {type(data)}")

    def get_orderbook(self, ticker: str) -> dict[str, Any]:
        # Common path variants: /markets/{ticker}/orderbook or /markets/orderbook?ticker=...
        try:
            return self._request("GET", f"/markets/{ticker}/orderbook")
        except RuntimeError:
            return self._request("GET", "/markets/orderbook", params={"ticker": ticker})

    # ---- Trading endpoints (very API-specific; keep minimal) ----
    def create_order(self, *, ticker: str, side: str, action: str, price: float, quantity: int, order_type: str = "limit") -> Any:
        """
        Create an order.
        side: "yes" | "no"
        action: "buy" | "sell"
        price: dollars [0,1] (converted to cents if API expects cents - adjust if needed)
        """
        payload = {
            "ticker": ticker,
            "side": side,
            "action": action,
            "type": order_type,
            "price": price,
            "quantity": quantity,
        }
        return self._request("POST", "/orders", json_body=payload)

