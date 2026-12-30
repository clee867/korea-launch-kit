import re
import shutil
from dataclasses import replace
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import pytest

from korea_kit.market import price_limits, tick_size
from korea_kit.orders import MarketData, check_order

MARKET_FOLDER = Path(__file__).parents[1] / "data" / "market"
MARKET = MarketData.load(MARKET_FOLDER)
OPEN = datetime.fromisoformat("2026-12-28T10:30+09:00")
AFTER = datetime.fromisoformat("2026-12-28T17:00+09:00")
AUCTION = datetime.fromisoformat("2026-12-28T08:45+09:00")


def order(**changes):
    base = {
        "symbol": "005930:XKRX",
        "side": "buy",
        "qty": "10",
        "type": "limit",
        "limit_price": "183700",
        "time_in_force": "day",
    }
    return {k: v for k, v in (base | changes).items() if v is not None}


def codes(decision):
    return {issue.code for issue in decision.issues}


def test_valid_orders_pass():
    assert check_order(order(), MARKET, OPEN).status == "accepted"
    assert check_order(order(qty=10, limit_price=183700.0), MARKET, OPEN).status == "accepted"
    assert check_order(order(type="market", limit_price=None), MARKET, OPEN).status == "accepted"
    assert check_order(order(time_in_force="ioc"), MARKET, OPEN).status == "accepted"
    assert check_order(order(), MARKET, AUCTION).status == "accepted"
    assert check_order(order(extended_hours=True), MARKET, AFTER).status == "accepted"


@pytest.mark.parametrize(
    "changes, expected",
    [
        ({"symbol": "005930"}, {"SYMBOL_FORMAT"}),
        ({"symbol": None}, {"SYMBOL_FORMAT"}),
        ({"symbol": "111111:XKRX"}, {"SYMBOL_UNKNOWN"}),
        ({"side": "short"}, {"INVALID_SIDE"}),
        ({"qty": "0"}, {"INVALID_QTY"}),
        ({"qty": "-5"}, {"INVALID_QTY"}),
        ({"qty": "NaN"}, {"INVALID_QTY"}),
        ({"qty": None}, {"INVALID_QTY"}),
        ({"qty": True}, {"INVALID_QTY"}),
        ({"qty": "0.5"}, {"FRACTIONAL_QTY"}),
        ({"qty": None, "notional": "100"}, {"NOTIONAL_NOT_SUPPORTED"}),
        ({"type": "stop"}, {"TYPE_NOT_SUPPORTED"}),
        ({"limit_price": None}, {"PRICE_MISSING"}),
        ({"type": "market"}, {"PRICE_NOT_ALLOWED"}),
        ({"limit_price": "abc"}, {"INVALID_PRICE"}),
        ({"limit_price": "0"}, {"INVALID_PRICE"}),
        ({"limit_price": "183750"}, {"TICK_SIZE"}),
        ({"limit_price": "238500"}, set()),
        ({"limit_price": "239000"}, {"PRICE_LIMIT"}),
        ({"limit_price": "128600"}, set()),
        ({"limit_price": "128500"}, {"PRICE_LIMIT"}),
        ({"time_in_force": "gtc"}, {"GTC_NOT_SUPPORTED"}),
        ({"time_in_force": "opg"}, {"TIF_NOT_SUPPORTED"}),
        ({"symbol": "999920:XKOS", "limit_price": "12340"}, {"HALTED"}),
        ({"symbol": "999940:XKRX", "limit_price": "75000"}, {"ETF_NOT_SUPPORTED"}),
    ],
)
def test_rejections_in_the_regular_session(changes, expected):
    decision = check_order(order(**changes), MARKET, OPEN)
    assert codes(decision) == expected
    assert decision.status == ("rejected" if expected else "accepted")


def test_auction_refuses_ioc_and_fok():
    for tif in ("ioc", "fok"):
        assert codes(check_order(order(time_in_force=tif), MARKET, AUCTION)) == {
            "TIF_NOT_IN_AUCTION"
        }


