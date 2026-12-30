from datetime import date, datetime

import pytest

from korea_kit.market import (
    KST,
    CalendarError,
    Session,
    first_day_limits,
    max_order_qty,
    next_order_window,
    price_limits,
    round_to_tick,
    session_at,
    settlement_date,
    tick_size,
)


@pytest.mark.parametrize(
    "price, tick",
    [
        (1, 1),
        (1_999, 1),
        (2_000, 5),
        (4_999, 5),
        (5_000, 10),
        (19_999, 10),
        (20_000, 50),
        (49_999, 50),
        (50_000, 100),
        (199_999, 100),
        (200_000, 500),
        (499_999, 500),
        (500_000, 1_000),
        (1_178_000, 1_000),
    ],
)
def test_tick_size_at_band_edges(price, tick):
    assert tick_size(price) == tick


@pytest.mark.parametrize(
    "base, shares, most",
    [
        (100_000, 100_000_000, 1_000_000),  # 10 trillion KRW: 100 billion KRW worth
        (183_700, 5_846_278_608, 544_366),  # rounded up
        (99_900, 100_000_000, 1_000_000),  # just below 10 trillion: 1% of the shares
        (10_000, 10_000_000, 100_000),  # 100 billion: 1% of the shares
        (9_990, 10_000_000, 100_101),  # just below 100 billion: 1 billion KRW worth, rounded up
        (2_000, 10_000_000, 500_000),  # 20 billion: 1 billion KRW worth
        (1_999, 10_000_001, 500_001),  # below 20 billion: 5% of the shares, rounded up
    ],
)
def test_largest_order_at_band_edges(base, shares, most):
    assert max_order_qty(base, shares) == most


def test_price_limits_match_the_krx_example():
    # Worked example on KRX's own page: base 9,980 -> 6,990 to 12,970.
    assert price_limits(9_980) == (6_990, 12_970)


def test_upper_limit_uses_the_tick_of_its_own_band():
    # 183,700 + 55,100 = 238,800, which is above 200,000 where the tick is 500.
    assert price_limits(183_700) == (128_600, 238_500)


def test_price_limits_stay_within_30_percent_and_on_tick():
    price = 100
    while price < 1_500_000:
        low, high = price_limits(price)
        assert price * 7 <= low * 10 and high * 10 <= price * 13
        assert low % tick_size(low) == 0 and high % tick_size(high) == 0
        price += tick_size(price)


def test_first_day_range_is_60_to_400_percent_of_the_offer_price():
    assert first_day_limits(15_000) == (9_000, 60_000)
    # 60% of 12,345 is 7,407 and 400% is 49,380. Both are cut to a valid price inside the range.
    assert first_day_limits(12_345) == (7_410, 49_350)


def test_rounding_leaves_a_valid_price_alone():
    assert round_to_tick(183_700, up=True) == round_to_tick(183_700, up=False) == 183_700


def test_rounding_up_across_a_band_gives_a_valid_price():
    assert round_to_tick(199_950, up=True) == 200_000


def at(text):
    return datetime.fromisoformat(text).replace(tzinfo=KST)


@pytest.mark.parametrize(
    "when, session",
    [
        ("2026-12-28T08:29", Session.CLOSED),
        ("2026-12-28T08:30", Session.OPENING_AUCTION),
        ("2026-12-28T09:00", Session.REGULAR),
        ("2026-12-28T15:20", Session.CLOSING_AUCTION),
        ("2026-12-28T15:30", Session.BREAK),
        ("2026-12-28T16:00", Session.AFTER_MARKET),
        ("2026-12-28T20:00", Session.CLOSED),
        ("2026-12-27T10:00", Session.CLOSED),  # Sunday
        ("2026-12-31T10:00", Session.CLOSED),  # year-end closure
        ("2026-09-11T17:00", Session.CLOSED),  # before the After-Market existed
        ("2026-09-14T17:00", Session.AFTER_MARKET),  # its first day
        ("2026-11-19T09:15", Session.CLOSED),  # exam day opens at 10:00
        ("2026-11-19T16:00", Session.REGULAR),
        ("2027-01-04T09:15", Session.CLOSED),  # first day of the year opens at 10:00
        ("2027-01-04T10:00", Session.REGULAR),
        ("2027-01-04T15:25", Session.CLOSING_AUCTION),
        ("2027-01-05T09:15", Session.REGULAR),
    ],
)
def test_sessions(when, session):
    assert session_at(at(when)) is session


def test_session_converts_from_california_time():
    # Sunday 17:30 in California is Monday 10:30 in Seoul.
    assert session_at(datetime.fromisoformat("2026-12-27T17:30-08:00")) is Session.REGULAR


def test_session_refuses_a_time_without_a_zone():
    with pytest.raises(ValueError):
        session_at(datetime(2026, 12, 28, 10))


def test_next_window_skips_the_new_year_break():
    assert next_order_window(at("2026-12-30T21:00")) == (
        Session.OPENING_AUCTION,
        at("2027-01-04T09:30"),
    )


@pytest.mark.parametrize(
    "traded, settles",
    [
        ("2026-12-14", "2026-12-16"),
        ("2026-12-24", "2026-12-29"),  # Christmas and a weekend in between
        ("2026-12-28", "2026-12-30"),
        ("2026-12-29", "2027-01-04"),  # Dec 31 and Jan 1 do not count
        ("2026-12-30", "2027-01-05"),
    ],
)
def test_settlement_counts_korean_trading_days(traded, settles):
    assert settlement_date(date.fromisoformat(traded)) == date.fromisoformat(settles)


def test_calendar_does_not_guess_beyond_its_range():
    with pytest.raises(CalendarError):
        session_at(at("2027-03-02T10:00"))
