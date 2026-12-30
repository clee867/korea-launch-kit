"""Command line: demo, rules, check, submit, reconcile."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from .alpaca import AlpacaError, submit_paper_order
from .market import KST
from .omnibus import (
    OmnibusData,
    Reconciliation,
    last_trading_day,
    reconcile,
    report_due,
    report_rows,
    write_report,
)
from .orders import Decision, MarketData, check_order, is_korean
from .rules import OrderRules, order_rules

DATA = Path(__file__).resolve().parents[2] / "data"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="korea-kit", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("demo", help="run the whole story on sample data")

    p = commands.add_parser("rules", help="show what an order screen may offer for a Korean stock")
    p.add_argument("symbol", help="for example 005930:XKRX")
    p.add_argument("--at", type=_time, help="pretend it is this time, with a time zone")
    p.add_argument("--market", type=Path, default=DATA / "market", help="market data folder")

    for name, text in (
        ("check", "check a Korean order against KRX rules"),
        ("submit", "US order: send to Alpaca paper trading. Korean order: check and simulate"),
    ):
        p = commands.add_parser(name, help=text)
        p.add_argument("order", help="path to an order in JSON, or - to read standard input")
        p.add_argument("--at", type=_time, help="pretend it is this time, with a time zone")
        p.add_argument("--market", type=Path, default=DATA / "market", help="market data folder")

    p = commands.add_parser("reconcile", help="reconcile an omnibus account and draft its report")
    p.add_argument("folder", type=Path)
    p.add_argument("--quarter", required=True, help="for example 2026-Q4")
    p.add_argument("--market", type=Path, default=DATA / "market", help="market data folder")
    p.add_argument("--out", type=Path, default=Path("out"), help="where to write the report")

    args = parser.parse_args(argv)
    try:
        if args.command == "demo":
            return _demo()
        if args.command == "rules":
            when = args.at or datetime.now(KST)
            rules = order_rules(args.symbol, MarketData.load(args.market), when)
            print(json.dumps(rules.to_dict(), indent=2, ensure_ascii=False))
            return 0
        if args.command == "reconcile":
            return _reconcile(args.folder, args.quarter, MarketData.load(args.market), args.out)
        return _order(args)
    except (OSError, ValueError, AlpacaError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


def _time(text: str) -> datetime:
    when = datetime.fromisoformat(text)
    if when.tzinfo is None:
        raise argparse.ArgumentTypeError("add a time zone, for example 2026-12-28T10:00+09:00")
    return when


def _order(args: argparse.Namespace) -> int:
    raw = sys.stdin.read() if args.order == "-" else Path(args.order).read_text("utf-8")
    order = json.loads(raw)
    if not isinstance(order, dict):
        raise ValueError("an order must be a JSON object")

    if args.command == "submit" and not is_korean(order.get("symbol")):
        print(json.dumps(submit_paper_order(order), indent=2))
        return 0

    decision = check_order(order, MarketData.load(args.market), args.at or datetime.now(KST))
    result = decision.to_dict()
    if args.command == "submit":
        result["note"] = "Simulation only. No Korean order was sent anywhere."
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 1 if decision.status == "rejected" else 0


# --- Omnibus --------------------------------------------------------------------------------


def _reconcile(folder: Path, quarter: str, market: MarketData, out: Path) -> int:
    data = OmnibusData.load(folder)
    result = reconcile(data, quarter)
    _print_reconciliation(result)
    if not result.clean:
        print("  REPORT ON HOLD  Fix the open items first.")
        return 1
    rows = report_rows(data, quarter, {s.symbol: s.name for s in market.securities.values()})
    path = out / f"end-investor-report-{quarter}.csv"
    write_report(rows, path)
    to_broker, to_fss = report_due(quarter)
    print(f"  REPORT DRAFTED  {len(rows)} trades -> {path}")
    print(
        f"  Send to the Korean broker by {to_broker:%a %Y-%m-%d} "
        f"(last trading day: {last_trading_day(to_broker):%a %Y-%m-%d}).\n"
        f"  The Korean broker reports to the FSS by {to_fss:%a %Y-%m-%d}."
    )
    return 0


def _print_reconciliation(result: Reconciliation) -> None:
    print(f"  Holdings on {result.as_of} (settled shares)")
    print(f"  {'symbol':<14}{'clients':>9}{'broker':>9}{'gap':>7}{'not settled':>13}")
    for h in result.holdings:
        print(f"  {h.symbol:<14}{h.client_total:>9,}{h.statement:>9,}{h.gap:>7,}{h.unsettled:>13,}")
    if any(h.unsettled for h in result.holdings):
        print("  Not settled: traded this quarter, settles in the next. This is timing, not a gap.")
    for b in result.fill_breaks:
        print(
            f"  OPEN ITEM  {b.trade_date} {b.symbol} {b.side}: clients {b.client_qty:,}, "
            f"omnibus {b.omnibus_qty:,}\n             {b.cause}"
        )
    for h in result.holdings:
        if h.unexplained:
            print(f"  OPEN ITEM  {h.symbol}: {h.unexplained:+,} shares with no matching trade")


# --- Demo -----------------------------------------------------------------------------------

_ORDER = {
    "symbol": "005930:XKRX",
    "side": "buy",
    "qty": "10",
    "type": "limit",
    "limit_price": "183700",
    "time_in_force": "day",
}

_SCREENS = (
    ("A large stock on a normal day", "005930:XKRX", "2026-12-28T10:30+09:00"),
    ("A stock that foreigners may own only in part", "999910:XKRX", "2026-12-28T10:30+09:00"),
    ("The same large stock when the whole market stops", "005930:XKRX", "2026-12-29T11:05+09:00"),
)

_SCENARIOS: tuple[tuple[str, str, dict[str, Any]], ...] = (
    ("A valid order", "2026-12-28T10:30+09:00", {}),
    (
        "US habits: decimals, a fraction of a share, good-till-cancelled",
        "2026-12-28T10:30+09:00",
        {"limit_price": "183750.55", "qty": "1.5", "time_in_force": "gtc"},
    ),
    (
        "A code without its leading zeros",
        "2026-12-28T10:30+09:00",
        {"symbol": "5930:XKRX"},
    ),
    (
        "A buy above the daily price limit",
        "2026-12-28T10:30+09:00",
        {"limit_price": "250000"},
    ),
    (
        "A stock halted for a company disclosure",
        "2026-12-28T10:30+09:00",
        {"symbol": "999920:XKOS", "limit_price": "12340"},
    ),
    (
        "A stock under delisting review, with no date to reopen",
        "2026-12-28T10:30+09:00",
        {"symbol": "999990:XKRX", "limit_price": "7200"},
    ),
    (
        "A stock on its first trading day, before the client confirms the risk",
        "2026-12-28T10:30+09:00",
        {"symbol": "999970:XKOS", "limit_price": "42000"},
    ),
    (
        "The same order after the client confirms",
        "2026-12-28T10:30+09:00",
        {"symbol": "999970:XKOS", "limit_price": "42000", "risk_confirmed": True},
    ),
    (
        "Selling a stock in its last days before delisting",
        "2026-12-28T10:30+09:00",
        {"symbol": "999980:XKRX", "side": "sell", "limit_price": "95"},
    ),
    (
        "The same sale as a market order",
        "2026-12-28T10:30+09:00",
        {"symbol": "999980:XKRX", "side": "sell", "type": "market", "limit_price": None},
    ),
    (
        "A stock in a two-minute volatility interruption (VI)",
        "2026-12-28T13:06+09:00",
        {"symbol": "999960:XKOS", "limit_price": "26500"},
    ),
    (
        "Any KOSPI stock during a market-wide circuit breaker",
        "2026-12-29T11:05+09:00",
        {},
    ),
    (
        "More shares than foreigners may still buy",
        "2026-12-28T10:30+09:00",
        {"symbol": "999910:XKRX", "qty": "5000", "limit_price": "48200"},
    ),
    (
        "More shares than KRX takes in one order",
        "2026-12-28T10:30+09:00",
        {"symbol": "999960:XKOS", "qty": "100000", "limit_price": "25000"},
    ),
    (
        "A stock with a limit for each foreign investor",
        "2026-12-28T10:30+09:00",
        {"symbol": "999950:XKRX", "limit_price": "38500"},
    ),
    (
        "A market order in the After-Market",
        "2026-12-28T17:00+09:00",
        {"type": "market", "limit_price": None, "extended_hours": True},
    ),
    ("An order sent on New Year's Eve, when KRX is closed", "2026-12-31T10:30+09:00", {}),
)


def _demo() -> int:
    market = MarketData.load(DATA / "market")
    print("PART 1  Before the order: what a partner's screen may offer\n")
    for title, symbol, at in _SCREENS:
        print(title)
        _print_rules(order_rules(symbol, market, datetime.fromisoformat(at)))

    print("PART 2  Check the orders that still arrive wrong\n")
    for title, at, changes in _SCENARIOS:
        order = {k: v for k, v in (_ORDER | changes).items() if v is not None}
        _print_decision(title, order, check_order(order, market, datetime.fromisoformat(at)))

    print("PART 3  Reconcile the omnibus account and draft the quarterly report\n")
    print("First run")
    _reconcile(DATA / "2026-q4-first-run", "2026-Q4", market, Path("out"))
    print("\nAfter the missing client trade is added")
    code = _reconcile(DATA / "2026-q4-corrected", "2026-Q4", market, Path("out"))
    print("\nAll clients, trades and sample companies are fictional. No order was sent.")
    return code


def _print_rules(rules: OrderRules) -> None:
    print(f"  {rules.symbol}  {rules.name}  [{rules.session}]")
    print(f"    Shares    whole shares, from {rules.lot_size}")
    if rules.price_low is not None and rules.price_high is not None:
        print(f"    Price     {rules.price_low:,} to {rules.price_high:,} KRW today")
    steps = ", ".join(f"{s.step:,} KRW from {s.from_price:,}" for s in rules.price_steps)
    print(f"    Steps     {steps}")
    print(f"    Types     {', '.join(rules.order_types)}")
    print(f"    Lasts     {', '.join(rules.time_in_force)}")
    if rules.max_order_qty:
        print(f"    Split     above {rules.max_order_qty:,} shares, into several orders")
    if rules.buy.max_qty is not None:
        print(f"    Buy up to {rules.buy.max_qty:,} shares, the room left for foreigners")
    if rules.buy.blocked_by == rules.sell.blocked_by:
        blocks = [("NO ORDERS", b) for b in rules.buy.blocked_by]
    else:
        blocks = [("NO BUYS", b) for b in rules.buy.blocked_by]
        blocks += [("NO SELLS", b) for b in rules.sell.blocked_by]
    for label, block in blocks:
        print(f"    {label}  {block['message']}")
    for warning in rules.warnings:
        print(f"    WARNING  {warning.message}")
    print()


def _print_decision(title: str, order: dict[str, Any], decision: Decision) -> None:
    price = order.get("limit_price", "market")
    print(title)
    print(
        f"  {order['side']} {order['qty']} {order['symbol']} @ {price} "
        f"{order['time_in_force']}  [{decision.session}]"
    )
    print(f"  {decision.status.upper()}")
    for issue in decision.issues:
        print(f"    {issue.code}: {issue.message}")
    if fixed := decision.suggested_order:
        changed = ", ".join(f"{k}={v}" for k, v in fixed.items() if order.get(k) != v)
        print(f"  SUGGESTED FIX  {changed}")
    for warning in decision.warnings:
        print(f"    WARNING  {warning.message}")
    for note in decision.notes:
        print(f"    {note}")
    if decision.release_at:
        release = datetime.fromisoformat(decision.release_at)
        print(f"    Goes to KRX at {release:%a %Y-%m-%d %H:%M} KST.")
        print(f"    Check again then: {', '.join(decision.recheck)}.")
    print()