def test_after_market_needs_a_limit_price_and_an_eligible_stock():
    market_order = order(type="market", limit_price=None, extended_hours=True)
    assert codes(check_order(market_order, MARKET, AFTER)) == {"MARKET_ORDER_AFTER_HOURS"}
    watchlist = order(symbol="999930:XKRX", limit_price="4500", extended_hours=True)
    assert codes(check_order(watchlist, MARKET, AFTER)) == {"NOT_IN_AFTER_MARKET"}


def test_no_market_order_before_a_new_listing_has_its_first_price():
    def buy(at, **changes):
        first_day = {"symbol": "999970:XKOS", "type": "market", "limit_price": None}
        at = datetime.fromisoformat(at)
        return check_order(order(**first_day, risk_confirmed=True, **changes), MARKET, at)

    assert codes(buy("2026-12-28T08:45+09:00")) == {"MARKET_ORDER_NOT_ALLOWED"}
    assert codes(buy("2026-12-28T07:00+09:00")) == {"MARKET_ORDER_NOT_ALLOWED"}
    assert buy("2026-12-28T09:00+09:00").status == "accepted"
    assert buy("2026-12-28T21:00+09:00").status == "queued"  # tomorrow is its second day


@pytest.mark.parametrize("statuses", [MARKET.statuses, ()])
def test_liquidation_trading_takes_only_limit_orders_for_an_auction(statuses):
    # Even if the feed forgets to say that this stock trades by auction.
    market = replace(MARKET, statuses=statuses)
    sale = {"symbol": "999980:XKRX", "side": "sell"}
    at_market = order(**sale, type="market", limit_price=None)
    now_or_never = order(**sale, limit_price="95", time_in_force="ioc")
    assert check_order(order(**sale, limit_price="95"), market, OPEN).status == "accepted"
    assert codes(check_order(at_market, market, OPEN)) == {"MARKET_ORDER_NOT_ALLOWED"}
    assert codes(check_order(now_or_never, market, OPEN)) == {"TIF_NOT_IN_AUCTION"}


def test_a_very_large_order_is_split_unless_it_must_fill_all_at_once():
    def send(qty, **changes):
        volatile = {"symbol": "999960:XKOS", "limit_price": "25000", "qty": qty}
        return check_order(order(**volatile, **changes), MARKET, OPEN)

    assert send("80000").notes == []
    assert send("80000", time_in_force="fok").status == "accepted"
    for changes in ({"side": "buy"}, {"side": "sell"}, {"time_in_force": "ioc"}):
        decision = send("80001", **changes)
        assert decision.status == "accepted" and "must split" in decision.notes[0]
    all_or_nothing = send("80001", time_in_force="fok")
    assert codes(all_or_nothing) == {"FOK_TOO_LARGE"}
    assert all_or_nothing.suggested_order["qty"] == "80000"


def test_the_smaller_of_two_size_limits_wins():
    capped = replace(MARKET.securities["999960:XKOS"], foreign_room=90_000)
    big = order(
        symbol=capped.symbol, limit_price="25000", qty="95000.5", side="buy", time_in_force="fok"
    )
    decision = check_order(big, MarketData({capped.symbol: capped}), OPEN)
    assert codes(decision) == {"FRACTIONAL_QTY", "FOK_TOO_LARGE", "FOREIGN_LIMIT"}
    assert decision.suggested_order["qty"] == "80000"


def test_halt_starts_and_ends_on_time():
    halted = order(symbol="999920:XKOS", limit_price="12340")
    for minute, accepted in (("10:11", True), ("10:12", False), ("10:41", False), ("10:42", True)):
        when = datetime.fromisoformat(f"2026-12-28T{minute}+09:00")
        assert check_order(halted, MARKET, when).status == ("accepted" if accepted else "rejected")


@pytest.mark.parametrize(
    "symbol, reason_code, resumes_at",
    [
        ("999920:XKOS", "DISCLOSURE", "2026-12-28T10:42:00+09:00"),
        ("999990:XKRX", "DELISTING_REVIEW", None),
    ],
)
def test_a_halt_passes_on_its_reason_and_the_announced_end(symbol, reason_code, resumes_at):
    decision = check_order(order(symbol=symbol, type="market", limit_price=None), MARKET, OPEN)
    (halt,) = decision.issues
    assert halt.details == {"reason_code": reason_code, "resumes_at": resumes_at}


