# 5. PRD: KOSPI 200 options for investors outside Korea

Draft, December 29, 2026. Written from outside Alpaca, from public information only.

*New to the Korean market? [Korean stocks in five minutes](../docs/KOREA_BASICS.md) explains the exchange, the brokers and
the shared account that this document refers to.*

This is one of the three businesses in the [Korea plan](../docs/KOREA_PLAN.md). There is no code for it yet. Sources are in
[RULES.md](../docs/RULES.md#korean-derivatives).

## Summary

The KOSPI 200 is an index of 200 large Korean companies, much like the S&P 500 for the US. Options on this index trade on
the Korea Exchange (KRX), both during the day and at night. In October 2026, Alpaca and a Korean futures broker, Eugene
Investment & Futures, agreed to work together on Korean derivatives, starting with options. This PRD proposes the first
product.

**My recommendation is to let clients outside the US buy KOSPI 200 options, including at night, and not to offer selling
yet.** A buyer pays the full price first and can never lose more than that. A seller can lose much more, so a seller has
to keep a deposit, called margin, and add to it whenever the market moves the wrong way. By offering only buying, the first
version avoids collecting margin from clients in many time zones.

**It should launch after Korean stocks.** The first people who need this product are those who already own Korean stocks and
want protection when the market falls.

## Example: one client's evening

*Omar is an example, not a real client.*

Omar lives in Dubai and owns shares of Samsung Electronics and SK hynix, two Korean chip makers. It is 16:00 on a Tuesday,
which is 21:00 in Seoul. Bad news about memory chips comes out, but the Korean stock market is closed until the next
morning.

**Today,** Omar can do nothing in Korea until the stock market opens.

**With this PRD,** he can act right away, because KOSPI 200 options trade through the Korean night. He buys one put, an
option that gains value when the index falls. Before he confirms, the app shows the full price in won and in dollars. If
the market falls, the gain on the put makes up for part of the loss on his shares. If it does not fall, he loses only the
price he paid. The put covers the whole market and not his two stocks, and the app tells him so.

## Why now

- **Night trading in Korea is growing fast.** For KOSPI 200 futures, the average amount traded per night rose from 4.9
  trillion KRW (about $3.7 billion) in December 2025 to 14.6 trillion KRW (about $11 billion) in the first week of May
  2026, counting both buys and sells.
- **The Korean night is daytime for many of Alpaca's partners.** The night session runs from 18:00 to 06:00 in Seoul. In
  winter, that is 09:00 to 21:00 in London and 13:00 to 01:00 in Dubai.
- **Alpaca already has a similar product.** It offers options on US indexes such as the S&P 500. They pay out in cash,
  and they can be exercised only on the last day. KOSPI 200 options work the same way.

## The riskiest assumption

**I do not know how many ordinary investors outside Korea want these options, and I found no public number.** The night
figures above do not answer this. They are for futures and not options, and they include Korean and professional traders.
So I would test demand before building anything:

1. Launch Korean stocks first, and count the clients who own more than one Korean stock. They are the ones who may want
   protection.
2. Ask five partners in Europe and the Middle East whether their own regulators let them offer foreign index options to
   their clients at all.
3. Show a product page to those partners' clients, with a waiting list.

**I would build only if** at least two partners commit, and if their waiting lists are long enough for Eugene to accept the
cost of the setup.

## What is different in Korea

The product is similar to a US index option, but almost every detail around it differs. The last column says how I would
handle each difference.

| Topic | US index options on Alpaca | KOSPI 200 options | Proposal |
|---|---|---|---|
| Who may trade | Any account that has options approval and that Alpaca switched on for index options | Not ordinary US investors. US regulators allow KRX options only for large institutions, and KRX may not give US persons direct electronic access | Block US persons account by account. Blocking US partners is not enough, because a US person can be a client of a partner abroad |
| Contract size | One index point is worth $100 | One index point is worth 250,000 KRW (about $187). A smaller contract, called the mini, is worth 50,000 KRW (about $37) | Offer both, and show the mini first |
| Trading hours | Regular hours only | 08:45 to 15:45, and again from 18:00 to 06:00 at night | Offer both sessions from the first day |
| Trade date | The day of the trade | A trade at night counts as a trade of the next trading day | Show both the clock time and the official trade date |
| Price steps | Not covered in Alpaca's guide | Prices move in fixed steps of 0.01 to 0.05 points. The step depends on the price and on the contract | Use the same check and the same safe suggestions as for stocks |
| Daily price limits | Not covered in Alpaca's guide | The limit opens in three stages: 8%, then 15%, then 20%. At night, only the first stage applies | Show which stage applies now |
| Last day of a contract | Depends on the product | The second Thursday for monthly contracts, and Mondays and Thursdays for weekly ones. On that day trading ends early, at 15:20, and there is no night session | Warn the client one day before |
| Largest position | Not covered in Alpaca's guide | An individual may hold a position worth up to 10,000 futures contracts, and others up to 20,000. KRX measures this in delta, which converts options into the number of futures that would move the same way. Day and night count together | Count each client's position before the order leaves |

**For ordinary clients, the contract size matters most.** An option with a price of 5.00 points costs 1,250,000 KRW (about
$930) in the standard contract. The same option costs 250,000 KRW (about $190) in the mini.

## Options I considered

| Option | For | Against | Choice |
|---|---|---|---|
| **A. Start with futures** | They are the most traded product at night | A client can lose more than the deposit. Alpaca would have to ask for more money at once, even if it is 03:00 where the client lives. Since July 22, 2026, ordinary US investors also may not trade these futures | No |
| **B. Buying and selling options** | This is what professional traders want | Sellers need margin every day. KRX calculates it for each client, so Alpaca would have to collect it from each client, in every time zone | Later |
| **C. Buying options only** | The client knows the largest possible loss before the order, and nobody has to collect margin | Fewer clients will use it | **Yes** |

## Requirements

### Needed at launch

| # | Requirement | Done when |
|---|---|---|
| 1 | **Decide account by account who may trade.** The decision uses the client's country, whether the client is a US person, the client type and the options approval | A US person who uses a non-US partner is blocked, and a test proves it |
| 2 | **Show the full cost first,** in won and in the client's own currency | No order leaves before the client has seen the total |
| 3 | **Take the full price before the order.** The won has to be in the account | No order is sent on credit |
| 4 | **Describe each contract in data:** its currency, the value of one point, its last trading time and its session | An app can show any contract without keeping its own list |
| 5 | **Count each client's position,** with day and night together | An order that would pass the limit is rejected before it leaves |
| 6 | **Stop new buys near the end.** In the last 30 minutes of a contract, a client can no longer buy it | No client is surprised by an option that has just expired |
| 7 | **Report new accounts to KRX on time.** The Korean broker has to file a new or changed omnibus account between 15:45 and 16:05 in Seoul, before the account trades that night | No night order leaves from an account that was not filed |
| 8 | **Get a code for each client.** For derivatives, unlike for stocks, the Korean broker gives every client behind the omnibus account a 12-digit code. The client must be a foreigner who lives outside Korea | No order leaves for a client without a code |

### Soon after launch

- Options that expire every week. They exist only for the standard contract, which is five times the size of the mini.
- A price alert for clients who own Korean stocks.

### Later, after one full cycle from listing to expiration without problems

- Selling options, and combinations of buying and selling. Alpaca first needs a way to collect margin from each client every
  day.

### Not part of this product

Clients in the US, futures, and advice on how many options to buy.

## How to tell if it works

| Measure | What it shows |
|---|---|
| Orders over a position limit that reach Korea | Whether our check works. There should be none, because each one puts Eugene in trouble with KRX |
| Buyers who also own Korean stocks | Whether clients use the options for protection, as planned |
| Share of orders placed at night | Whether night trading is a good reason to offer this |
| Support questions about cost or expiration | Whether the screens are clear |

**I would stop if** most buyers own no Korean stocks and buy options that expire within days. The product would then be a bet
and not protection, and the partners' regulators would notice.

The first months would give the starting numbers. From outside Alpaca, I do not have the data to set targets.

## Decisions for Alpaca and Eugene

| Decision | My suggestion |
|---|---|
| A client may also trade KOSPI 200 options through another broker. How does the position limit work then? | The client tells Alpaca about it, and Eugene asks KRX how it counts |
| Is there enough trading in the mini contract at night? | Watch the gap between buying and selling prices for one month first. For 2027, 19 firms have agreed with KRX to quote prices in it |
| Eugene has only 20 minutes for the afternoon filing. What does it need from Alpaca? | One file per day before 15:45, even when nothing has changed |
| Which countries come first? | Those where partners already offer US options to the same clients |
