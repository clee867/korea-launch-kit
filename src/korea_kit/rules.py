"""What an order screen needs to know about a Korean stock before the client types anything.

A partner's app reads this once when the client opens the order screen, and offers only prices,
sizes and order types that work. `check_order` stays behind it for whatever changes afterwards, and
for orders that never pass through a screen.

Alpaca's stock data already has `lot_size` and `fractionable`, and its crypto data has
`price_increment`. The price range, the price steps and the buy and sell limits are a proposal.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any

from .market import KST, TICK_BANDS, max_order_qty, round_to_tick, session_at
from .orders import (
    NEEDS_CONFIRMATION,
    Decision,
    MarketData,
    RiskWarning,
    evaluate,
    price_range,
    release_time,
)


@dataclass(frozen=True)
class PriceStep:
    from_price: int  # this step applies from here up to the next entry
    step: int


@dataclass(frozen=True)
class Side:
    allowed: bool
    blocked_by: list[dict[str, Any]]  # code, message and details, as in an order response
    max_qty: int | None = None  # shares foreigners may still buy; None when there is no cap
    needs_confirmation: bool = False


@dataclass(frozen=True)
class OrderRules:
    symbol: str
    name: str
    currency: str
    session: str  # the KRX session right now
    release_at: str | None  # when an order sent now would go to KRX; None means at once
    lot_size: int
    max_order_qty: int | None  # the Korean broker splits a larger order; None if not known yet
    fractionable: bool
    order_types: list[str]
    time_in_force: list[str]
    price_low: int | None  # None when there is no limit, or when tomorrow's is not known yet
    price_high: int | None
    price_steps: list[PriceStep]
    buy: Side
    sell: Side
    notes: list[str]  # why an order may wait
    warnings: list[RiskWarning]  # to show the client

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def order_rules(symbol: str, market: MarketData, at: datetime) -> OrderRules:
    """The rules for an order in the regular session, sent at this moment."""
    security = market.securities.get(symbol)
    if security is None:
        raise ValueError(f"{symbol} is not in the security list")

    # The plainest order there is. Whatever still stops it is a fact about the stock or the market,
    # not a mistake in the order. Asking the checker keeps the two answers from drifting apart.
    order: dict[str, Any] = {
        "symbol": symbol,
        "qty": "1",
        "type": "limit",
        "limit_price": str(round_to_tick(security.base_price, up=True)),
        "time_in_force": "day",
    }
    buy = evaluate(order | {"side": "buy", "risk_confirmed": True}, market, at)
    sell = evaluate(order | {"side": "sell"}, market, at)

    def works(**changes: Any) -> bool:
        """Whether a variant of that order meets no problem the plain one does not have."""
        return len(evaluate(order | {"side": "sell"} | changes, market, at).issues) == len(
            sell.issues
        )

    _, release = release_time(order, session_at(at), at)
    same_day = release.astimezone(KST).date() == at.astimezone(KST).date()
    is_etf = security.kind == "ETF"  # ETFs have their own price steps, not covered here
    allowed = price_range(security) if same_day and not is_etf else None
    low, high = (allowed[0], allowed[1]) if allowed else (None, None)
    shares = security.listed_shares if same_day else None

    def side(decision: Decision, **extra: Any) -> Side:
        blocks = [
            {"code": i.code, "message": i.message, "details": i.details} for i in decision.issues
        ]
        return Side(allowed=not blocks, blocked_by=blocks, **extra)

    return OrderRules(
        symbol=symbol,
        name=security.name,
        currency="KRW",
        session=session_at(at).value,
        release_at=None if release <= at else release.isoformat(),
        lot_size=1,
        max_order_qty=max_order_qty(security.base_price, shares) if shares else None,
        fractionable=False,
        order_types=["limit", *(["market"] if works(type="market", limit_price=None) else [])],
        time_in_force=["day", *(t for t in ("ioc", "fok") if works(time_in_force=t))],
        price_low=low,
        price_high=high,
        price_steps=[] if is_etf else _steps(low, high),
        buy=side(
            buy,
            max_qty=None if buy.issues else security.foreign_room,
            needs_confirmation=any(w.code in NEEDS_CONFIRMATION for w in buy.warnings),
        ),
        sell=side(sell),
        notes=buy.notes or sell.notes,
        warnings=buy.warnings,
    )


def _steps(low: int | None, high: int | None) -> list[PriceStep]:
    """The price steps a client can meet inside the range, or all of them when it is open."""
    steps = []
    start = 1
    for below, step in TICK_BANDS:
        if (below is None or low is None or below > low) and (high is None or start <= high):
            steps.append(PriceStep(max(start, low or start), step))
        start = below or start
    return steps