def test_a_halt_without_a_known_reason_keeps_the_exchanges_words(tmp_path):
    folder = shutil.copytree(MARKET_FOLDER, tmp_path / "market")
    row = "005930:XKRX,HALT,2026-12-28T09:00:00+09:00,,a reason we have not seen,\n"
    with open(folder / "trading_status.csv", "a", encoding="utf-8") as f:
        f.write(row)
    (halt,) = check_order(order(), MarketData.load(folder), OPEN).issues
    assert halt.details["reason_code"] == "OTHER"
    assert "a reason we have not seen" in halt.message


# --- Risky stocks stay open, with a warning --------------------------------------------------

FIRST_DAY = {"symbol": "999970:XKOS", "limit_price": "42000"}
LIQUIDATION = {"symbol": "999980:XKRX", "limit_price": "95"}


@pytest.mark.parametrize("stock, flag", [(FIRST_DAY, "FIRST_DAY"), (LIQUIDATION, "LIQUIDATION")])
def test_buying_the_riskiest_stocks_needs_the_clients_confirmation(stock, flag):
    refused = check_order(order(**stock), MARKET, OPEN)
    assert codes(refused) == {"RISK_NOT_CONFIRMED"}
    assert [w.code for w in refused.warnings] == [flag]
    assert refused.suggested_order is None  # an agent must not confirm for the client

    assert "RISK_NOT_CONFIRMED" in codes(
        check_order(order(**stock, risk_confirmed="yes"), MARKET, OPEN)
    )
    confirmed = check_order(order(**stock, risk_confirmed=True), MARKET, OPEN)
    assert confirmed.status == "accepted"
    assert [w.code for w in confirmed.warnings] == [flag]


@pytest.mark.parametrize("stock", [FIRST_DAY, LIQUIDATION])
def test_a_client_can_always_sell_a_risky_stock(stock):
    assert check_order(order(**stock, side="sell"), MARKET, OPEN).status == "accepted"


def test_a_watchlist_stock_only_gets_a_warning():
    decision = check_order(order(symbol="999930:XKRX", limit_price="4500"), MARKET, OPEN)
    assert decision.status == "accepted"
    assert [w.code for w in decision.warnings] == ["ADMINISTRATIVE_ISSUE"]


def test_first_day_uses_its_own_price_range():
    def price(value):
        return check_order(
            order(symbol="999970:XKOS", limit_price=value, risk_confirmed=True), MARKET, OPEN
        )

    assert price("9000").status == price("60000").status == "accepted"
    too_high = price("60100")
    assert codes(too_high) == {"PRICE_LIMIT"}
    assert too_high.suggested_order["limit_price"] == "60000"


def test_liquidation_trading_has_no_price_limit_but_keeps_its_tick():
    def sell(value):
        return check_order(
            order(symbol="999980:XKRX", side="sell", limit_price=value), MARKET, OPEN
        )

    assert sell("1").status == sell("99000").status == "accepted"
    assert codes(sell("99050")) == {"TICK_SIZE"}


def test_first_day_ends_before_a_queued_order_is_released():
    evening = check_order(
        order(**FIRST_DAY), MARKET, datetime.fromisoformat("2026-12-28T21:00+09:00")
    )
    assert evening.status == "queued"
    assert evening.warnings == []
    assert "risk-flags" in evening.recheck


def test_volatility_interruption_accepts_the_order_and_says_why_it_waits():
    during = datetime.fromisoformat("2026-12-28T13:06+09:00")
    vi = {"symbol": "999960:XKOS", "limit_price": "26500"}
    decision = check_order(order(**vi), MARKET, during)
    assert decision.status == "accepted"
    assert "Volatility interruption" in decision.notes[0] and "13:07" in decision.notes[0]
    assert codes(check_order(order(**vi, time_in_force="ioc"), MARKET, during)) == {
        "TIF_NOT_IN_AUCTION"
    }
    after = check_order(order(**vi), MARKET, datetime.fromisoformat("2026-12-28T13:07+09:00"))
    assert (after.status, after.notes) == ("accepted", [])


