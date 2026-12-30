"""Reconcile a foreign omnibus account and draft its quarterly end-investor report.

In a Korean omnibus account, the foreign broker holds one account at a Korean broker and keeps its
own record of which client owns what. Two things must hold before the quarterly report goes out:

1. Fills: every trade in the omnibus account belongs to a client, and the other way round. Buys and
   sells are compared separately, because netting one against the other is not allowed.
2. Holdings: opening balance + settled trades = the Korean broker's quarter-end balance.

Trades that have not settled yet are listed apart from errors, because in late December they are
easy to mistake for a break. No report is written while a break is open.
"""

from __future__ import annotations

import csv
import re
from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from .market import is_trading_day, settlement_date

BROKER_DUE_DAY = 10  # foreign broker to Korean broker
FSS_DUE_DAY = 15  # Korean broker to the Financial Supervisory Service

# The official form takes codes in place of a name (up to 100 letters) and an id number (up to 20
# letters and digits). The narrower shapes below are this tool's own, so that a real name, a
# passport number or a legal entity identifier can never pass as a code.
NAME_CODE = re.compile(r"[a-p]{40}")
ID_CODE = re.compile(r"[0-9a-f]{20}")
CLIENT_COLUMNS = {"client_id", "name_code", "id_code", "country", "type"}

# Pension funds and similar investors may not trade through an omnibus account.
CLIENT_TYPES = {"INDIVIDUAL", "CORPORATE", "FUND"}


@dataclass(frozen=True)
class Holder:
    """The foreign broker, in whose name the omnibus account is open."""

    name: str
    id: str
    country: str
    type: str


@dataclass(frozen=True)
class Client:
    client_id: str
    name_code: str
    id_code: str
    country: str
    type: str


@dataclass(frozen=True)
class Trade:
    trade_id: str
    trade_date: date
    client_id: str | None  # None for a trade in the omnibus account itself
    symbol: str
    side: str
    qty: int
    price: int

    @property
    def signed_qty(self) -> int:
        return self.qty if self.side == "buy" else -self.qty

    @property
    def settles(self) -> date:
        return settlement_date(self.trade_date)


@dataclass(frozen=True)
class OmnibusData:
    holder: Holder
    clients: dict[str, Client]
    opening: dict[tuple[str, str], int]  # (client_id, symbol) -> settled shares
    client_trades: list[Trade]
    omnibus_trades: list[Trade]
    statement: dict[str, int]  # symbol -> settled shares at the Korean broker

    @classmethod
    def load(cls, folder: Path) -> OmnibusData:
        clients = {}
        for r in _rows(folder / "clients.csv"):
            if extra := set(r) - CLIENT_COLUMNS:
                raise ValueError(f"clients.csv has columns that must not be here: {sorted(extra)}")
            for column, code in (("name_code", NAME_CODE), ("id_code", ID_CODE)):
                if not code.fullmatch(r[column]):
                    raise ValueError(f"{column} of client {r['client_id']} is not encrypted")
            if r["type"] not in CLIENT_TYPES:
                raise ValueError(
                    f"client {r['client_id']} has type {r['type']!r}. An omnibus account is open "
                    f"only to {', '.join(sorted(CLIENT_TYPES))}"
                )
            clients[r["client_id"]] = Client(**r)
        if len({c.id_code for c in clients.values()}) < len(clients):
            raise ValueError("two clients share one id_code")
        (holder,) = _rows(folder / "account.csv")
        data = cls(
            holder=Holder(**holder),
            clients=clients,
            opening={
                (r["client_id"], r["symbol"]): int(r["qty"])
                for r in _rows(folder / "opening_positions.csv")
            },
            client_trades=[_trade(r) for r in _rows(folder / "client_trades.csv")],
            omnibus_trades=[_trade(r) for r in _rows(folder / "omnibus_trades.csv")],
            statement={r["symbol"]: int(r["qty"]) for r in _rows(folder / "broker_statement.csv")},
        )
        used = {t.client_id for t in data.client_trades} | {c for c, _ in data.opening}
        if unknown := used - set(clients):
            raise ValueError(f"unknown client ids: {sorted(map(str, unknown))}")
        return data


