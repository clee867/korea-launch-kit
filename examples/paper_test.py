"""Ask Alpaca how it answers wrong US orders today. The PRD on order rules quotes the result.

It needs free paper keys and uses no real money. Every order that Alpaca accepts is cancelled.

    export PYTHONPATH=src APCA_API_KEY_ID=... APCA_API_SECRET_KEY=...
    python3 examples/paper_test.py
"""

from __future__ import annotations

import os
import urllib.request

from korea_kit.alpaca import PAPER_ORDERS_URL, AlpacaError, submit_paper_order

GOOD = {
    "symbol": "AAPL",
    "side": "buy",
    "qty": "1",
    "type": "limit",
    "limit_price": "150.00",
    "time_in_force": "day",
}
TESTS: list[tuple[str, dict[str, str]]] = [
    ("A valid order", {}),
    ("A price far from the market", {"limit_price": "1.00"}),
    ("A price below one cent", {"limit_price": "150.001"}),
    ("A fraction of a share, gtc", {"qty": "1.5", "time_in_force": "gtc"}),
    ("Both mistakes", {"qty": "1.5", "time_in_force": "gtc", "limit_price": "150.001"}),
    ("Both mistakes, price fixed", {"qty": "1.5", "time_in_force": "gtc"}),
    ("Both mistakes, all fixed", {"qty": "1.5"}),
]


def cancel(order_id: str) -> None:
    request = urllib.request.Request(
        f"{PAPER_ORDERS_URL}/{order_id}",
        headers={
            "APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"],
            "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"],
        },
        method="DELETE",
    )
    urllib.request.urlopen(request, timeout=15).close()


def main() -> None:
    for name, change in TESTS:
        order = GOOD | change
        print(f"{name}: buy {order['qty']} @ {order['limit_price']} {order['time_in_force']}")
        try:
            answer = submit_paper_order(order)
        except AlpacaError as e:
            print(f"  {e}")
        else:
            cancel(answer["id"])
            print(f"  {answer['status']}, then cancelled")


if __name__ == "__main__":
    main()