def test_stock_with_periodic_auctions_never_takes_ioc_or_fok():
    thin = {"symbol": "999930:XKRX", "limit_price": "4500"}
    assert check_order(order(**thin), MARKET, OPEN).notes
    for tif in ("ioc", "fok"):
        decision = check_order(order(**thin, time_in_force=tif), MARKET, OPEN)
        assert codes(decision) == {"TIF_NOT_IN_AUCTION"}


def test_circuit_breaker_stops_one_whole_market():
    during = datetime.fromisoformat("2026-12-29T11:05+09:00")
    assert codes(check_order(order(), MARKET, during)) == {"HALTED"}
    kosdaq = order(symbol="247540:XKOS", limit_price="94300")
    assert check_order(kosdaq, MARKET, during).status == "accepted"
    reopening = check_order(order(), MARKET, datetime.fromisoformat("2026-12-29T11:25+09:00"))
    assert reopening.status == "accepted" and "Reopening" in reopening.notes[0]
    assert (
        check_order(order(), MARKET, datetime.fromisoformat("2026-12-29T11:30+09:00")).notes == []
    )


def test_unknown_trading_status_is_refused_on_load(tmp_path):
    folder = shutil.copytree(MARKET_FOLDER, tmp_path / "market")
    path = folder / "trading_status.csv"
    path.write_text(path.read_text().replace(",HALT,", ",PAUSE,"))
    with pytest.raises(ValueError, match="unknown trading status"):
        MarketData.load(folder)


@pytest.mark.parametrize(
    "file, old, new, error",
    [
        ("trading_status.csv", ",DISCLOSURE", ",NEWS", "unknown halt reason"),
        ("securities.csv", ",LIQUIDATION", ",RISKY", "unknown risk flag"),
    ],
)
def test_unknown_codes_are_refused_on_load(tmp_path, file, old, new, error):
    folder = shutil.copytree(MARKET_FOLDER, tmp_path / "market")
    path = folder / file
    path.write_text(path.read_text().replace(old, new))
    with pytest.raises(ValueError, match=error):
        MarketData.load(folder)


def test_foreign_limit_applies_to_buys_only():
    capped = {"symbol": "999910:XKRX", "limit_price": "48200"}
    assert check_order(order(**capped, qty="1200"), MARKET, OPEN).status == "accepted"
    decision = check_order(order(**capped, qty="1201"), MARKET, OPEN)
    assert codes(decision) == {"FOREIGN_LIMIT"}
    assert decision.suggested_order["qty"] == "1200"
    assert check_order(order(**capped, qty="5000", side="sell"), MARKET, OPEN).status == "accepted"


def test_every_buy_with_a_per_investor_limit_is_rejected():
    capped = {"symbol": "999950:XKRX", "limit_price": "38500"}
    decision = check_order(order(**capped, qty="1"), MARKET, OPEN)
    assert codes(decision) == {"PER_INVESTOR_LIMIT"}
    assert decision.suggested_order is None
    assert check_order(order(**capped, side="sell"), MARKET, OPEN).status == "accepted"


def queued(at, **changes):
    decision = check_order(order(**changes), MARKET, datetime.fromisoformat(at))
    assert decision.status == "queued", decision.issues
    return decision.release_at[:16], set(decision.recheck)


def test_order_sent_while_closed_waits_for_the_next_opening_auction():
    all_rules = {"halts", "foreign-limits", "price-limits", "risk-flags"}
    assert queued("2026-12-30T21:00+09:00") == ("2027-01-04T09:30", all_rules)
    # Before the open on the same day, today's price range and risk flags are already known.
    assert queued("2026-12-28T07:00+09:00") == (
        "2026-12-28T08:30",
        {"halts", "foreign-limits"},
    )


