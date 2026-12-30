"""An order screen that follows the rules answer never sends an order that comes back rejected."""

import json
from datetime import datetime
from itertools import product
from pathlib import Path

import pytest

from korea_kit.cli import main
from korea_kit.orders import MarketData, check_order
from korea_kit.rules import order_rules

MARKET = MarketData.load(Path(__file__).parents[1] / "data/market")
TIMES = [
    "2026-12-28T07:00+09:00",  # before the open
    "2026-12-28T08:45+09:00",  # opening auction
    "2026-12-28T10:30+09:00",  # one stock is halted
    "2026-12-28T13:06+09:00",  # one stock is in a volatility interruption
    "2026-12-28T15:25+09:00",  # closing auction
    "2026-12-28T17:00+09:00",  # after the close
    "2026-12-29T11:05+09:00",  # market-wide circuit breaker
    "2026-12-29T11:25+09:00",  # reopening auction
    "2026-12-31T10:30+09:00",  # holiday
]


def at(text):
    return datetime.fromisoformat(text)


def prices(rules):
    """Both ends of the range and the first two prices of every step."""
    found = {rules.price_low, rules.price_high} - {None}
    for s in rules.price_steps:
        found |= {s.from_price, s.from_price + s.step}
    return sorted(p for p in found if rules.price_high is None or p <= rules.price_high)


@pytest.mark.parametrize("symbol,when", list(product(MARKET.securities, TIMES)))
def test_a_screen_that_follows_the_rules_never_gets_a_rejection(symbol, when):
    rules = order_rules(symbol, MARKET, at(when))
    for name, side in (("buy", rules.buy), ("sell", rules.sell)):
        types = [{"type": "limit", "limit_price": str(p)} for p in prices(rules)]
        types += [{"type": t} for t in rules.order_types if t != "limit"]
        for tif, price in product(rules.time_in_force, types):
            order = {
                "symbol": symbol,
                "side": name,
                "qty": str(side.max_qty or rules.lot_size),
                "time_in_force": tif,
                "risk_confirmed": side.needs_confirmation,
            } | price
            status = check_order(order, MARKET, at(when)).status
            assert (status != "rejected") == side.allowed, order


@pytest.mark.parametrize("symbol", ["005930:XKRX", "000660:XKRX", "999910:XKRX", "999970:XKOS"])
def test_one_step_outside_the_range_is_rejected(symbol):
    rules = order_rules(symbol, MARKET, at("2026-12-28T10:30+09:00"))
    order = {"symbol": symbol, "side": "buy", "qty": "1", "type": "limit", "time_in_force": "day"}
    order["risk_confirmed"] = rules.buy.needs_confirmation
    for price in (rules.price_low - 1, rules.price_high + rules.price_steps[-1].step):
        codes = {
            i.code
            for i in check_order(
                order | {"limit_price": str(price)}, MARKET, at("2026-12-28T10:30+09:00")
            ).issues
        }
        assert "PRICE_LIMIT" in codes


def test_the_range_is_unknown_for_an_order_that_waits_until_tomorrow():
    rules = order_rules("005930:XKRX", MARKET, at("2026-12-28T17:00+09:00"))
    assert rules.release_at == "2026-12-29T08:30:00+09:00"
    assert rules.price_low is None and rules.price_high is None
    assert len(rules.price_steps) == 7


@pytest.mark.parametrize("symbol,when", list(product(MARKET.securities, TIMES)))
def test_a_choice_the_rules_leave_out_is_rejected(symbol, when):
    rules = order_rules(symbol, MARKET, at(when))
    order = {"symbol": symbol, "side": "sell", "qty": "1", "time_in_force": "day"}
    limit = {"type": "limit", "limit_price": str(MARKET.securities[symbol].base_price)}
    left_out = [{"type": t} for t in {"market"} - {*rules.order_types}]
    left_out += [limit | {"time_in_force": t} for t in {"ioc", "fok"} - {*rules.time_in_force}]
    for choice in left_out:
        assert check_order(order | choice, MARKET, at(when)).status == "rejected", choice


def test_order_types_follow_the_stock_and_the_moment():
    def types(symbol, when):
        return order_rules(symbol, MARKET, at(when)).order_types

    assert types("999970:XKOS", "2026-12-28T08:45+09:00") == ["limit"]
    assert types("999970:XKOS", "2026-12-28T10:30+09:00") == ["limit", "market"]
    assert types("999980:XKRX", "2026-12-28T10:30+09:00") == ["limit"]


def test_the_split_size_is_todays_only():
    assert order_rules("005930:XKRX", MARKET, at("2026-12-28T10:30+09:00")).max_order_qty == 544366
    assert order_rules("005930:XKRX", MARKET, at("2026-12-28T17:00+09:00")).max_order_qty is None


def test_foreign_room_becomes_the_largest_buy():
    rules = order_rules("999910:XKRX", MARKET, at("2026-12-28T10:30+09:00"))
    assert rules.buy.max_qty == 1200
    assert rules.sell.max_qty is None


def test_a_limit_for_each_investor_blocks_buys_only():
    rules = order_rules("999950:XKRX", MARKET, at("2026-12-28T10:30+09:00"))
    assert [b["code"] for b in rules.buy.blocked_by] == ["PER_INVESTOR_LIMIT"]
    assert rules.sell.allowed


def test_command_prints_json(capsys):
    assert main(["rules", "005930:XKRX", "--at", "2026-12-28T10:30+09:00"]) == 0
    assert json.loads(capsys.readouterr().out)["price_high"] == 238500


def test_command_explains_an_unknown_stock(capsys):
    assert main(["rules", "AAPL"]) == 2
    assert "AAPL is not in the security list" in capsys.readouterr().err
