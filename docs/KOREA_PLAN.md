# Korea plan: three businesses

Checked December 29, 2026. Written from outside Alpaca, from public information only. Sources are in
[RULES.md](RULES.md#used-in-the-korea-plan).

*New to the Korean market? [Korean stocks in five minutes](KOREA_BASICS.md) explains the names and rules used here.*

## Overview

Since July 2026, Alpaca has announced first agreements with four Korean companies: Eugene Investment & Securities,
Daishin Securities, Eugene Investment & Futures and, on December 29, Dunamu, which runs the crypto exchange Upbit. The
announcements touch different products and different customers. I sort them into three businesses, because each one uses
a different part of Alpaca's platform and meets a different obstacle in Korea. This grouping is mine and not Alpaca's.

| | 1. Foreigners trade Korean stocks | 2. Foreigners trade Korean index options | 3. Koreans trade US stocks |
|---|---|---|---|
| **Who trades** | Investors outside Korea, in the apps of Alpaca's partners | The same investors | Investors in Korea, through a Korean broker |
| **What Alpaca does** | Sends their orders to a Korean broker | Sends their orders to a Korean futures broker | Fills the Korean broker's orders in the US |
| **Korean companies so far** | Eugene Investment & Securities, Daishin Securities | Eugene Investment & Futures | Dunamu. Daishin Securities plans it, and Eugene is considering it |
| **What Alpaca can reuse** | Its setup for other non-US stocks, such as Hong Kong | Its options on US indexes | Its trading in the US, by day and by night |
| **Hardest Korean rule** | Every client's trades have to be reported after each quarter | Not everyone may trade, and each client's position has a limit | The shares have to go to a custodian that Korea's depository chooses |
| **Where I would start** | Limit orders during regular hours | Buying only, for clients outside the US | Becoming a second US broker that Korean firms use every day |
| **More in this repository** | [Launch plan](../prds/1-korean-stocks.md), two PRDs with working tools, and a [guide for developers](KOREA_MARKET_GUIDE.md) | [Options PRD](../prds/5-kospi-200-options.md) | [US stocks PRD](../prds/4-us-stocks-for-korea.md) |

The picture shows how orders and shares would move. In businesses 1 and 2, orders travel from abroad into Korea. In
business 3, they travel from Korea to the US.

```mermaid
flowchart LR
    P[Partner apps outside Korea] --> A[Alpaca]
    A -->|1. Korean stocks| B[Eugene Securities or Daishin]
    A -->|2. Korean index options| F[Eugene Futures]
    B --> K[Korea Exchange]
    F --> K
    C[Korean investors] --> D[Korean broker]
    D -->|3. US stock orders| A2[Alpaca]
    A2 --> U[US markets]
    A2 -->|shares, against payment| S[Custodian of Korea's depository]
```

**I would start with business 1, then do 3, and then 2.** Korean stocks are already on Alpaca's roadmap. Business 3 needs the
least new technology, because Alpaca already trades US stocks for other brokers. Business 2 comes last, because derivatives
need the most new controls and because its first customers are people who already own Korean stocks.

**Businesses 1 and 3 belong in one negotiation.** Daishin can be Alpaca's supplier in one and its customer in the other:
Alpaca would send it orders for Korean stocks, and it would send Alpaca orders for US stocks. Each side then has something
the other wants.

The rest of this page takes the businesses one by one. Each table lists what Alpaca already has, what Korea adds to it, and
how I would deal with that.

## 1. Foreigners trade Korean stocks

A client of a partner in Singapore, for example, buys Samsung Electronics in the app that they already use. Alpaca passes the
order to a Korean broker, where all foreign clients share one account in Alpaca's name. This is called an omnibus account.

| Alpaca already has | Korea adds | How I would deal with it |
|---|---|---|
| One order format for all non-US stocks | Prices move in fixed steps and only ±30% a day, and some companies limit foreign ownership | Tell partners the rules before the order, and check every order that still arrives |
| A calendar that covers the trading days and hours of the Korea Exchange | Trading is often interrupted during the day, for two minutes or for much longer | Tell the client why an order is waiting |
| Records of every partner's clients | The shared account sits at another company, and regulators want a report on each client | Compare the two sets of records every day, and build the quarterly report from them |
| Many clients who trade through an API | Korean rules apply to the shared account, so one client's mistake can reach all the others | Watch each client, and be able to stop one without stopping the rest |

The details are in the [launch plan](../prds/1-korean-stocks.md), the PRD for the [order rules](../prds/2-order-rules.md) and the
PRD for the [client reports](../prds/3-client-reports.md).

## 2. Foreigners trade Korean index options

The KOSPI 200 is Korea's index of 200 large companies, and options on it trade day and night. A client who owns Korean stocks
could buy such an option as protection against a fall in the market.

| Alpaca already has | Korea adds | How I would deal with it |
|---|---|---|
| Options on US indexes, which pay out in cash and are switched on account by account | US regulators allow Korean options only for large institutions | Block US persons account by account |
| Levels of approval for options. At Level 2, a client can buy calls and puts | Sellers have to keep a deposit, called margin, which is calculated for each client | Start with buying only. A buyer pays once, and no margin has to be collected. This needs its own setting, because Level 2 also allows some kinds of selling |
| Trading of index options during US hours only | A night session from 18:00 to 06:00 in Seoul | Treat the night as a main session, because it is daytime in London and Dubai |

**US access can change, so it should be a setting.** Since July 22, 2026, ordinary US investors may no longer trade futures
on the KOSPI 200 either. Only large institutions may. US law allows such futures for everyone only while no company makes up
more than 30% of the index, and the five largest together no more than 60%. In June 2026, the five largest made up about 66%
of the KOSPI 200. The same thing happened in February 2024, and access came back a year later. So Alpaca should be able to
switch US access on and off without new code.

**The riskiest assumption is demand.** I found no proof that ordinary investors outside Korea want these options, so I would
test it before building. The details are in the [options PRD](../prds/5-kospi-200-options.md).

## 3. Koreans trade US stocks

Korean investors held about $197 billion of US stocks in September 2026. Their Korean brokers pass the orders to US
brokers. In October 2025, one of those US brokers had an outage. At least five Korean firms were hit at once and could
not process some of their orders. They had other US brokers too, and that helped them recover. But in August 2026, the
regulator found a firm that had several US brokers and still sent about 99% of its orders to one of them. So Korean
firms need a second US broker that they really use, and not only one on paper.

The newest agreement belongs here. Alpaca and Dunamu will explore the trading and clearing of US stocks for Koreans. The
announcement does not say which Korean broker would take part, so I plan with Daishin first.

| Alpaca already has | Korea adds | How I would deal with it |
|---|---|---|
| Trading in the US for other brokers, and an account for institutions in which shares are delivered against payment (DVP) | The shares have to go to a custodian that Korea's depository chooses | Sell only the execution of orders, and not the full platform |
| Trading around the clock on weekdays, with five US exchanges now open at night | To offer US trading during the Korean day, a Korean broker needs at least two routes. The regulator also checks how firms split their orders between their US brokers | Show where each order was filled, so that the broker can prove that its routes are separate |
| A message for every US trade that is cancelled or corrected | In August 2024, about 630 billion KRW (about $470 million) of Korean orders were cancelled in one day | Reverse many trades at once, before the US market opens |

**The riskiest assumption is settlement.** I do not know whether Alpaca can deliver shares to that custodian today, so I would
test it before anything else. The details are in the [US stocks PRD](../prds/4-us-stocks-for-korea.md).

## What to build once

Some parts are needed in more than one business. It is cheaper to design them for all from the start.

| Shared part | Used by |
|---|---|
| Holding won and changing currency | 1 and 2 |
| A calendar of the Korea Exchange, with the night session and every kind of trading stop | 1 and 2 |
| A record for each client that says what the client may trade, based on country and client type | 1 and 2 |
| One error format that lists every problem and suggests a safe fix | 1, 2 and 3 |
| One team that looks after each Korean broker | 1, 2 and 3 |

## What I have not confirmed

- **Whether Alpaca can handle won in its local currency service.** Its support page lists 16 currencies, and won is not one
  of them, but the page may be old.
- **How Alpaca settles US stocks for SBI Securities in Japan.** It is the closest example of business 3, but the
  announcement does not explain it. My model for Korea is therefore based on Korean rules and not on something Alpaca is
  known to do.
