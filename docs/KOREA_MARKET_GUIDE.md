# Korea (`XKRX`, `XKOS`): draft market guide for developers

> **This is a proposal, not Alpaca documentation.** I wrote it from outside Alpaca on December 29, 2026,
> in the style of a market page. Alpaca has not reviewed it, and Korean stocks are not live on Alpaca. Anything marked
> **(proposed)** does not exist today. Sources are in [RULES.md](RULES.md).

This guide is for a developer at one of Alpaca's partners whose app already trades US stocks and who wants to add Korean
ones. It covers only what is different in Korea. For everything else, use Alpaca's [global stocks
guide](https://docs.alpaca.markets/us/docs/global-stocks).

*New to the Korean market? [Korean stocks in five minutes](KOREA_BASICS.md) gives the background in plain words.*

## 1. What breaks in an app built for US stocks

Korean stocks trade on the Korea Exchange (KRX), and its rules differ from those in the US. Five differences matter most:

1. **Prices move in fixed steps.** For a stock that costs between 50,000 and 200,000 KRW, the step is 100 KRW, or about
   7 US cents. The exchange rejects any price in between.
2. **Every stock has a price range for the day.** KRX sets a base price each morning, usually yesterday's close. The
   stock cannot trade more than 30% above or below it on that day.
3. **Trading often stops for a short time.** When a stock's price moves fast, KRX pauses it for two minutes. From
   January to October 2026, this happened about 264 times per trading day across the market.
4. **Some companies limit foreign ownership.** Korean law sets a cap for industries such as telecoms and airlines. If an
   order would take foreign ownership above the cap, the whole order is rejected.
5. **Regulators see each client's trades.** All of Alpaca's clients share one account at a Korean broker. So that
   regulators still know who traded, Alpaca reports each client's trades after every quarter.

## 2. The market at a glance

KRX runs two stock markets. KOSPI is the main one, with large companies such as Samsung Electronics and SK hynix. KOSDAQ
is the second, mainly for smaller companies. They have separate market codes and almost the same rules.

The table shows what your clients could do through Alpaca at launch. Korea itself allows more.

| | KOSPI | KOSDAQ |
|---|---|---|
| Market code | `XKRX` | `XKOS` (proposed) |
| Currency | Korean won (KRW), with no decimals | Same |
| Order types | `limit` at launch. `market` later, except for a few stocks that never take it | Same |
| Time in force | `day` at launch. `ioc` and `fok` later | Same |
| Fractional shares, orders by amount | No | No |
| Extended hours | Not at launch. KRX has an evening session that can follow later | Same |
| Changing an order (replace) | Depends on the Korean broker. Not confirmed | Same |
| Short selling | Not at launch. Korea allows it, but not from an omnibus account, the one account that all clients share | Same |
| Margin (buying with borrowed money) | Not at launch. Alpaca does not offer it for Saudi stocks either | Same |
| Settlement | Two Korean trading days after the trade | Same |

## 3. Turn on Korea for an account

An account can trade a market only after Alpaca has switched it on. For Hong Kong and Saudi Arabia, this is done by adding
`hk_equity` or `ksa_equity` to the account's `enabled_assets`. Korea would work the same way, with three extra answers about
the client.

`PATCH /v1/accounts/{account_id}` **(proposed values)**

```json
{
  "enabled_assets": ["us_equity", "kr_equity"],
  "kr_equity": {
    "investor_type": "INDIVIDUAL",
    "country": "SG",
    "regulator_disclosure_consent": true
  }
}
```

| Field | Why Korea needs it |
|---|---|
| `investor_type` | It must be `INDIVIDUAL`, `CORPORATE` or `FUND`. Korea does not let pension funds and similar investors use a shared account |
| `country` | It goes into the quarterly report |
| `regulator_disclosure_consent` | A Korean regulator may ask who a client is, so the client has to agree to this first. Without the consent, orders are rejected |

That is all a client has to do. There is no form for a Korean authority and no account to open in Korea.

**This is one step fewer than in Saudi Arabia.** There, Alpaca first registers every client with the local depository, which
usually takes up to one business day, and an order sent before that is rejected. Korea had a similar registration for
foreign investors but ended it on December 14, 2023. So a client can trade as soon as the account is switched on.

## 4. The trading day

KRX trades from 09:00 to 15:30 in Seoul, without a lunch break. The day begins and ends with an auction. In an auction,
orders are collected for a while and then all fill together at one price. In between, orders fill one by one, as in the US.

The table shows what happens to a `day` order at each time. An order sent while the market is closed is not lost. Alpaca
keeps it and sends it when the next trading day begins.

| Session | Seoul | New York, winter | `phase` in the clock API (proposed) | Send a `day` order? |
|---|---|---|---|---|
| Opening auction | 08:30-09:00 | 18:30-19:00, day before | `pre` | Yes. It fills at 09:00 at one price |
| Continuous trading | 09:00-15:20 | 19:00-01:20 | `core` | Yes |
| Closing auction | 15:20-15:30 | 01:20-01:30 | `core` | Yes. It fills at 15:30 at one price |
| Break | 15:30-16:00 | 01:30-02:00 | `closed` | Queued for the next day |
| After-Market | 16:00-20:00 | 02:00-06:00 | `post` | Queued for the next day. Not open at launch |
| Closed | 20:00-08:30 | 06:00-18:30 | `closed` | Queued for the next day |

Korea does not use daylight saving time, so the New York times move by one hour when the US clock changes.

Two unusual dates are good tests for your app. KRX is closed on December 31, 2026, and on January 4, 2027, the first trading
day of the year, it opens one hour late, at 10:00.

## 5. Symbols

Korean stocks are identified by a six-character code, not by letters such as AAPL. Write the code together with the market
code: `005930:XKRX` is Samsung Electronics, and `247540:XKOS` is EcoPro BM, a battery materials company on KOSDAQ.

Store the code as text and keep the zeros at the front. If your database stores it as a number, `005930` becomes `5930`, and
the order fails.

## 6. Build an order screen that prevents mistakes

The easiest way to avoid a rejected order is to never let the client enter one. When a client opens the order screen, ask
Alpaca about the stock, and offer only what the answer allows. Alpaca already does a small version of this for Hong Kong,
where it returns `lot_size`, the smallest number of shares. Korea needs more fields. This example shows everything that KRX
accepts. At launch, the lists would hold only `limit` and `day`.

`GET /v2beta1/assets/005930:XKRX` **(proposed fields)**

```json
{
  "symbol": "005930:XKRX",
  "session": "regular",
  "lot_size": 1,
  "fractionable": false,
  "max_order_qty": 544366,
  "order_types": ["limit", "market"],
  "time_in_force": ["day", "ioc", "fok"],
  "price_low": 128600,
  "price_high": 238500,
  "price_steps": [
    { "from_price": 128600, "step": 100 },
    { "from_price": 200000, "step": 500 }
  ],
  "buy": { "allowed": true, "blocked_by": [], "max_qty": null, "needs_confirmation": false },
  "sell": { "allowed": true, "blocked_by": [], "max_qty": null, "needs_confirmation": false }
}
```

| Field | What it means | What to do on your screen |
|---|---|---|
| `lot_size`, `fractionable` | The smallest order is one whole share | Use a share counter that moves by 1 |
| `max_order_qty` | The largest number of shares KRX takes in one order. The Korean broker splits a larger order into several | Nothing for most clients. Tell a client with a very large order that it may fill in parts |
| `order_types` | The order types this stock takes now | Hide "market" when the list has only `limit` |
| `price_low`, `price_high` | Today's price range. Both are `null` when the order would wait until tomorrow, because tomorrow's range does not exist yet | Do not let the client pick a price outside the range |
| `price_steps` | The price step, and the price from which it applies | Make the plus and minus buttons move by 100 KRW, and by 500 KRW from 200,000 KRW |
| `time_in_force` | How long an order may last | Do not offer "until cancelled" |
| `buy.max_qty` | How many shares foreigners may still buy before a legal cap is reached. `null` when the company has no cap | Do not let the client enter more shares than this |
| `buy.blocked_by`, `sell.blocked_by` | Why the stock cannot be bought or sold now, for example because trading is halted | Gray out the button and show the reason |
| `buy.needs_confirmation` | The stock is so risky that the client has to confirm first | Show a warning before the buy. See [risky stocks](#10-risky-stocks) |

Ask again just before the client confirms, because trading can stop at any moment. For the same reason, Alpaca still checks
every order when it arrives.

## 7. Prices

A valid price in Korea passes two tests: it sits on a price step, and it is inside the day's range.

### Price steps

The step is the smallest amount by which a price can move. It grows with the price of the stock.

| Price in KRW | Step |
|---|---|
| Below 2,000 | 1 |
| 2,000 to below 5,000 | 5 |
| 5,000 to below 20,000 | 10 |
| 20,000 to below 50,000 | 50 |
| 50,000 to below 200,000 | 100 |
| 200,000 to below 500,000 | 500 |
| 500,000 and above | 1,000 |

### Daily range

Every morning, KRX publishes a base price for each stock. Usually it is the closing price of the day before. During the day,
the stock can trade only within 30% of that price. The first two stocks below follow this rule. The third is a new stock on
its first trading day, which has a wider range of its own.

| Stock | Base price | Lowest today | Highest today |
|---|---|---|---|
| Samsung Electronics | 183,700 | 128,600 | 238,500 |
| EcoPro BM | 94,300 | 66,100 | 122,500 |
| Sample stock on its first day, offered at 15,000 | 15,000 | 9,000 | 60,000 |

**Read `price_low` and `price_high`, and do not calculate the range yourself.** The simple formula is often wrong, for three
reasons:

- KRX rounds both ends of the range to a valid price step.
- On the first day after an IPO, the range runs from 60% to 400% of the offer price.
- The base price is not always yesterday's close. It changes after a stock split, for example, and after trading in the
  stock was halted for 30 trading days or more.

## 8. Place an order

An order for a Korean stock looks the same as an order for any other non-US stock on Alpaca. This one buys 10 shares of
Samsung Electronics at 183,700 KRW each, or about $137:

`POST /v1/trading/accounts/{account_id}/orders`

```json
{
  "symbol": "005930:XKRX",
  "side": "buy",
  "qty": "10",
  "type": "limit",
  "limit_price": "183700",
  "time_in_force": "day"
}
```

### When an order still arrives wrong

A good screen prevents most mistakes, but not all. The market can change after the client opens the screen, and an AI agent
may send an order without any screen.

Today, Alpaca's order guide shows an error with one code and one message. For Korea, I propose to add two fields:
`problems`, a list of everything that is wrong, and `suggested_order`, an order that would work. The next order shows
why. It has three habits from US trading, a fraction of a share, a price with decimals and good-till-cancelled (`gtc`),
and Korea allows none of them:

```json
{
  "symbol": "005930:XKRX",
  "side": "buy",
  "qty": "1.5",
  "type": "limit",
  "limit_price": "183750.55",
  "time_in_force": "gtc"
}
```

The answer names all three problems at once and suggests a valid order, so the app can fix everything in one step:

```json
{
  "code": 42210000,
  "message": "order has 3 problems",
  "problems": [
    {
      "code": "FRACTIONAL_QTY",
      "field": "qty",
      "message": "KRX trades only whole shares, so 1.5 shares will not work.",
      "fix": { "qty": "1" }
    },
    {
      "code": "GTC_NOT_SUPPORTED",
      "field": "time_in_force",
      "message": "KRX orders end with the session. Use day and send the order again tomorrow.",
      "fix": { "time_in_force": "day" }
    },
    {
      "code": "TICK_SIZE",
      "field": "limit_price",
      "message": "183,750.55 is not a valid price. At this level prices move in steps of 100 KRW.",
      "fix": { "limit_price": "183700" }
    }
  ],
  "suggested_order": {
    "symbol": "005930:XKRX",
    "side": "buy",
    "qty": "1",
    "type": "limit",
    "limit_price": "183700",
    "time_in_force": "day"
  }
}
```

**Show the suggestion to the client before you send it.** It never raises a buy price, lowers a sell price or
increases the size, but it is still a different order.

## 9. When an order waits or cannot be sent

Trading in Korea can stop for different reasons. In some stops, new orders are accepted and simply wait. In others, they are
rejected. A client needs to know which one it is, because a waiting order needs nothing, while a rejected order has to be
sent again.

| What happens | How long | New orders | What to show the client |
|---|---|---|---|
| **Price pause.** One stock moved fast. KRX calls this a volatility interruption (VI) | 2 minutes, plus up to 30 seconds | Accepted. They fill together when the pause ends | "Trading is paused for two minutes. Your order is waiting." |
| **Auction-only stock.** The stock is overheated or hardly trades, so KRX lets it trade only at set times | All day | Accepted. They fill every 30 minutes | "This stock trades every 30 minutes." |
| **Circuit breaker, level 1 or 2.** The whole market fell sharply | 20 minutes, then a 10-minute auction | Rejected for the first 20 minutes | "The whole market has stopped." |
| **Circuit breaker, level 3.** The market kept falling | Rest of the day | Rejected | "The market has closed for today." |
| **Halt.** KRX stopped one stock, for example because of important company news | Minutes to months | Rejected | The reason and the end time that KRX announced |

When a stock is halted, the answer to an order carries the exchange's own reason and the field `resumes_at`, the time when
trading starts again. If `resumes_at` is `null`, KRX has not announced a time yet, so tell the client that and do not guess.
When trading does start again, it begins with a 10-minute auction.

**News late in the day stops a stock until the next day.** A halt for company news usually lasts 30 minutes. But from 14:30,
which is one hour before the close, it lasts until the next trading day. Tell the client that the stock will not trade again
that afternoon.

## 10. Risky stocks

Korean brokers put a warning label next to certain stocks. On Alpaca, the screen belongs to the partner, so the label has to
travel with the order response. These stocks can still be traded, but your app must show the warning. For the two riskiest
labels, the client also has to agree to a buy by sending `risk_confirmed: true`.

| Flag (proposed) | Meaning | Does a buy need `risk_confirmed: true`? |
|---|---|---|
| `FIRST_DAY` | The first trading day after an IPO. The price can move from -40% to +300% of the offer price, not the usual ±30% | Yes |
| `LIQUIDATION` | KRX is about to remove the stock from the market. It trades for seven final days, and the ±30% limit does not apply on any of them | Yes |
| `ADMINISTRATIVE_ISSUE` | The stock is on KRX's watchlist, because the company failed a requirement for staying listed. KRX removes it if the company does not fix the problem in time. See [the main cases](KOREA_BASICS.md#5-stocks-that-carry-a-warning) | No |
| `ATTENTION_ISSUE` | KOSDAQ lists the company as one with weak finances or weak internal controls | No |
| `INVESTMENT_CAUTION`, `INVESTMENT_WARNING`, `INVESTMENT_RISK` | KRX sees unusual trading in the stock, such as a very fast rise. These are levels 1 to 3 of its market alert | No |

Some of these stocks also have stricter order rules:

- **Only limit orders.** A `LIQUIDATION` stock never takes a market order. A `FIRST_DAY` stock takes one only after its first
  price, at 09:00.
- **Full payment first.** A client who buys an `INVESTMENT_WARNING` or `INVESTMENT_RISK` stock has to have the full amount in
  cash before the order leaves.

A sell never needs a confirmation, because a client must always be able to get out. An AI agent must not set
`risk_confirmed` on its own. The person behind it has to agree first.

## 11. Costs, settlement and dividends

- **Fees.** The Korean broker charges a commission on every trade, for buys and for sells. Each broker sets its own
  rate, so the rate for Alpaca depends on the contract between the two companies. It is not known yet. Two smaller costs
  come on top: KRX's own fee, which was 0.0023% of a trade in 2025, and the cost of changing dollars into won. As with
  Alpaca's other global stocks, the final rates would be in your fee schedule, and the buying power for a buy would
  include an estimate.
- **Tax.** Korea taxes every sale of a stock, at 0.20% of the amount in 2026. A client who sells 10 shares at 183,700
  KRW pays 3,674 KRW (about $2.75) in tax. Buys have no such tax.
- **Settlement.** Shares and money change hands two Korean trading days after the trade, one day later than in the US.
  Holidays add to this. A trade on December 29, 2026 settles on January 4, 2027, because the market is closed on
  December 31 and January 1.
- **Dividends.** To receive a dividend, a client has to buy the stock at least two trading days before the record date,
  the day on which the company checks who its shareholders are. The ex-date, the first day on which a buyer no longer
  gets the dividend, is therefore one trading day before the record date. In the US, the two dates are the same day.
- **Tax on dividends.** Korea takes 22% before the dividend is paid out. A tax treaty may give your client a lower rate,
  but an omnibus account gets the full 22% first, and the difference has to be claimed back later. Show the 22% on your
  screen. The [launch plan](../prds/1-korean-stocks.md#the-shared-account-also-costs-clients-some-dividend-tax) has an
  example.

## 12. Error codes

These codes tell your app exactly what is wrong with an order. All of them are proposed, and the [order
checker](../src/korea_kit/orders.py) in this repository already returns each one.

| Code | Meaning | What to do |
|---|---|---|
| `SYMBOL_FORMAT` | The code is not `TICKER:MIC`, or it lost its zeros | Use the suggested symbol |
| `SYMBOL_UNKNOWN` | No stock with this code | Search the asset list again |
| `INVALID_SIDE` | Not `buy` or `sell` | Fix the request |
| `INVALID_QTY` | Not a positive number | Fix the request |
| `FRACTIONAL_QTY` | A fraction of a share | Send whole shares |
| `NOTIONAL_NOT_SUPPORTED` | An order by amount of money | Send a number of shares (`qty`) |
| `TYPE_NOT_SUPPORTED` | Not `market` or `limit` | Use one of the two |
| `PRICE_MISSING` | A limit order without a price | Add `limit_price` |
| `PRICE_NOT_ALLOWED` | A market order with a price | Remove `limit_price` |
| `INVALID_PRICE` | Not a positive number | Fix the request |
| `TICK_SIZE` | The price is between two steps | Show the suggested price |
| `PRICE_LIMIT` | The price is outside today's range | Show the range |
| `GTC_NOT_SUPPORTED` | Good-till-cancelled does not exist. Korean orders end with the day | Use `day` |
| `TIF_NOT_SUPPORTED` | Unknown time in force | Use `day` |
| `TIF_NOT_IN_AUCTION` | `ioc` or `fok` during an auction | Use `day`, or wait |
| `MARKET_ORDER_NOT_ALLOWED` | A market order for a stock in its last days on the market, or for a new stock before its first price | Use a limit order |
| `FOK_TOO_LARGE` | An all-or-nothing order (`fok`) so large that the Korean broker would have to split it | Use `day`, or a smaller size |
| `MARKET_ORDER_AFTER_HOURS` | A market order in KRX's evening session, the After-Market | Use a limit order |
| `NOT_IN_AFTER_MARKET` | The stock does not trade in the evening session | Send it for the next day |
| `HALTED` | Trading in the stock or the whole market has stopped | Show the reason and `resumes_at` |
| `RISK_NOT_CONFIRMED` | A buy of a very risky stock without the client's confirmation | Show the warning and ask the client |
| `FOREIGN_LIMIT` | The order has more shares than foreigners may still buy | Show how many are left |
| `PER_INVESTOR_LIMIT` | The company limits how much each foreign investor may own | Hide the buy button. This stock cannot be bought through a shared account |
| `ETF_NOT_SUPPORTED` | ETFs are not open to shared accounts yet | Hide ETFs |
| `CALENDAR_UNKNOWN` | The tool does not know whether the market is open on that date | Try again later. The tool does not guess |

## 13. Before you go live

- [ ] Stock codes are stored as text, with their zeros.
- [ ] The order screen offers only what Alpaca's answer allows, and shows prices without decimals.
- [ ] The app asks for the rules again just before the client confirms.
- [ ] The client sees every warning and every suggested change before the order is sent.
- [ ] An order that waits shows the reason.
- [ ] You can stop the orders of one client without stopping the others.
- [ ] Each client has an investor type, a country and a consent on file.
- [ ] Each client has one code for the quarterly report, and it never changes.
- [ ] You tested an order sent while the market is closed, a halted stock, a two-minute price pause and a day that opens at
      10:00.

## 14. Questions partners will ask

**Can our clients buy fractional shares?** No. KRX trades only whole shares.

**Can an order stay open until it fills?** Not at the exchange, because every Korean order ends with the day. Your app can
keep the client's wish and send a new `day` order each morning. If it does, tell the client.

**Can clients vote, or take part when a company offers new shares?** Not at launch. Alpaca offers both for US stocks, but
not yet for its global stocks. The limit does not come from Korea, whose rules allow both through an omnibus account. In a
rights offering, current shareholders may buy new shares. A client who cannot take part ends up with a smaller share of
the company, so warn clients early.

**What does the Korean broker see?** It sees one account and all its trades. Once a quarter it also learns which client made
each trade, but only as a code. A regulator can ask for the name behind the code.

**Can our clients trade with a bot or an AI agent?** Korean rules allow it, but tell Alpaca before they start. When a
system sends orders with no person involved, the Korean broker has to report the account to KRX. There is also a risk
for others. All clients share one account, so one broken bot could stop everyone's orders. The [launch
plan](../prds/1-korean-stocks.md#one-account-shared-trouble) explains why.

**Can we undo a trade that a client made by mistake?** No. KRX helps only with very large mistakes, where the loss is 10
billion KRW (about $7.5 million) or more. Even then the trade stands, and KRX only changes its price. A mistaken buy is
moved to 10% above the price just before the mistake, and a mistaken sale to 10% below it. The client still takes that
part of the loss. The Korean broker has to ask within 30 minutes, and KRX may refuse.

**Can hedge funds sell short?** Not through this shared account. They would need an account of their own. See the [launch
plan](../prds/1-korean-stocks.md#who-can-use-it-at-launch).
