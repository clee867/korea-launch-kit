"""Send US orders to Alpaca's free paper-trading account.

The paper address is fixed on purpose: this project cannot place a live order.
Create free paper keys at https://app.alpaca.markets and set APCA_API_KEY_ID and
APCA_API_SECRET_KEY before use.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

PAPER_ORDERS_URL = "https://paper-api.alpaca.markets/v2/orders"


class AlpacaError(RuntimeError):
    """Alpaca refused the order, or it could not be reached."""


def submit_paper_order(order: dict[str, Any], url: str = PAPER_ORDERS_URL) -> dict[str, Any]:
    key, secret = os.environ.get("APCA_API_KEY_ID"), os.environ.get("APCA_API_SECRET_KEY")
    if not key or not secret:
        raise AlpacaError("Set APCA_API_KEY_ID and APCA_API_SECRET_KEY to your paper keys first.")
    request = urllib.request.Request(
        url,
        data=json.dumps(order).encode(),
        headers={
            "APCA-API-KEY-ID": key,
            "APCA-API-SECRET-KEY": secret,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            answer: dict[str, Any] = json.load(response)
            return answer
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")
        raise AlpacaError(f"Alpaca answered {e.code}: {detail}") from e
    except urllib.error.URLError as e:
        raise AlpacaError(f"Could not reach Alpaca: {e.reason}") from e
