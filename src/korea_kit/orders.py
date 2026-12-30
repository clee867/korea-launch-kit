"""Check an Alpaca-style order against Korean market rules before it leaves the building.

`check_order` reports every problem at once, so a person or an AI agent can fix the order in one
pass. Where a safe fix exists it also returns the corrected order. A fix never gives the client a
worse price or a bigger order than they asked for; when only a worse one would work, the tool
explains the valid range and leaves the choice to the client.

An order sent while the market is closed is queued, as on Alpaca's other non-US markets. Some rules
can only be settled when the order is released, so the decision lists what to check again.

A risky stock stays open for trading, as it does at Korean brokers. The decision carries a warning,
and for the riskiest stocks a buy needs `risk_confirmed: true`. The tool never sets that itself.
"""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass, field, replace
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from .market import (
    KST,
    CalendarError,
    Session,
    first_day_limits,
    max_order_qty,
    next_order_window,
    price_limits,
    round_to_tick,
    session_at,
    tick_size,
)

KOREAN_MICS = {"XKRX": "KOSPI", "XKOS": "KOSDAQ"}
ETF_ALLOWED_FROM = date(2027, 1, 1)

AUCTIONS = (Session.OPENING_AUCTION, Session.CLOSING_AUCTION)
DAY_SESSIONS = (*AUCTIONS, Session.REGULAR)

RISK_FLAGS = {
    "FIRST_DAY": "First day of trading. Today's price can move between 60% and 400% of the offer "
    "price.",
    "LIQUIDATION": "Last days of trading before delisting. There is no daily price limit, and the "
    "stock cannot be sold on the exchange afterwards.",
    "ADMINISTRATIVE_ISSUE": "On the KRX watchlist. The stock may be delisted.",
    "ATTENTION_ISSUE": "On KOSDAQ's list of companies with weak finances or controls.",
    "INVESTMENT_CAUTION": "KRX market alert, level 1 of 3: caution.",
    "INVESTMENT_WARNING": "KRX market alert, level 2 of 3: warning. A buy must be paid for in "
    "full, in cash, before the order. A further sharp rise can halt trading for a day.",
    "INVESTMENT_RISK": "KRX market alert, level 3 of 3: risk. A buy must be paid for in full, in "
    "cash, before the order. A further sharp rise can halt trading for a day.",
}
NEEDS_CONFIRMATION = ("FIRST_DAY", "LIQUIDATION")

HALT_REASONS = {
    "DELISTING_REVIEW": "Under delisting review",
    "DISCLOSURE": "Company disclosure",
    "SHARE_CHANGE": "Change in the number of shares",
    "PRICE_SURGE": "Sharp price rise",
    "MARKET_WIDE": "Market-wide circuit breaker",
    "OTHER": "Other reason",
}


@dataclass(frozen=True)
class Security:
    symbol: str
    name: str
    kind: str  # STOCK or ETF
    base_price: int  # on the first trading day after an IPO, the offer price
    listed_shares: int | None  # sets the largest single order; None when not loaded, as for ETFs
    foreign_room: int | None  # shares foreigners may still buy; None when there is no cap
    per_investor_cap: bool  # the law also limits each single foreign investor
    after_market: bool
    risk_flags: tuple[str, ...] = ()  # keys of RISK_FLAGS, valid for the same day as base_price


@dataclass(frozen=True)
class TradingStatus:
    """A period in which a stock, or a whole market, does not trade as usual."""

    target: str  # a symbol, or a market code such as XKRX for a market-wide circuit breaker
    kind: str  # HALT: no new orders. CALL_AUCTION: orders wait and fill together at one price
    start: datetime
    end: datetime | None  # None while no end time has been announced
    reason: str  # the exchange's own words
    reason_code: str = ""  # a key of HALT_REASONS. Empty for a call auction

    def covers(self, symbol: str, when: datetime) -> bool:
        return (
            self.target in (symbol, symbol.partition(":")[2])
            and self.start <= when
            and (self.end is None or when < self.end)
        )

    @property
    def until(self) -> str:
        if self.end is None:
            return "No end time yet."
        return f"Expected end: {self.end.astimezone(KST):%Y-%m-%d %H:%M} KST."


