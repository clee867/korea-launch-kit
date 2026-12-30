# 2. PRD: Order rules for Korean stocks

Draft, December 29, 2026. Part of the [launch plan for Korean stocks](1-korean-stocks.md).

*New to the Korean market? [Korean stocks in five minutes](../docs/KOREA_BASICS.md) explains the terms used here.*

**Code:** `python3 -m korea_kit rules` and `check`, in [rules.py](../src/korea_kit/rules.py) and
[orders.py](../src/korea_kit/orders.py). [Try it](../README.md#try-it).

## Summary

Alpaca does not have one order screen for everyone. Each partner designs its own, and most of those screens were built
for US stocks. Such a screen will produce wrong orders for Korean stocks, because it lets a client enter things that are
normal in the US but not allowed in Korea:

- any price in whole cents, although Korean prices move in fixed steps such as 100 KRW (about 7 US cents)
- a price far from yesterday's, although a Korean stock can move only 30% up or down in a day
- more shares than foreigners may still buy, although Korean law limits foreign ownership of some companies

This PRD proposes that Alpaca help its partners at two moments:

1. **Before the order, Alpaca sends the rules.** The partner's app asks about one stock and gets one answer: which
   prices, sizes and order types work for it today. The app can then offer only those.
2. **When the order arrives, Alpaca checks it.** Something may have changed since the client opened the screen. If the
   order can no longer work, Alpaca says what is wrong and what would work instead.

## Example: one partner adds Samsung Electronics

*The partner is an example. The numbers are real output from the tools in this repository, on sample data.*

A broker app in Singapore already offers US stocks through Alpaca. Now it wants to add Samsung Electronics.

**Without this PRD,** the app's developer has to study the Korean rules and write them into the app. Every other partner has
to do the same. If one of them gets a rule wrong, its clients see "order rejected," and nobody at the partner can tell them
why.

**With this PRD,** the app simply asks Alpaca. It asks every morning, because KRX, the Korean exchange, sets a new price
range for every trading day. It asks again when a client opens the order screen. For Samsung Electronics, the answer is:

| Rule | Answer |
|---|---|
| Shares | Whole shares only, from 1 |
| Price today | From 128,600 to 238,500 KRW. This is 30% below and above the base price of 183,700 KRW, rounded to valid price steps. KRX sets the base price every morning, usually at yesterday's close |
| Price step | 100 KRW, or 500 KRW once the price reaches 200,000 KRW |
| Order type | Limit or market. The launch plan starts with limit orders only |
| How long an order lasts | Until the end of the day |

The app's screen then lets the client enter only these values, so most clients never see an error.

**The check matters when the market suddenly changes.** Suppose that at 11:00, KOSPI, the main Korean stock index, has
been at least 8% below yesterday's close for one minute. The exchange then stops the whole market for 20 minutes. This
stop is called a circuit breaker. A client who opened the order screen at 10:58 does not know about it and presses Buy
at 11:05.

Alpaca does not send this order, because the exchange would refuse it. Instead, it tells the app what happened and when
orders are accepted again. The app can then show: "The whole market has stopped. Orders open again at 11:20."

![Three panels. First, the rules Alpaca sends for Samsung Electronics. Second, a partner's order screen that offers
only valid prices and sizes. Third, the same screen when the whole market stops, with the reason and the time
when orders open again.](../docs/img/order-screens.png)

*The first panel is Alpaca's part. The other two are a sketch of what a partner could build with it.*

## What Alpaca already does in other markets

Alpaca has solved parts of this problem before, so the first question is what can be used again. The table compares the four
rules that most often break an order.

| Rule | US | Hong Kong | Korea |
|---|---|---|---|
| Smallest number of shares | Less than one share is possible | Differs by stock. Alpaca sends the number as `lot_size` | 1 share |
| Price step | One cent for a price of $1 or more. Alpaca's guide says how many decimals a price may have | Differs by price. **Alpaca's guide does not mention it** | Differs by price |
| How far a price can move in a day | No fixed limit. A price band follows the last five minutes of trading | No fixed limit | 30% up or down from a base price that is set every morning |
| Limits on foreign ownership | Not in Alpaca's guide | Not in Alpaca's guide | On some stocks |

Four things follow from this comparison:

- **Alpaca already sends price steps, but only for crypto.** Its data for each coin has a field called
  `price_increment`, the smallest amount by which the price can move. I found no such field for stocks. Korean stocks
  need the same idea, with a step that changes with the price.
- **Alpaca already sends price bands, but only for US stocks.** Its live US data shows how high and how low each stock
  can trade at the moment. Its live data for other markets does not, so a partner would have to find Korea's daily range
  somewhere else.
- **Some wrong orders are caught only at the exchange today.** Alpaca's guide for Saudi Arabia says that orders marked
  `gtc` or `opg` "are accepted and then rejected by the venue." A check before sending would catch them earlier.
- **Two markets can show whether partners really need this.** Hong Kong has price steps too, and Saudi Arabia, which
  Alpaca also plans to add, limits most stocks to a 10% move a day. If few orders are rejected there for these reasons,
  Korea may not need this data at launch. [The last section](#what-i-do-not-know-yet) says how I would check.

## What Alpaca answers today

On December 29, 2026, I sent orders for Apple to an Alpaca paper account, which uses no real money. Apple traded near $343.
Anyone can repeat the test with [examples/paper_test.py](../examples/paper_test.py).

| I sent | Alpaca answered |
|---|---|
| 1 share at $150.00, for today (`day`) | Accepted |
| 1 share at $1.00, `day` | Accepted |
| 1 share at $150.001, `day` | Rejected, code 42210000: "invalid limit_price 150.001. sub-penny increment does not fulfill minimum pricing criteria" |
| 1.5 shares at $150.00, good-till-cancelled (`gtc`) | Rejected, code 42210000: "fractional orders must be DAY orders" |
| Both mistakes: 1.5 shares at $150.001, `gtc` | Rejected, code 42210000, with only the message about the price |

This works well enough in the US, where a price step is almost always one cent. Four things would be harder in Korea:

- **Alpaca names one mistake at a time.** In the last test, I corrected the price and was rejected again, this time for
  `gtc`. An order with two mistakes needed three tries. An order made for the US can easily break three Korean rules at
  once.
- **Different mistakes have the same code.** An app has to read the English sentence to find out what to correct.
- **The message says what is wrong, but not what would work.** In Korea the step depends on the price, so the client
  also needs to see a price that works.
- **A price far from the market is accepted.** A Samsung Electronics order priced that far from the market would be
  outside the day's range, and KRX would reject it.

This was a paper account, so a real account may answer differently. It also has no stocks listed outside the US, so I could
not see how Alpaca answers a wrong order for Hong Kong.

## Would this design work in other markets?

This work would pay off faster if it also served other markets. So I checked the design against two large Asian markets,
Japan and Taiwan. Alpaca has not announced either of them. They are only a test of whether the design is too Korean.

| Rule | Korea | Japan | Taiwan | Field in the answer |
|---|---|---|---|---|
| Smallest number of shares | 1 | 100 | 1,000. Smaller orders are possible, under rules of their own | `lot_size` |
| Price step | Seven steps that depend on the price | Depends on the price, and is smaller for large companies | Six steps that depend on the price | `price_steps` |
| How far a price can move in a day | 30% | A fixed number of yen that depends on the price, such as 500 yen for a stock at 2,000 yen | 10% | `price_low`, `price_high` |

**The same fields would work in all three markets. Mostly, only the numbers change.** A partner that builds its order
screen for Korea could use it for Japan or Taiwan with few changes, because the screen reads the rules and does not
contain them. That is one more reason to send the rules as data and not only describe them in a guide.

**Other parts would have to be done again for each market,** such as the warning labels and the rules for the omnibus account.
I would keep them in a separate part of the code, so that the next market does not have to carry Korea's version.

## Options I considered

There were two choices to make: how to prevent wrong orders, and what to do when one still arrives.

**How should partners avoid wrong orders?**

| Option | Result |
|---|---|
| A. Each partner writes the Korean rules into its own app | Every partner repeats the same work, and each can get it wrong |
| B. Alpaca only checks the orders that arrive | Clients learn the rules from error messages |
| **C. Alpaca sends the rules first, and then checks the orders (my choice)** | The work is done once, and errors become rare |

**What should happen to an order with a wrong price?**

| Option | Result |
|---|---|
| A. Send it on, and pass back the Korean broker's error | The client does not understand the error and contacts support |
| B. Correct the price without asking | The client's order changes without permission |
| **C. Reject it, and suggest a price that works (my choice)** | The client stays in control and knows what to do |

**Catching a mistake early matters in Korea,** because a trade cannot be undone there. KRX helps only if the loss is 10
billion KRW (about $7.5 million) or more, and even then it changes the price of the trade instead of cancelling it. An
ordinary client has no way back, so the check has to happen before the order leaves.

## Requirements at launch

| # | Requirement | Done when |
|---|---|---|
| 1 | **Send the rules before the order.** The answer covers the smallest number of shares, the price steps, today's price range, the order types, how long an order may last, how many shares foreigners may still buy, and whether the stock is trading now | A screen that follows the answer never sends an order that breaks a rule known at that moment |
| 2 | **Explain every rejection.** Keep Alpaca's usual `code` and `message`, and add a list of everything that is wrong | An order with five problems can be fixed in one try |
| 3 | **Suggest only safe fixes.** A suggestion never has a worse price or a larger size | The client confirms every change |
| 4 | **Check waiting orders again.** An order sent in the evening waits until the market opens. By then, the price range is new, and the stock may have been halted | No order leaves with yesterday's rules |
| 5 | **Say why an order waits.** Some stops block new orders, and others only delay them. A two-minute price pause, for example, only delays them | No order looks stuck without a reason |
| 6 | **Do not trade when data is missing.** If the tool cannot see a rule, it refuses the order | A data failure leads to rejections and not to wrong orders |
| 7 | **Apply the rules of the omnibus account.** Refuse short sales, and refuse buys of stocks that limit how much each foreign investor may own | Each rule has a test that tries to break it |
| 8 | **Warn about risky stocks.** Korea labels stocks that may leave the exchange soon or that trade in an unusual way. The screen belongs to the partner, so Alpaca sends the warning as data. The two riskiest kinds, a stock on its first trading day and a stock in its last days before removal, also need the client's confirmation | No such buy leaves without the confirmation, and the tool never gives it on behalf of an AI agent |
| 9 | **Handle the exceptions for single stocks.** Three examples: a stock in its last days takes no market orders. A stock under a high-level market alert has to be paid for in full before the order. A very large order has to be split into several by the Korean broker | The rules answer shows these exceptions, so partners do not need to know them |

The code in this repository shows all nine in a small form, with two gaps. To stop a short sale, a tool has to know which
shares the client owns. To require full payment first, it has to know how much cash the client has. The code has neither, so
it cannot catch short sales, and it only shows a warning about the payment.

**What comes later:** orders in KRX's evening session, live messages at the moment when trading stops, and orders on
Nextrade, a second trading venue for Korean stocks.

## How to tell if it works

| Measure | What it shows |
|---|---|
| Orders that the Korean broker rejects | How many mistakes our check misses. It should catch them first |
| Orders from partners' screens that our check rejects | Whether partners can build a good screen from the rules we send |
| Rejected orders that work on the next try | Whether our messages are clear |

The pilot would give the first numbers. From outside Alpaca, I do not have the data to set targets.

## What I do not know yet

| I assume | Why | How to check |
|---|---|---|
| Partners need the price steps as data | Korea has different steps at different prices. So does Hong Kong, and I do not know how partners deal with it there | **Check this first.** Count the Hong Kong orders rejected for a wrong price step. If there are few, leave the steps out |
| Partners need today's price range as data | The range changes every trading day, so a developer cannot write it into the app once | If Saudi stocks go live before Korea, count the orders rejected for being outside the 10% range. Korea's range is wider, so it should cause fewer rejections. If not, ask three partner developers how they would find the range without Alpaca |
| Even a good screen lets some wrong orders through | A stock can be halted after the client opens the screen, and some clients send orders by API without any screen | Ask a Korean broker why orders from its foreign accounts were rejected in one month |
| Partners want a suggested fix and not only an error | [My test](#what-alpaca-answers-today) shows that today's error does not include one. I have no evidence yet that partners want it | Show both answers to three partner developers |