def _rows(path: Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _trade(r: dict[str, str]) -> Trade:
    trade = Trade(
        trade_id=r["trade_id"],
        trade_date=date.fromisoformat(r["trade_date"]),
        client_id=r.get("client_id"),
        symbol=r["symbol"],
        side=r["side"],
        qty=int(r["qty"]),
        price=int(r["price"]),
    )
    if trade.side not in ("buy", "sell") or trade.qty <= 0 or trade.price <= 0:
        raise ValueError(f"trade {trade.trade_id} has an invalid side, qty or price")
    return trade


@dataclass(frozen=True)
class FillBreak:
    trade_date: date
    symbol: str
    side: str
    price: int
    client_qty: int
    omnibus_qty: int
    duplicate_ids: tuple[str, ...]

    @property
    def signed_gap(self) -> int:
        """How many shares the omnibus account holds beyond the client records."""
        gap = self.omnibus_qty - self.client_qty
        return gap if self.side == "buy" else -gap

    @property
    def cause(self) -> str:
        if self.duplicate_ids:
            return f"client trade recorded twice ({', '.join(self.duplicate_ids)})"
        if self.client_qty < self.omnibus_qty:
            return "traded in the omnibus account but not assigned to a client"
        return "recorded for a client but not traded in the omnibus account"


@dataclass(frozen=True)
class Holding:
    symbol: str
    client_total: int
    statement: int
    explained: int  # part of the gap that comes from fill breaks
    unsettled: int  # traded, but not settled by quarter end

    @property
    def gap(self) -> int:
        return self.statement - self.client_total

    @property
    def unexplained(self) -> int:
        return self.gap - self.explained


@dataclass(frozen=True)
class Reconciliation:
    as_of: date
    fill_breaks: list[FillBreak]
    holdings: list[Holding]

    @property
    def clean(self) -> bool:
        return not self.fill_breaks and not any(h.gap for h in self.holdings)


def quarter_dates(quarter: str) -> tuple[date, date]:
    """First and last calendar day of a quarter written as 2026-Q4."""
    match = re.fullmatch(r"(\d{4})-Q([1-4])", quarter)
    if not match:
        raise ValueError(f"write the quarter like 2026-Q4, not {quarter!r}")
    year, last_month = int(match[1]), int(match[2]) * 3
    after = date(year + last_month // 12, last_month % 12 + 1, 1)
    return date(year, last_month - 2, 1), after - timedelta(days=1)


def report_due(quarter: str) -> tuple[date, date]:
    """(foreign broker to Korean broker, Korean broker to the FSS)."""
    after = quarter_dates(quarter)[1] + timedelta(days=1)
    return after.replace(day=BROKER_DUE_DAY), after.replace(day=FSS_DUE_DAY)


def last_trading_day(day: date) -> date:
    """The latest Korean trading day on or before a date."""
    while not is_trading_day(day):
        day -= timedelta(days=1)
    return day


def reconcile(data: OmnibusData, quarter: str) -> Reconciliation:
    end = quarter_dates(quarter)[1]
    client_trades = [t for t in data.client_trades if t.trade_date <= end]
    omnibus_trades = [t for t in data.omnibus_trades if t.trade_date <= end]

    fill_breaks = _fill_breaks(client_trades, omnibus_trades)

    totals: Counter[str] = Counter()
    for (_, symbol), qty in data.opening.items():
        totals[symbol] += qty
    unsettled: Counter[str] = Counter()
    for t in client_trades:
        (totals if t.settles <= end else unsettled)[t.symbol] += t.signed_qty
    explained: Counter[str] = Counter()
    for b in fill_breaks:
        if settlement_date(b.trade_date) <= end:
            explained[b.symbol] += b.signed_gap

    holdings = [
        Holding(s, totals[s], data.statement.get(s, 0), explained[s], unsettled[s])
        for s in sorted(set(totals) | set(unsettled) | set(data.statement))
    ]
    return Reconciliation(end, fill_breaks, holdings)


def _fill_breaks(client_trades: list[Trade], omnibus_trades: list[Trade]) -> list[FillBreak]:
    def by_fill(trades: list[Trade]) -> Counter[tuple[date, str, str, int]]:
        total: Counter[tuple[date, str, str, int]] = Counter()
        for t in trades:
            total[t.trade_date, t.symbol, t.side, t.price] += t.qty
        return total

    clients, omnibus = by_fill(client_trades), by_fill(omnibus_trades)
    seen = Counter(t.trade_id for t in client_trades)
    breaks = []
    for key in sorted(set(clients) | set(omnibus)):
        if clients[key] == omnibus[key]:
            continue
        duplicates = {
            t.trade_id
            for t in client_trades
            if seen[t.trade_id] > 1 and (t.trade_date, t.symbol, t.side, t.price) == key
        }
        breaks.append(FillBreak(*key, clients[key], omnibus[key], tuple(sorted(duplicates))))
    return breaks


# Same fields and order as the form in the KOFIA omnibus account guidelines (April 2026).
REPORT_COLUMNS = (
    "holder_name",
    "holder_id",
    "holder_country",
    "holder_type",
    "investor_name",
    "investor_id",
    "investor_country",
    "investor_type",
    "stock_name",
    "stock_code",
    "transaction_type",
    "transaction_date",
    "settlement_date",
    "quantity",
    "price",
    "total_amount",
)


def report_rows(
    data: OmnibusData, quarter: str, stock_names: dict[str, str]
) -> list[dict[str, object]]:
    """One line per client trade in the quarter. Refuses to run while a break is open."""
    if not reconcile(data, quarter).clean:
        raise ValueError("the account does not reconcile, so no report can be drafted")
    first, last = quarter_dates(quarter)
    rows = []
    for t in sorted(data.client_trades, key=lambda t: (t.trade_date, t.trade_id)):
        if not first <= t.trade_date <= last:
            continue
        if t.symbol not in stock_names:
            raise ValueError(f"no stock name for {t.symbol}")
        client = data.clients[str(t.client_id)]
        values = (
            data.holder.name,
            data.holder.id,
            data.holder.country,
            data.holder.type,
            client.name_code,
            client.id_code,
            client.country,
            client.type,
            stock_names[t.symbol],
            t.symbol.partition(":")[0],
            t.side,
            t.trade_date,
            t.settles,
            t.qty,
            t.price,
            t.qty * t.price,
        )
        assert len(values) == len(REPORT_COLUMNS)
        rows.append(dict(zip(REPORT_COLUMNS, values)))
    return rows


def write_report(rows: list[dict[str, object]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, REPORT_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