@dataclass(frozen=True)
class MarketData:
    securities: dict[str, Security]
    statuses: tuple[TradingStatus, ...] = ()

    @classmethod
    def load(cls, folder: Path) -> MarketData:
        with open(folder / "securities.csv", newline="", encoding="utf-8") as f:
            securities = {
                r["symbol"]: Security(
                    symbol=r["symbol"],
                    name=r["name"],
                    kind=r["kind"],
                    base_price=int(r["base_price"]),
                    listed_shares=int(r["listed_shares"]) if r["listed_shares"] else None,
                    foreign_room=int(r["foreign_room"]) if r["foreign_room"] else None,
                    per_investor_cap=r["per_investor_cap"] == "Y",
                    after_market=r["after_market"] == "Y",
                    risk_flags=tuple(r["risk_flags"].split()),
                )
                for r in csv.DictReader(f)
            }
        with open(folder / "trading_status.csv", newline="", encoding="utf-8") as f:
            statuses = tuple(
                TradingStatus(
                    target=r["target"],
                    kind=r["kind"],
                    start=datetime.fromisoformat(r["start"]),
                    end=datetime.fromisoformat(r["end"]) if r["end"] else None,
                    reason=r["reason"],
                    reason_code=r["reason_code"] or ("OTHER" if r["kind"] == "HALT" else ""),
                )
                for r in csv.DictReader(f)
            )
        if unknown := {s.kind for s in statuses} - {"HALT", "CALL_AUCTION"}:
            raise ValueError(f"unknown trading status: {sorted(unknown)}")
        if unknown := {s.reason_code for s in statuses} - {"", *HALT_REASONS}:
            raise ValueError(f"unknown halt reason: {sorted(unknown)}")
        if unknown := {flag for s in securities.values() for flag in s.risk_flags} - {*RISK_FLAGS}:
            raise ValueError(f"unknown risk flag: {sorted(unknown)}")
        return cls(securities, statuses)


@dataclass(frozen=True)
class Issue:
    code: str
    field: str
    message: str
    rule: str  # section id in docs/RULES.md
    fix: dict[str, Any] | None = None  # order fields to change, when a safe change exists
    details: dict[str, Any] | None = None  # for a halt: reason code and announced end


@dataclass(frozen=True)
class RiskWarning:
    code: str  # a key of RISK_FLAGS
    message: str


@dataclass(frozen=True)
class Decision:
    status: str  # accepted, queued or rejected
    symbol: str
    session: str  # the KRX session right now
    issues: list[Issue] = field(default_factory=list)
    suggested_order: dict[str, Any] | None = None
    release_at: str | None = None  # when a queued order goes to KRX
    recheck: list[str] = field(default_factory=list)  # rule ids to check again at release
    notes: list[str] = field(default_factory=list)  # why an order may wait, or be split
    warnings: list[RiskWarning] = field(default_factory=list)  # to show the client

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def is_korean(symbol: Any) -> bool:
    return isinstance(symbol, str) and symbol.rpartition(":")[2] in KOREAN_MICS


def check_order(order: dict[str, Any], market: MarketData, at: datetime) -> Decision:
    decision = evaluate(order, market, at)
    if decision.status != "rejected" or any(issue.fix is None for issue in decision.issues):
        return decision
    fixed = dict(order)
    for issue in decision.issues:
        fixed |= issue.fix or {}
    if sizes := [int(i.fix["qty"]) for i in decision.issues if i.fix and "qty" in i.fix]:
        fixed["qty"] = str(min(sizes))  # more than one limit can apply
    if evaluate(fixed, market, at).status == "rejected":
        return decision
    return replace(decision, suggested_order=fixed)


