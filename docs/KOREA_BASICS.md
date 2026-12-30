# Korean stocks in five minutes

This page is for a reader who knows how US brokerage works but has never dealt with Korea. The other pages in this
repository use the ideas and words explained here, so it is a good place to start. On all of them, "foreign" means from
outside Korea, so a US investor counts as a foreign investor.

Prices are in Korean won (KRW). On December 28, 2026, one US dollar was worth about 1,340 KRW, so 1,000 KRW is about
75 US cents. All dollar figures here use that rate. Sources are in [RULES.md](RULES.md#used-in-the-basics-page).

## 1. Who is who

One company, the Korea Exchange (KRX), runs Korea's stock markets and its derivatives market. The names below come up
again and again.

| Name | What it is | Closest match in the US |
|---|---|---|
| **KRX** | The Korea Exchange. It runs the markets, sets the trading rules and watches for unfair trading | NYSE, Nasdaq and Cboe in one company |
| **KOSPI** | KRX's main stock market, with large companies such as Samsung Electronics and SK hynix. The market's index has the same name | NYSE, and the S&P 500 for the index |
| **KOSDAQ** | KRX's second stock market, mainly for small, medium-sized and venture companies | Nasdaq's smaller companies |
| **KOSPI 200** | An index of 200 large KOSPI companies. Futures and options trade on it | S&P 500 and its options |
| **Nextrade** | A newer trading venue for the same stocks, separate from KRX | An alternative trading system (ATS) |
| **Korean broker** | A securities firm that is a member of KRX. Only members can send orders to the exchange | An exchange member |
| **FSC and FSS** | The two financial regulators. The FSC writes the rules. The FSS inspects firms and receives their reports | SEC |
| **KOFIA** | The industry association of securities firms, which publishes guidelines for them | FINRA, in part |
| **KSD** | The Korea Securities Depository, which holds securities centrally | DTC |

## 2. How an order from abroad reaches the exchange

Suppose that Mia, who lives in Singapore, wants to buy 10 shares of Samsung Electronics in an app that runs on Alpaca.
Alpaca is not a member of KRX, so it cannot send her order there itself. The order has to pass through a Korean broker:

```mermaid
flowchart LR
    M[Mia] --> P[Partner's app] --> A[Alpaca] --> B[Korean broker] --> K[KRX]
```

Normally, Mia would also need an account in her own name at that Korean broker. An **omnibus account** removes this
step. The Korean broker opens one account in Alpaca's name, and the trades of all Alpaca's clients outside Korea go
through it. Alpaca keeps its own list of which shares belong to whom.

Alpaca already knows this idea from OmniSub, its omnibus account for US stocks. The difference is that in Korea the
shared account sits at another company, in another country. Three things follow from that, and most of this repository
is about them:

1. **The Korean broker does not know who Mia is.** Korean regulators still want to know, so Alpaca has to report every
   client's trades after each quarter.
2. **Two companies keep records of the same trades.** If the records differ, someone has to find out why.
3. **Korean rules apply to the shared account.** If one client causes a problem, the other clients in the account may
   feel it too.

## 3. How prices work

A US limit order can use almost any price in whole cents. A Korean order has to pass two more tests, and both start
from the **base price**. This is the reference price that KRX sets for each stock every morning, usually yesterday's
closing price.

Take Samsung Electronics on December 28, 2026. Its base price was 183,700 KRW, or about $137.

- **The daily range.** On that day, the stock could not trade more than 30% above or below its base price. So the lowest
  possible price was 128,600 KRW and the highest was 238,500 KRW, after rounding to valid price steps. An order outside
  this range is rejected. The US has no fixed limit for the day. Its price bands move with the last five minutes of
  trading.
- **The price step.** Prices move in fixed steps, and the step grows with the price. From 50,000 to 200,000 KRW, the
  step is 100 KRW, or about 7 cents. From 200,000 KRW it is 500 KRW. So 183,700 and 183,800 are valid prices, but
  183,750 is not. This is the same idea as the one-cent tick in the US, with a tick that depends on the price.

Two more habits from US trading do not work in Korea. Shares cannot be split into fractions, and an order always ends
with the day, so there is no good-till-cancelled order.

## 4. When trading stops, and why

Korea interrupts trading often. There are three kinds of stop, from the shortest to the widest:

| What stops | Why | What happens to orders | Closest match in the US |
|---|---|---|---|
| **One stock, for two minutes.** The official name is a volatility interruption (VI) | Its price moved fast, for example 3% from the last trade for a large stock | New orders are accepted. They wait and then fill together at one price | A five-minute LULD pause |
| **One stock, for minutes or months.** This is a halt | The company published important news, or KRX is reviewing whether the stock should stay listed | New orders are rejected | A trading halt |
| **A whole market, for 20 minutes or the rest of the day.** This is a circuit breaker | The market's index fell 8% or more from yesterday's close | New orders are rejected | A market-wide circuit breaker |

The first kind is common. From January to October 2026, it happened about 264 times per trading day across the market.
Clients who see their order wait will ask why, so an app needs to know which kind of stop it is.

You may also read about a "sidecar." It does not stop trading. It only holds program trades, such as an order for 15 or
more KOSPI stocks at once, for five minutes. Orders for a single stock go through as usual.

**Auctions are part of every trading day.** In an auction, orders are collected for some time and then all fill at one price.
Korea uses one at the open, at the close, and when trading starts again after a stop. Times are in Seoul:

| Auction | Orders are collected | They fill together at |
|---|---|---|
| **At the open** | 08:30 to 09:00 (30 minutes) | 09:00 |
| **At the close** | 15:20 to 15:30 (10 minutes) | 15:30 |
| **In a two-minute pause (VI)** | During the pause itself (2 minutes) | The end of the pause |
| **After a halt or a circuit breaker** | For 10 minutes, once the stop is over. If a circuit breaker stops the market from 11:00 to 11:20, orders are collected from 11:20 to 11:30 | The end of the 10 minutes, 11:30 in this example |

Each auction can run up to 30 seconds longer, because KRX ends it at a random moment.

## 5. Stocks that carry a warning

Korean brokers show a label next to stocks that need extra care. An app outside Korea has to show the same warnings, or
its clients will not know.

| Label | What it tells the investor |
|---|---|
| **Watchlist** (official name: administrative issue) | The company failed one of the requirements for staying listed. If it does not fix the problem in time, KRX removes the stock. The table below shows the main cases |
| **Market alert,** levels 1 to 3 | KRX sees something unusual in the trading, often a very fast rise. At levels 2 and 3, a buyer has to pay in full before the order |
| **Liquidation trading** | KRX has decided to remove the stock. Shareholders get seven final trading days to sell. The usual ±30% limit on the day's price does not apply on any of the seven days, so the price can fall or rise by any amount. Orders fill together every 30 minutes, not one by one |
| **First day after an IPO** | The price can move between 60% and 400% of the offer price, which is -40% to +300%. This is much wider than the usual ±30% |

**When does a stock on the watchlist get removed?** It depends on why the stock is on the list. These are common cases:

| Why it is on the watchlist | When KRX removes it |
|---|---|
| The annual report is late | It is still missing 10 days after the deadline |
| Losses have used up half or more of the company's paid-in capital | All of it is gone at the end of a business year |
| The company's market value stayed below 30 billion KRW (about $22 million) for 30 trading days in a row. On KOSDAQ, the line is 20 billion KRW (about $15 million) | In the next 90 trading days, the value does not get back to the line and stay there for 45 trading days in a row |
| The share price stayed below 1,000 KRW (about 75 cents) for 30 trading days in a row | The same test, with the 1,000 KRW price |

The two market value lines go up to 50 billion and 30 billion KRW in July 2027. Some problems lead to removal without a
waiting period, for example when the auditor refuses to give an opinion on the company's accounts. In other cases, KRX
first reviews whether the company should stay listed.

## 6. What is special for foreign investors

Foreign investors own about a third of the Korean stock market. They no longer register with a Korean regulator, but a
few rules apply only to them.

- **Some companies have a cap on foreign ownership.** Korean law sets it for industries such as power, telecoms and
  airlines. For example, all foreigners together may own up to 49% of the phone company KT. When a cap is full,
  foreigners can buy only after other foreigners sell.
- **A few companies also have a limit for each investor.** At KEPCO, the national power company, one investor may own up to 3%.
  A Korean broker cannot check this for each person inside an omnibus account, so it has to reject every buy of such a
  stock from that account.
- **An omnibus account has its own limits.** It does not allow short sales, and pension funds and similar investors may not
  use it.

## 7. Money, settlement and time

- **Settlement takes two trading days.** US stocks settle after one.
- **Payment is in won,** so someone has to change each client's dollars into won before settlement.
- **A sale is taxed.** In 2026 the tax is 0.20% of the amount sold. A buy has no such tax.
- **A dividend is taxed before it is paid.** For foreign investors, the rate is 22%, or less under a tax treaty. In an
  omnibus account, the full 22% is taken first, and the difference has to be claimed back.
- **The Korean day is the American evening and night.** Regular trading runs from 09:00 to 15:30 in Seoul. In the US, it
  starts on the day before, so Monday's trading in Seoul begins on Sunday. Korea does not use daylight saving time, so
  the US hours depend on the season:

| | New York | California |
|---|---|---|
| **Winter** (November to March) | 19:00 to 01:30 | 16:00 to 22:30 |
| **Summer** (March to November) | 20:00 to 02:30 | 17:00 to 23:30 |

## 8. Other words in these pages

| Word | Meaning |
|---|---|
| **After-Market** | KRX's evening session, 16:00 to 20:00 in Seoul, open since September 2026 |
| **Algorithmic trading** | In KRX's rules, trading where a system decides on and sends orders with no person involved. The Korean broker must report the account that does it |
| **Corporate action** | An event that changes a holding, such as a dividend, a stock split or a rights offering |
| **Eugene and Daishin** | The Korean groups that signed first agreements with Alpaca in 2026. Eugene has a stock broker (Eugene Investment & Securities) and a futures broker (Eugene Investment & Futures). Dunamu, which runs the crypto exchange Upbit, signed one in December, about US stocks |
| **Mini** | A smaller KOSPI 200 contract, one fifth of the standard size |
| **Omnibus account** | One account in a broker's name that holds the trades of many clients. See [part 2](#2-how-an-order-from-abroad-reaches-the-exchange) |
| **Partner** | A broker or an app that uses Alpaca. Its own customers are called **clients** here |
| **Settlement** | The moment when shares and money change hands |
