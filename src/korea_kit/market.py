"""Korea Exchange (KRX) market rules: price steps, daily price limits, sessions, settlement.

Every rule here has an entry in docs/RULES.md with its public source.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from enum import Enum

KST = timezone(timedelta(hours=9), "KST")  # Korea does not use daylight saving time

# (price is below, tick size) in KRW. In force since 2023-01-25. Stocks only: ETFs differ.
TICK_BANDS: tuple[tuple[int | None, int], ...] = (
    (2_000, 1),
    (5_000, 5),
    (20_000, 10),
    (50_000, 50),
    (200_000, 100),
    (500_000, 500),
    (None, 1_000),
)

DAILY_LIMIT_PERCENT = 30
FIRST_DAY_LOW_PERCENT, FIRST_DAY_HIGH_PERCENT = 60, 400


def tick_size(price: Decimal | int) -> int:
    """Minimum price step at a price level."""
    if price <= 0:
        raise ValueError("price must be positive")
    for below, tick in TICK_BANDS:
        if below is None or price < below:
            return tick
    raise AssertionError("unreachable")


def round_to_tick(price: Decimal | int, *, up: bool) -> int:
    """Nearest valid price at or above (up=True) or at or below (up=False) `price`.

    Rounding down can give 0 for a price under 1 won, which callers must treat as no valid price.
    """
    tick = tick_size(price)
    steps, remainder = divmod(Decimal(price), tick)
    return int(steps) * tick + (tick if up and remainder else 0)


def price_limits(base_price: int) -> tuple[int, int]:
    """(lowest, highest) price allowed today, using KRX's three-step calculation.

    1. Take 30% of the base price.
    2. Cut it down to the tick size at the base price.
    3. Subtract it from and add it to the base price, then fit each result to the tick size
       at its own level. The top is cut down and the bottom is raised, so neither passes 30%.
    """
    base_tick = tick_size(base_price)
    width = base_price * DAILY_LIMIT_PERCENT // 100 // base_tick * base_tick
    return round_to_tick(base_price - width, up=True), round_to_tick(base_price + width, up=False)


def first_day_limits(offer_price: int) -> tuple[int, int]:
    """(lowest, highest) price on the first trading day after an IPO: 60% to 400% of the offer."""
    low = Decimal(offer_price * FIRST_DAY_LOW_PERCENT) / 100
    high = Decimal(offer_price * FIRST_DAY_HIGH_PERCENT) / 100
    return round_to_tick(low, up=True), round_to_tick(high, up=False)


def max_order_qty(base_price: int, listed_shares: int) -> int:
    """Most shares KRX takes in one order. It depends on the company's size that day."""
    market_cap = base_price * listed_shares
    if market_cap >= 10_000_000_000_000:
        top, bottom = 100_000_000_000, base_price  # 100 billion KRW worth
    elif market_cap >= 100_000_000_000:
        top, bottom = listed_shares, 100  # 1% of the company
    elif market_cap >= 20_000_000_000:
        top, bottom = 1_000_000_000, base_price  # 1 billion KRW worth
    else:
        top, bottom = listed_shares * 5, 100  # 5% of the company
    return -(-top // bottom)  # rounded up to a whole share


# --- Calendar -------------------------------------------------------------------------------

# Weekday closures. Outside the loaded range we refuse to guess.
CALENDAR_FROM = date(2026, 1, 1)
CALENDAR_THROUGH = date(2027, 1, 29)
HOLIDAYS = frozenset(
    date.fromisoformat(d)
    for d in (
        "2026-01-01",
        "2026-02-16",
        "2026-02-17",
        "2026-02-18",
        "2026-03-02",
        "2026-05-01",
        "2026-05-05",
        "2026-05-25",
        "2026-06-03",
        "2026-07-17",
        "2026-08-17",
        "2026-09-24",
        "2026-09-25",
        "2026-10-05",
        "2026-10-09",
        "2026-12-25",
        "2026-12-31",
        "2027-01-01",
    )
)

AFTER_MARKET_FROM = date(2026, 9, 14)


class CalendarError(ValueError):
    """The date is outside the loaded trading calendar."""


def is_trading_day(day: date) -> bool:
    if not CALENDAR_FROM <= day <= CALENDAR_THROUGH:
        raise CalendarError(
            f"trading calendar covers {CALENDAR_FROM} to {CALENDAR_THROUGH}, not {day}"
        )
    return day.weekday() < 5 and day not in HOLIDAYS


def settlement_date(trade_date: date) -> date:
    """T+2, counted in Korean trading days."""
    if not is_trading_day(trade_date):
        raise ValueError(f"{trade_date} is not a trading day")
    day, left = trade_date, 2
    while left:
        day += timedelta(days=1)
        left -= is_trading_day(day)
    return day


# --- Sessions -------------------------------------------------------------------------------


class Session(str, Enum):
    CLOSED = "closed"
    OPENING_AUCTION = "opening_auction"
    REGULAR = "regular"
    CLOSING_AUCTION = "closing_auction"
    BREAK = "break"  # fixed-price trading at the close; this tool does not support it
    AFTER_MARKET = "after_market"


@dataclass(frozen=True)
class Window:
    session: Session
    start: time
    end: time  # exclusive


def _windows(opens: str, closes: str, after: tuple[str, str] | None) -> tuple[Window, ...]:
    open_, close = time.fromisoformat(opens), time.fromisoformat(closes)

    def shift(t: time, minutes: int) -> time:
        return (datetime.combine(date.min, t) + timedelta(minutes=minutes)).time()

    windows = [
        Window(Session.OPENING_AUCTION, shift(open_, -30), open_),
        Window(Session.REGULAR, open_, shift(close, -10)),
        Window(Session.CLOSING_AUCTION, shift(close, -10), close),
    ]
    if after:
        start, end = map(time.fromisoformat, after)
        windows += [Window(Session.BREAK, close, start), Window(Session.AFTER_MARKET, start, end)]
    return tuple(windows)


_NORMAL = ("09:00", "15:30")
_SPECIAL_DAYS = {
    # College entrance exam day: everything moves back an hour, after-market ends as usual.
    date(2026, 11, 19): _windows("10:00", "16:30", ("17:00", "20:00")),
    # First trading day of 2027: late open, normal close.
    date(2027, 1, 4): _windows("10:00", "15:30", ("16:00", "20:00")),
}


def windows_on(day: date) -> tuple[Window, ...]:
    if not is_trading_day(day):
        return ()
    if day in _SPECIAL_DAYS:
        return _SPECIAL_DAYS[day]
    return _windows(*_NORMAL, ("16:00", "20:00") if day >= AFTER_MARKET_FROM else None)


def session_at(when: datetime) -> Session:
    if when.tzinfo is None:
        raise ValueError("time needs a time zone, for example 2026-12-28T10:00+09:00")
    local = when.astimezone(KST)
    for window in windows_on(local.date()):
        if window.start <= local.time() < window.end:
            return window.session
    return Session.CLOSED


def next_order_window(when: datetime, after_market: bool = False) -> tuple[Session, datetime]:
    """The next session that takes orders, and when it starts."""
    skipped = {Session.BREAK} if after_market else {Session.BREAK, Session.AFTER_MARKET}
    local = when.astimezone(KST)
    day = local.date()
    while True:
        for window in windows_on(day):
            start = datetime.combine(day, window.start, KST)
            if start > local and window.session not in skipped:
                return window.session, start
        day += timedelta(days=1)