def evaluate(order: dict[str, Any], market: MarketData, at: datetime) -> Decision:
    """Find every problem in an order. `check_order` adds the suggested fix."""
    symbol = str(order.get("symbol", ""))
    try:
        session = session_at(at)
        target, release = release_time(order, session, at)
    except CalendarError as e:
        issue = Issue("CALENDAR_UNKNOWN", "symbol", f"{e}. Load a newer calendar.", "sessions")
        return Decision("rejected", symbol, "unknown", [issue])

    # The base price, what follows from it, and the risk flags are only known for the current day.
    range_known = release.astimezone(KST).date() == at.astimezone(KST).date()

    security, issues = _find_security(symbol, market)
    issues += _check_form(order)
    statuses = [
        s for s in market.statuses if security is not None and s.covers(security.symbol, release)
    ]
    auctions = [s for s in statuses if s.kind == "CALL_AUCTION"]
    # A stock on its first day today is no longer on it when tomorrow's order is released.
    flags = [f for f in security.risk_flags if range_known or f != "FIRST_DAY"] if security else []
    # A stock in liquidation trading never trades continuously, only in 30-minute auctions.
    in_auction = bool(auctions) or "LIQUIDATION" in flags
    issues += _check_session(order, security, target, flags, in_auction)
    warnings = [RiskWarning(f, RISK_FLAGS[f]) for f in flags]
    notes: list[str] = []
    if security is not None:
        issues += _check_confirmation(order, security, flags)
        issues += [_halt_issue(security, s) for s in statuses if s.kind == "HALT"]
        if security.kind == "ETF":
            issues.append(_etf_issue(release))
        else:
            issues += _check_price(order, security, range_known)
            if range_known:
                split, too_large = _check_order_size(order, security)
                notes += split
                issues += too_large
        issues += _check_foreign_limits(order, security)

    if issues:
        return Decision("rejected", symbol, session.value, issues, warnings=warnings)
    notes += [
        f"{s.reason}: orders wait in a call auction and fill together at one price. {s.until}"
        for s in auctions
    ]
    if release <= at:
        return Decision("accepted", symbol, session.value, notes=notes, warnings=warnings)
    recheck = ["halts", "foreign-limits"]
    if not range_known:
        recheck += ["price-limits", "risk-flags"]
    return Decision(
        "queued",
        symbol,
        session.value,
        release_at=release.isoformat(),
        recheck=recheck,
        notes=notes,
        warnings=warnings,
    )


def release_time(order: dict[str, Any], session: Session, at: datetime) -> tuple[Session, datetime]:
    """The session this order will trade in, and when it can go to KRX."""
    extended = order.get("extended_hours") is True
    if session in DAY_SESSIONS or (extended and session is Session.AFTER_MARKET):
        return session, at
    return next_order_window(at, after_market=extended)


def _find_security(symbol: str, market: MarketData) -> tuple[Security | None, list[Issue]]:
    if security := market.securities.get(symbol):
        return security, []
    ticker, _, mic = symbol.partition(":")
    if ticker.isalnum() and mic in ("", *KOREAN_MICS):
        for korean_mic in KOREAN_MICS:
            if security := market.securities.get(f"{ticker.zfill(6)}:{korean_mic}"):
                message = (
                    f"Use {security.symbol} for {security.name}. Korean codes have six characters, "
                    "including any leading zeros, and each belongs to one market."
                )
                fix = {"symbol": security.symbol}
                return security, [Issue("SYMBOL_FORMAT", "symbol", message, "symbols", fix)]
    if mic in KOREAN_MICS:
        message = f"{symbol} is not in the security list."
        return None, [Issue("SYMBOL_UNKNOWN", "symbol", message, "symbols")]
    message = "Use TICKER:MIC, for example 005930:XKRX (KOSPI) or 247540:XKOS (KOSDAQ)."
    return None, [Issue("SYMBOL_FORMAT", "symbol", message, "symbols")]


def _number(value: Any) -> Decimal | None:
    """Read an order number. Alpaca accepts both strings and JSON numbers."""
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        return None
    try:
        number = Decimal(str(value))
    except InvalidOperation:
        return None
    return number if number.is_finite() else None


