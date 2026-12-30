# korea-launch-kit

**A launch plan for Korean stocks on a global brokerage platform, with two working tools behind it.** Alpaca is the worked
example, because it [plans to add Korean stocks](https://alpaca.markets/blog/alpaca-launches-uk-stocks-and-ucits-etfs/) in
the coming months. I am a Stanford MBA student with more than eight years of experience in Korea's capital markets.

## The plan in one minute

- **How to get in:** through a Korean broker, with one omnibus account. That is one account in Alpaca's name, shared by
  all its clients outside Korea. Alpaca needs no Korean license, and clients stay in the app they already use.
- **Where to start:** one partner, limit orders that last one day, and regular hours only. The stocks can include small
  companies from the first day. Webull, another broker, needed about a year from its first agreement with a Korean
  broker to its launch. Alpaca signed its first Korean agreements in July 2026, so the same pace would mean around July
  2027.
- **What to build:** the [order rules](prds/2-order-rules.md) and the [reports on clients'
  trades](prds/3-client-reports.md). Every partner needs the first. The second needs the records of every partner's
  clients, and these come together only at Alpaca. Custody and price data can be bought.
- **What is easy to miss:** the account is shared, and so is the trouble. As I read the Korean rules, one client who
  does not pay for a trade, or whose algorithm goes wrong, can slow or stop [everyone else in the
  account](prds/1-korean-stocks.md#one-account-shared-trouble).
- **What it could earn:** from $160,000 to $3.2 million a year in trading fees, if Alpaca's clients trade 1% to 10% as
  much as those of Interactive Brokers, a US broker that has offered Korean stocks since May 2026. This is a [rough
  estimate](prds/1-korean-stocks.md#what-it-could-earn) from public numbers.
- **What I do not know:** which partners should go first, and how much their clients would trade. I would [ask
  them](prds/1-korean-stocks.md#what-i-do-not-know-yet) while the build is under way.

The [full plan](prds/1-korean-stocks.md) takes about 15 minutes to read.

## The two tools

The Korea Exchange (KRX) has rules that an app built for US stocks does not know. A stock can move only ±30% a day,
prices move in fixed steps, and some companies limit how much foreigners may own. The Korean government also wants a
report on what each foreign client traded. Each tool handles one side of this:

1. **The order checker** ([PRD](prds/2-order-rules.md)) works before and during an order. First it tells a partner's app
   which prices, sizes and order types work for a Korean stock, so that the client can enter only those. Then it checks
   every order that arrives. If something is wrong, it says what, and what would work instead.
2. **The omnibus reconciler** ([PRD](prds/3-client-reports.md)) works after the trade. It compares Alpaca's client
   records with the trades in the shared account, finds the trade behind any difference, and drafts the report that
   Korea requires every quarter.

A PRD, a product requirements document, says what to build, for whom and why.

![Three panels. First, the rules Alpaca would send for Samsung Electronics. Second, a partner's order screen that
offers only valid prices and sizes. Third, the same screen when the whole market stops, with the reason and the
time when orders open again.](docs/img/order-screens.png)

*Alpaca offers stocks listed outside the US through other brokers and apps, called partners, and each partner designs its own
screen. So the first panel is what this project adds. The other two are a sketch of what a partner could build with it.*

## Try it

```sh
git clone https://github.com/clee867/korea-launch-kit
cd korea-launch-kit
./demo.sh
```

Needs Python 3.9 or later. The demo needs no installation, no keys and no network. On Windows, use `set PYTHONPATH=src` and
then `python -m korea_kit demo`.

## What to read

**If you do not know the Korean market, start with [Korean stocks in five minutes](docs/KOREA_BASICS.md).** It explains the
exchange, the shared account and the rules in plain words, and compares each with the US. The other pages build on it.

| If you have | Read |
|---|---|
| 3 minutes | [One partner adds Samsung Electronics](prds/2-order-rules.md#example-one-partner-adds-samsung-electronics), the story behind the picture above |
| 15 minutes | The [launch plan for Korean stocks](prds/1-korean-stocks.md): why, for whom, what it could earn, what to build or buy, and in what order |
| An app to connect | The [draft guide for developers](docs/KOREA_MARKET_GUIDE.md), written as Alpaca's own page on Korea could look |

**Korean stocks are only one part of the picture.** Since July 2026, Alpaca has announced first agreements with four
Korean companies. They also cover [Korean index options for foreigners](prds/5-kospi-200-options.md) and [US stocks for
Koreans](prds/4-us-stocks-for-korea.md). Each has a PRD here, but no code. The [Korea plan](docs/KOREA_PLAN.md) puts all three
side by side.

Every fact has a source in [docs/RULES.md](docs/RULES.md). Each PRD also says what I have not confirmed and how I would
check it.

## How it works

The picture follows an order from left to right. The order checker sits between the partner's app and the Korean broker, and
the reconciler compares the records after the trade. The Korean broker is simulated, so no real order leaves this repository.

```mermaid
flowchart LR
    R[Rules for one stock] -->|before the order| P[Partner's order screen]
    P --> B{Order checker}
    G2[AI agent, no screen] --> B
    B -->|rejected| C[Every problem, plus a safe fix]
    B -->|market closed| D[Queued, with rules to check again at the open]
    B -->|accepted| E[Korean broker, simulated]
    E --> F[One omnibus account]
    F --> G{Reconciler}
    H[Client records] --> G
    G -->|gap| I[The trade behind it]
    G -->|no gap| J[Quarterly client report]
```

## What the tools say

The two Korean examples are real output from the demo. Codes such as `005930:XKRX` are how Korean stocks are named: six
characters for the company, and `XKRX` for Korea's main stock market.

**When an order arrives wrong.** An AI agent that learned from US stocks sends an order with three habits that do not
work in Korea: a fraction of a share, a price with decimals, and good-till-cancelled. The tool names all three problems
at once and suggests an order that would work. 1,000 Korean won (KRW) is about 75 US cents.

```
buy 1.5 005930:XKRX @ 183750.55 gtc  [regular]
REJECTED
  FRACTIONAL_QTY: KRX trades only whole shares, so 1.5 shares will not work.
  GTC_NOT_SUPPORTED: KRX orders end with the session. Use day and send the order again tomorrow.
  TICK_SIZE: 183,750.55 is not a valid price. At this level prices move in steps of 100 KRW.
SUGGESTED FIX  qty=1, limit_price=183700, time_in_force=day
```

**For comparison, this is how Alpaca answers a US order today.** On December 29, 2026, I sent an order with two mistakes to
an Alpaca paper account, which uses no real money. Alpaca named one mistake at a time, so the order needed three tries:

```
buy 1.5 AAPL @ 150.001 gtc   REJECTED  invalid limit_price 150.001. sub-penny increment does not fulfill ...
buy 1.5 AAPL @ 150.00  gtc   REJECTED  fractional orders must be DAY orders
buy 1.5 AAPL @ 150.00  day   ACCEPTED
```

The PRD shows [the full test and what it means for Korea](prds/2-order-rules.md#what-alpaca-answers-today).

**At the end of the quarter.** The tool compares two lists: the shares that Alpaca's records say its clients own, and
the shares that the Korean broker holds in the shared account. Here they differ by 3 shares of SK hynix, a chip maker
with the code `000660`. The tool finds the trade behind the difference and holds back the report until someone has
assigned those shares to a client. All of these trades are made up.

```
Holdings on 2026-12-31 (settled shares)
symbol          clients   broker    gap  not settled
000660:XKRX          13       16      3            0
005930:XKRX         310      310      0           25
247540:XKOS         100      100      0           40
Not settled: traded this quarter, settles in the next. This is timing, not a gap.
OPEN ITEM  2026-12-16 000660:XKRX buy: clients 5, omnibus 8
           traded in the omnibus account but not assigned to a client
REPORT ON HOLD  Fix the open items first.
```

Such a gap can appear because two companies write down the same trade. For example, the Korean broker fills an order for 3
shares, but the confirmation never reaches Alpaca. The shares are then in the account, and no client is listed as their
owner.

You can see this in the sample files. For December 16, the [client
records](data/2026-q4-first-run/client_trades.csv) show a buy of 5 shares of SK hynix (`T-1204`), and the [trades in the
shared account](data/2026-q4-first-run/omnibus_trades.csv) show 8 (`K-007`). The [corrected client
records](data/2026-q4-corrected/client_trades.csv) add the missing trade of 3 shares (`T-1205`), and then the report comes
out.

The 25 and 40 shares in the last column are not a problem. They were traded on December 29 and 30. In Korea, shares
arrive two trading days after the trade, and the market is closed on December 31 and January 1. So these shares arrive
in January.

## Six decisions worth a look

- **Prevent first, then check.** The tool that tells an app what works and the tool that checks an order use the same
  code, so they give the same answer. A test checks this for every sample stock.
- **Show every problem at once.** An app or an AI agent can then fix an order in one try instead of several.
- **A suggestion never hurts the client.** It never raises the price of a buy, lowers the price of a sell or increases
  the number of shares. If only a worse price would work, the tool shows the valid range and lets the client decide.
- **An order that waits overnight is checked again.** KRX sets a new price range for every stock each morning, so a
  price that is valid today may not be valid tomorrow. The tool lists what has to be checked again when the market
  opens.
- **A risky stock can still be traded, but with a warning.** For the two riskiest kinds, a warning is not enough: a
  stock on its first trading day, and a stock in its last days on the market. Before buying one, the client has to
  agree, for example by ticking "I understand the risk" in the app. The app then adds this answer to the order as
  `risk_confirmed: true`. Without it, the tool rejects the order. The tool never adds it for an AI agent, because a
  person has to agree.
- **No report while something is unexplained.** The tool also refuses client files that contain a real name or a
  passport number, and clients who may not use the shared account, such as pension funds.

## Commands

```sh
export PYTHONPATH=src

# Which orders work for this stock right now? Prints JSON.
python3 -m korea_kit rules 005930:XKRX --at 2026-12-28T10:30+09:00

# Check a Korean order. Prints JSON. Exit code 1 means rejected.
python3 -m korea_kit check examples/korea-order.json --at 2026-12-28T10:30+09:00

# One command, two markets: a US order goes to Alpaca paper trading, a Korean order is simulated.
export APCA_API_KEY_ID=... APCA_API_SECRET_KEY=...   # free paper keys
python3 -m korea_kit submit examples/us-order.json

# Repeat the test of how Alpaca answers wrong US orders. It cancels every order that is accepted.
python3 examples/paper_test.py

# Compare the records for one quarter and draft the report.
python3 -m korea_kit reconcile data/2026-q4-corrected --quarter 2026-Q4
```

Tests: `pip install -e ".[dev]" && pytest`

## Limits

- **No real orders in Korea.** Korean orders are simulated, and nothing is sent to KRX or to a Korean broker. US orders
  go only to Alpaca's paper trading, which uses no real money. I tested this with an Alpaca paper account on December
  29, 2026.
- **No live data.** Trading stops and warning labels come from sample files, and the calendar ends on January 29, 2027.
  After that date, the tool rejects orders instead of guessing.
- **No partner interviews.** The PRDs say which parts are my guess and how to test them.
- **Not covered yet:** exchange-traded funds, dividends, fees, tax, sidecars (five-minute holds on program trades),
  Nextrade (a second trading venue for Korean stocks), and stocks whose starting price is set by the opening auction of
  the same day.
- **Not checked by the tools:** short sales, because the order checker does not know which shares a client owns. The
  report also still needs official codes for each client's country and investor type.
- **My proposals, not Alpaca features:** `risk_confirmed`, and the answer that carries the price range, the price steps
  and the limits for buying and selling. Alpaca already says whether a stock can be bought in fractions
  (`fractionable`), and for stocks listed outside the US also the smallest number of shares (`lot_size`). It sends a
  price step only for crypto.

## Data

Clients, trades, trading stops and all companies with "Sample" in their name are made up. Base prices for Samsung
Electronics, SK hynix and EcoPro BM are their December 24, 2026 closing prices from
[news coverage](https://www.mt.co.kr/article/2026122415492329188). Their share counts are from
[AlphaSquare](https://alphasquare.co.kr/home/stock-summary?code=005930), December 2026. There is no KRX data
feed in this repository.

## About this project

This project uses public rules only and is not connected to KRX. I built it with Claude: I set the scope and checked the
rules, and Claude wrote most of the code.

This is a demo, not legal or investment advice. MIT license.