def test_after_hours_order_without_the_flag_waits_for_the_next_day():
    assert queued("2026-12-28T17:00+09:00")[0] == "2026-12-29T08:30"
    assert queued("2026-12-28T17:00+09:00", type="market", limit_price=None)[0][:10] == "2026-12-29"
    # With the flag, an order sent between the close and 16:00 goes to today's After-Market.
    assert queued("2026-12-28T15:45+09:00", extended_hours=True)[0] == "2026-12-28T16:00"


def test_queued_order_is_not_judged_by_todays_price_range():
    night = datetime.fromisoformat("2026-12-28T21:00+09:00")
    assert codes(check_order(order(limit_price="239000"), MARKET, OPEN)) == {"PRICE_LIMIT"}
    assert check_order(order(limit_price="239000"), MARKET, night).status == "queued"
    decision = check_order(order(limit_price="239050"), MARKET, night)
    assert codes(decision) == {"TICK_SIZE"}
    assert decision.suggested_order["limit_price"] == "239000"


def test_queued_order_is_checked_against_the_session_it_will_enter():
    night = datetime.fromisoformat("2026-12-28T21:00+09:00")
    assert codes(check_order(order(time_in_force="ioc"), MARKET, night)) == {"TIF_NOT_IN_AUCTION"}


@pytest.mark.parametrize(
    "sent, meant",
    [
        ("5930:XKRX", "005930:XKRX"),
        ("005930", "005930:XKRX"),
        ("660", "000660:XKRX"),
        ("247540:XKRX", "247540:XKOS"),
    ],
)
def test_a_near_miss_symbol_gets_the_right_one(sent, meant):
    decision = check_order(order(symbol=sent, limit_price=None, type="market"), MARKET, OPEN)
    assert codes(decision) == {"SYMBOL_FORMAT"}
    assert decision.suggested_order["symbol"] == meant


def test_unknown_calendar_fails_closed():
    for when in ("2027-06-01T10:00+09:00", "2027-01-29T21:00+09:00"):
        decision = check_order(order(), MARKET, datetime.fromisoformat(when))
        assert codes(decision) == {"CALENDAR_UNKNOWN"}


def test_all_problems_are_reported_and_fixed_together():
    decision = check_order(
        order(qty="1.5", limit_price="250000.5", time_in_force="gtc"), MARKET, OPEN
    )
    assert codes(decision) == {
        "FRACTIONAL_QTY",
        "PRICE_LIMIT",
        "TICK_SIZE",
        "GTC_NOT_SUPPORTED",
    }
    assert decision.suggested_order == order(qty="1", limit_price="238500")


def test_no_suggestion_when_one_problem_has_no_safe_fix():
    halted = order(symbol="999920:XKOS", limit_price="12345")
    assert check_order(halted, MARKET, OPEN).suggested_order is None


@pytest.mark.parametrize("side", ["buy", "sell"])
def test_a_suggested_price_is_valid_and_never_worse_for_the_client(side):
    low, high = price_limits(183_700)
    for won in range(120_000, 250_000, 37):
        price = Decimal(won) + Decimal("0.25")
        fixed = check_order(order(side=side, limit_price=str(price)), MARKET, OPEN).suggested_order
        if fixed is None:
            assert price < low if side == "buy" else price > high
            continue
        new = int(fixed["limit_price"])
        assert low <= new <= high and new % tick_size(new) == 0
        assert new <= price if side == "buy" else new >= price


def test_the_original_order_is_not_changed():
    original = order(limit_price="183750")
    copy = dict(original)
    check_order(original, MARKET, OPEN)
    assert original == copy


def test_every_rule_id_in_the_code_is_documented():
    root = Path(__file__).parents[1]
    code = (root / "src" / "korea_kit" / "orders.py").read_text()
    documented = set(re.findall(r"^\| `([a-z-]+)`", (root / "docs" / "RULES.md").read_text(), re.M))
    for rule in documented - {"settlement", "omnibus"}:
        assert f'"{rule}"' in code
    used = set(
        re.findall(
            r'"(symbols|lots|orders|halts|etfs|sessions|[a-z]+-(?:size|limits|flags))"', code
        )
    )
    assert used == documented - {"settlement", "omnibus"}