def _check_form(order: dict[str, Any]) -> list[Issue]:
    issues = []
    if order.get("side") not in ("buy", "sell"):
        issues.append(Issue("INVALID_SIDE", "side", "side must be buy or sell.", "orders"))

    if order.get("notional") is not None:
        issues.append(
            Issue(
                "NOTIONAL_NOT_SUPPORTED",
                "notional",
                "KRX trades whole shares, so an order by amount cannot be sent. Use qty.",
                "lots",
            )
        )
    else:
        qty = _number(order.get("qty"))
        if qty is None or qty <= 0:
            issues.append(Issue("INVALID_QTY", "qty", "qty must be a positive number.", "lots"))
        elif qty != int(qty):
            whole = int(qty)
            issues.append(
                Issue(
                    "FRACTIONAL_QTY",
                    "qty",
                    f"KRX trades only whole shares, so {qty} shares will not work.",
                    "lots",
                    {"qty": str(whole)} if whole else None,
                )
            )

    kind = order.get("type")
    if kind not in ("limit", "market"):
        issues.append(
            Issue(
                "TYPE_NOT_SUPPORTED",
                "type",
                f"This version supports limit and market orders, not {kind!r}.",
                "orders",
            )
        )
    has_price = order.get("limit_price") is not None
    if kind == "limit" and not has_price:
        issues.append(
            Issue("PRICE_MISSING", "limit_price", "A limit order needs limit_price.", "orders")
        )
    if kind == "market" and has_price:
        issues.append(
            Issue(
                "PRICE_NOT_ALLOWED",
                "limit_price",
                "A market order cannot carry limit_price.",
                "orders",
            )
        )

    tif = order.get("time_in_force")
    if tif == "gtc":
        issues.append(
            Issue(
                "GTC_NOT_SUPPORTED",
                "time_in_force",
                "KRX orders end with the session. Use day and send the order again tomorrow.",
                "orders",
                {"time_in_force": "day"},
            )
        )
    elif tif not in ("day", "ioc", "fok"):
        issues.append(
            Issue(
                "TIF_NOT_SUPPORTED",
                "time_in_force",
                f"This version supports day, ioc and fok, not {tif!r}.",
                "orders",
            )
        )
    return issues


def _check_session(
    order: dict[str, Any],
    security: Security | None,
    target: Session,
    flags: list[str],
    in_auction: bool,
) -> list[Issue]:
    issues = []
    if (in_auction or target in AUCTIONS) and order.get("time_in_force") in ("ioc", "fok"):
        issues.append(
            Issue(
                "TIF_NOT_IN_AUCTION",
                "time_in_force",
                "ioc and fok need continuous trading, and this order would enter a call auction.",
                "orders",
            )
        )
    limit_only = None
    if "LIQUIDATION" in flags:
        limit_only = "in the last days before delisting"
    elif "FIRST_DAY" in flags and target is Session.OPENING_AUCTION:
        limit_only = "until a newly listed stock has its first price"
    if limit_only and order.get("type") == "market":
        issues.append(
            Issue(
                "MARKET_ORDER_NOT_ALLOWED",
                "type",
                f"KRX does not take market orders {limit_only}. Use a limit order.",
                "orders",
            )
        )
    if target is Session.AFTER_MARKET:
        if order.get("type") == "market":
            issues.append(
                Issue(
                    "MARKET_ORDER_AFTER_HOURS",
                    "type",
                    "The KRX After-Market does not take market orders. Use a limit order.",
                    "sessions",
                )
            )
        if security is not None and not security.after_market:
            issues.append(
                Issue(
                    "NOT_IN_AFTER_MARKET",
                    "symbol",
                    f"{security.name} does not trade in the KRX After-Market.",
                    "sessions",
                )
            )
    return issues


def _check_confirmation(order: dict[str, Any], security: Security, flags: list[str]) -> list[Issue]:
    """A client may always sell. Buying the riskiest stocks takes the client's own confirmation."""
    risky = [f for f in flags if f in NEEDS_CONFIRMATION]
    if not risky or order.get("side") != "buy" or order.get("risk_confirmed") is True:
        return []
    return [
        Issue(
            "RISK_NOT_CONFIRMED",
            "risk_confirmed",
            f"Show the client the warning for {security.name} ({', '.join(risky)}). If the client "
            "agrees, send the order again with risk_confirmed set to true.",
            "risk-flags",
        )
    ]


def _halt_issue(security: Security, halt: TradingStatus) -> Issue:
    return Issue(
        "HALTED",
        "symbol",
        f"{security.name} has been halted since {halt.start.astimezone(KST):%Y-%m-%d %H:%M} KST. "
        f"{HALT_REASONS[halt.reason_code]}: {halt.reason}. {halt.until}",
        "halts",
        details={
            "reason_code": halt.reason_code,
            "resumes_at": halt.end.isoformat() if halt.end else None,
        },
    )


