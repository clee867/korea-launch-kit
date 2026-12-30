# 4. PRD: US stock orders from Korean brokers

Draft, December 29, 2026. Written from outside Alpaca, from public information only.

*New to the Korean market? [Korean stocks in five minutes](../docs/KOREA_BASICS.md) explains who the Korean regulators and
the depository are.*

This is one of the three businesses in the [Korea plan](../docs/KOREA_PLAN.md). There is no code for it yet. Sources are in
[RULES.md](../docs/RULES.md#us-stocks-for-korean-investors).

## Summary

The other documents here are about foreigners who trade Korean stocks. This one is about the opposite direction. Korean
investors own a lot of US stocks, about $197 billion in September 2026. They trade through a Korean broker, and that broker
passes the orders to a US broker, because it usually has no direct access to US exchanges.

This chain broke in October 2025. One US broker had an outage. At least five Korean brokers were hit at once and could
not process some of their orders. Having other US brokers helped them recover. Since then, Korea's financial regulator
has pushed Korean brokers not to rely on a single US broker. That is an opening for Alpaca.

**My recommendation is to become a second US broker that mid-sized Korean firms use every day, and to sell only the
execution of orders.** Alpaca's full platform, where it also holds the clients' accounts and shares, does not fit,
because Korean rules send those shares to a different place. The first customer could be Daishin Securities, which
signed a memorandum with Alpaca in July 2026.

**One thing has to be right.** A second broker is useful only if it does not fail together with the first. Two US brokers can
look separate and still send their orders to the same trading venue. So Alpaca has to show a Korean broker where each order
was filled. Today, its partners cannot see that in full.

## The night it went wrong

On October 8, 2025, the US market had just opened. It was late evening in Korea, when many investors there trade US
stocks. Then DriveWealth, a US broker that serves many foreign firms, had an outage. At least five Korean brokers were
hit at once, Daishin among them. They could not process some of their orders, and some clients could not even cancel.

According to news reports, all of these firms had other US brokers too, and that helped. One report says that trading
was back to normal within 10 minutes. Another says that most firms had recovered about half an hour after the outage
began.

But a backup on paper is not enough. In August 2026, the Financial Supervisory Service (FSS), the Korean regulator that
inspects brokers, found a firm that had several US brokers and still sent about 99% of its orders to one of them. If
that one had gone down, almost nothing would have been left.

## Why now

- **The regulator is asking for it.** In June 2026, the FSS told Korean brokers to judge their US brokers on the
  stability of their systems, their finances and their ability to keep working in a crisis. In August, it suggested
  using the results to decide how to split orders among those brokers.
- **US exchanges now trade during the Korean day.** On December 6, 2026, Nasdaq, NYSE Arca and three other exchanges
  started overnight trading. In winter, those hours are 11:00 to 18:00 in Seoul. Before that, only alternative trading
  systems (ATSs), which are private trading venues, were open at that time.
- **There is a first customer to talk to.** Daishin was hit by the outage. Its memorandum with Alpaca is mainly about
  Korean stocks for foreigners, but Daishin says that it also wants to work with Alpaca on US stocks for Koreans. A
  second customer may follow. On December 29, 2026, Alpaca and Dunamu, which runs the Korean crypto exchange Upbit,
  agreed to explore US stock trading for Koreans. The announcement does not say which Korean broker would pass on the
  orders.

## Who has to say yes

Inside a Korean broker, three people decide, and each has a different worry.

| Person | Question they will ask | What Alpaca can show |
|---|---|---|
| Head of overseas stocks | Will my orders fill when the other US broker is down? | Results from a real drill in which orders were switched to Alpaca |
| Head of compliance | Can I prove to the FSS that the two routes are separate? | A monthly report on where orders were filled, and a file on Alpaca's stability and finances |
| Head of operations | Does this fit the way we settle trades every day? | A daily trade file in the format they already use |

## What makes this hard

### The shares have to go to Korea's custodian

When a Korean investor buys a US stock through a Korean broker, the shares have to be deposited with the Korea Securities
Depository (KSD). KSD does this through a custodian bank of its own choice in the US. In Alpaca's usual setup, the shares
stay at Alpaca. That is why the full platform does not fit, and why Alpaca has to deliver the shares to KSD's custodian and
get paid at the same moment.

### One hour of the Korean day depends on private venues

Koreans also trade US stocks during their own daytime, which is night in the US. The table shows which US venues are open
then.

| Seoul time, winter | US exchanges | Private venues (ATSs) | What the Korean broker needs to know |
|---|---|---|---|
| 10:00-11:00 | Closed for maintenance | Open | Which ATSs each US broker uses |
| 11:00-18:00 | Open | Open | Whether an order was filled on an exchange or on an ATS |
| 18:00-10:00 | Open | Less important | Nothing special. This is the usual US trading day, with its early and late sessions |

Korea does not use daylight saving time, so from March to November every row moves one hour earlier.

The first row is where two routes can turn out to be one. In August 2024, a large ATS called Blue Ocean cancelled a
great number of Korean orders on a single day. If two US brokers both send their orders to Blue Ocean during this hour,
a Korean broker that uses both of them still depends on a single venue.

### Cancelled trades have to be reversed quickly

The same event shows a second problem. Blue Ocean cancelled about 630 billion KRW (about $470 million) of orders in about
90,000 Korean accounts. Each of these accounts then showed shares or cash that did not exist, and some Korean brokers could
not correct them before the US market opened. So it is not enough for a US broker to announce that trades were cancelled. It
has to help reverse them.

## Options I considered

| Option | For | Against | Choice |
|---|---|---|---|
| **A. The full platform,** where each Korean client has an account at Alpaca | Alpaca earns the most from each client | The shares would sit at Alpaca, but the Korean rule sends them to KSD's custodian | No |
| **B. Execution only.** Alpaca fills the orders, then delivers the shares to KSD's custodian against payment | It fits the Korean rule. Alpaca already has an account for institutions that settles this way, called DVP | Alpaca earns less, and the Korean broker can replace it easily | **Yes** |
| **C. Only the Korean daytime** | It is small to build, and the new overnight hours are a fresh reason to talk | The failure of October 2025 happened during regular US hours, so this solves only half of the problem | No |

## Requirements

### Needed for the pilot

| # | Requirement | Done when |
|---|---|---|
| 1 | **Take orders straight from the Korean broker's own system,** by FIX (the standard message format between brokers) or by API, in whole shares and in all US sessions | The Korean broker can send, change and cancel orders with no work by hand |
| 2 | **Take over quickly** when the broker's other route fails | In a drill, live orders move to Alpaca in less than 10 minutes, the shortest recovery time reported for October 2025 |
| 3 | **Name the venue for every filled order:** the firm that handled it, and the exchange or ATS where it was filled | The monthly report shows the share of each venue, with the hour from 10:00 to 11:00 on its own line |
| 4 | **Settle through KSD's custodian every day,** and send a file with all trades | Every trade is confirmed by 21:00 in New York on the day of the trade |
| 5 | **Reverse many trades at once.** Alpaca already sends a message when a single trade is cancelled or corrected (`trade_bust` and `trade_correct`). This builds on it | A drill reverses 10,000 trades before the US market opens |
| 6 | **Keep a file for the regulator up to date,** with what the FSS told Korean brokers to check | Alpaca updates it every quarter without being asked |

### Soon after the pilot

- One order that stays valid from the Korean morning to the end of late trading in the US. Shinhan, a large Korean broker,
  already offers this to its clients.
- One view of the prices on exchanges and on ATSs. Alpaca's guide says that they are separate for now.
- Weekend trading. One ATS, Bruce, ran its first weekend session in December 2026.

### Not part of this product

Alpaca would not deal with Korean investors themselves or advertise in Korea. It would also leave currency exchange,
safekeeping of shares, tax and fractional shares to the Korean broker, which does all of these today. This is also the
safer choice: if Alpaca approached investors in Korea directly, it might need a Korean license.

## How to tell if it works

| Measure | What it shows |
|---|---|
| **Share of the Korean broker's orders that go to Alpaca on a normal day** | The main measure. A backup that handles 1% of the orders is a backup only on paper |
| Orders filled while another US broker is down | Whether the Korean broker gets what it pays for |
| Trades confirmed before the deadline | Whether settlement in Korea can work. It should be all of them |
| Time to switch in a drill, every quarter | Whether the switch really works. A switch that nobody has tested cannot be trusted |

The pilot and the first drill would give the starting numbers. From outside Alpaca, I do not have the data to set targets.

## Pilot

The steps go from the one that could end the project to the one that brings revenue.

| Step | Finished when | Stop if |
|---|---|---|
| 1. Agree with KSD's custodian on how to settle | One test trade settles against payment | There is no agreement after 60 days. Nothing else can work without it |
| 2. Connect one Korean broker | Every order type works in every session | |
| 3. Take a small share of its normal orders for one month | Every trade was confirmed on time | |
| 4. Run two drills: a switch and a reversal | Both work, with the broker's compliance team watching | One of them fails twice |
| 5. Move to a larger share, agreed with the broker | The broker signs a one-year agreement | The broker does not want to go above the small share. It then wants a name on a list and not a real second route |

## Risks

- **Large Korean brokers may build their own US broker.** Toss, a Korean finance app, already has one in its group. So
  Alpaca should sell to firms that would rather buy this service than build it.
- **Competitors may cut prices.** Execution alone is easy to compare on price. The venue report and the drills are
  harder to copy.
- **Alpaca could become the next single point of failure.** If five Korean firms rely on Alpaca, one failure at Alpaca
  hits all five. I would set a limit on how much each Korean broker may depend on Alpaca, and tell them the reason.

## What I have not confirmed

- **Which US brokers Daishin uses today.** A news report says that it had more than one in October 2025. So Alpaca would
  probably have to win orders from a broker that Daishin already uses.
- **Whether KSD's custodian and Alpaca can settle with each other today.**
- **Whether Alpaca can share where each order was filled.** Its guide says that partners cannot choose a venue at night,
  and that they usually see only the firm that handled the order.
- **How Alpaca settles for SBI Securities in Japan.** This is the closest example of the same service, but the
  announcement does not explain it.