def _etf_issue(at: datetime) -> Issue:
    if at.astimezone(KST).date() < ETF_ALLOWED_FROM:
        reason = f"ETFs are expected to open to foreign omnibus accounts on {ETF_ALLOWED_FROM}."
    else:
        reason = "ETFs use their own price steps, which this version does not cover."
    return Issue("ETF_NOT_SUPPORTED", "symbol", reason, "etfs")


def price_range(security: Security) -> tuple[int, int, str] | None:
    """Today's lowest and highest price and where they come from. None when there is no limit."""
    if "LIQUIDATION" in security.risk_flags:
        return None
    if "FIRST_DAY" in security.risk_flags:
        basis = f"60% to 400% of the offer price of {security.base_price:,}"
        return *first_day_limits(security.base_price), basis
    basis = f"30% above or below the base price of {security.base_price:,}"
    return *price_limits(security.base_price), basis


def _check_price(order: dict[str, Any], security: Security, range_known: bool) -> list[Issue]:
    if order.get("type") != "limit" or order.get("limit_price") is None:
        return []
    price = _number(order["limit_price"])
    if price is None or price <= 0:
        return [
            Issue(
                "INVALID_PRICE", "limit_price", "limit_price must be a positive number.", "orders"
            )
        ]

    side = order.get("side")
    # The closest valid price that is no worse for the client: lower for a buy, higher for a sell.
    better = round_to_tick(price, up=side == "sell")
    fix = {"limit_price": str(better)} if side in ("buy", "sell") and better > 0 else None

    issues = []
    if range_known and (allowed := price_range(security)):
        low, high, basis = allowed
        if side == "buy" and price >= low:
            fix = {"limit_price": str(min(better, high))}
        elif side == "sell" and price <= high:
            fix = {"limit_price": str(max(better, low))}
        else:
            fix = None
        if not low <= price <= high:
            issues.append(
                Issue(
                    "PRICE_LIMIT",
                    "limit_price",
                    f"{price:,} is outside today's range of {low:,} to {high:,} KRW ({basis}).",
                    "price-limits",
                    fix,
                )
            )
    tick = tick_size(price)
    if price % tick:
        issues.append(
            Issue(
                "TICK_SIZE",
                "limit_price",
                f"{price:,} is not a valid price. At this level prices move in steps of "
                f"{tick:,} KRW.",
                "tick-size",
                fix,
            )
        )
    return issues


def _check_order_size(order: dict[str, Any], security: Security) -> tuple[list[str], list[Issue]]:
    """The Korean broker splits a very large order. A split order cannot be all or nothing."""
    qty = _number(order.get("qty"))
    if qty is None or security.listed_shares is None:
        return [], []
    most = max_order_qty(security.base_price, security.listed_shares)
    if qty <= most:
        return [], []
    limit = f"KRX takes at most {most:,} shares of {security.name} in one order today"
    if order.get("time_in_force") != "fok":
        return [f"{limit}, so the Korean broker must split this one."], []
    message = f"{limit}. A larger order is split, and then fok cannot fill it all or nothing."
    return [], [Issue("FOK_TOO_LARGE", "qty", message, "order-size", {"qty": str(most)})]


def _check_foreign_limits(order: dict[str, Any], security: Security) -> list[Issue]:
    if order.get("side") != "buy":
        return []
    if security.per_investor_cap:
        return [
            Issue(
                "PER_INVESTOR_LIMIT",
                "symbol",
                f"{security.name} has a limit for each foreign investor. A broker cannot check it "
                "inside an omnibus account, so it must reject every buy.",
                "foreign-limits",
            )
        ]
    qty = _number(order.get("qty"))
    room = security.foreign_room
    if qty is None or room is None or qty <= room:
        return []
    return [
        Issue(
            "FOREIGN_LIMIT",
            "qty",
            f"{security.name} has a legal cap on foreign ownership. "
            f"Foreigners can buy {room:,} more shares, and this order is for {qty:,}. "
            "The broker must reject the whole order.",
            "foreign-limits",
            {"qty": str(room)} if room else None,
        )
    ]
