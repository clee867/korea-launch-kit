# 3. PRD: Reports on foreign clients' trades

Draft, December 29, 2026. Part of the [launch plan for Korean stocks](1-korean-stocks.md).

*New to the Korean market? [Korean stocks in five minutes](../docs/KOREA_BASICS.md) explains the terms used here.*

**Code:** `python3 -m korea_kit reconcile`, in [omnibus.py](../src/korea_kit/omnibus.py). [Try
it](../README.md#try-it).

## Summary

The [launch plan](1-korean-stocks.md) proposes that all foreign clients trade Korean stocks through one omnibus account,
which a Korean broker opens in Alpaca's name. This makes trading easy for clients, but it hides them from Korea. The
Korean broker sees that the account bought 8 shares, and not who bought them.

Korean regulators still want to know who is behind each trade. So an omnibus account comes with a duty: **after every
quarter, the foreign broker must report what each of its clients bought and sold.** In this document, the foreign broker
is Alpaca.

The report can only be right if Alpaca's own records are right. This PRD therefore adds two things:

1. **A daily comparison.** Every trading day, a tool compares Alpaca's client records with the trades in the omnibus
   account, so that a mistake is found on the day it happens.
2. **A draft of the quarterly report.** The tool prepares it from the same records, and holds it back as long as any
   difference is unexplained.

## Who reports to whom

The report takes two steps. Alpaca sends each client's trades to the Korean broker by the 10th day after the quarter ends.
The Korean broker then passes them to the Financial Supervisory Service (FSS), the regulator that inspects financial
firms, by the 15th.

```mermaid
flowchart LR
    A[Foreign clients] -->|orders| B[Partner's app]
    B --> C[Alpaca: knows each client]
    C -->|orders in one omnibus account| D[Korean broker: sees one account]
    C -->|each client's trades, by the 10th after the quarter| D
    D -->|by the 15th| E[Korean regulator, FSS]
```

**Why the two sets of records can differ.** For US stocks, Alpaca keeps both sides itself. When a client trades, Alpaca's
OmniSub system copies the trade into the omnibus account automatically, so the two always agree. For Korean stocks, the
omnibus account sits at the Korean broker. Two companies then write down the same trades in two systems, and a trade can
be missing from one of them.

## Example: one missing record

*This is real output from the tool in this repository, on sample data.*

On December 16, the omnibus account buys 8 shares of SK hynix, a Korean chip maker. Alpaca's client records show only 5.
Nobody knows who owns the other 3.

**Without this PRD,** nobody notices until the report is due in January. By then, someone has to find this one trade among
thousands.

**With this PRD,** the daily comparison shows the trade on the day it happens, and the report waits until someone has found
the owner:

```
OPEN ITEM  2026-12-16 000660:XKRX buy: clients 5, omnibus 8
           traded in the omnibus account but not assigned to a client
REPORT ON HOLD  Fix the open items first.
```

In this output, `000660:XKRX` is the code for SK hynix, "clients 5" is Alpaca's own record, and "omnibus 8" is what the
Korean broker recorded.

## Who should build the report

For stocks listed outside the US, Alpaca reaches clients through partners. So three kinds of company could build this report.

| Option | What would happen |
|---|---|
| Each partner | Every partner would build the same report again |
| The Korean broker | Not possible, because it does not know the clients |
| **Alpaca (my choice)** | It is built once, for all partners. A partner that keeps its own client records would have to send them to Alpaca |

## Requirements at launch

| # | Requirement | Done when |
|---|---|---|
| 1 | **Check each client before the first order.** The client has to agree that Korean regulators may receive their identity. Pension funds and similar investors are refused, because Korea does not let them use an omnibus account | No client can order without passing both checks |
| 2 | **Compare the records every trading day.** Compare the trades first and then the shares held. Keep buys and sells apart, because Korea does not allow them to be offset against each other | The operations team sees the trade behind a difference on the same day |
| 3 | **Show trades that are still settling on a separate line.** In Korea, shares arrive two trading days after the trade | A trade that is still on its way is not shown as a mistake |
| 4 | **Hold the report while a difference is open** | No report leaves with an unexplained trade |
| 5 | **Send codes instead of names.** Korea accepts a code for each client in the regular report. The list that links codes to people stays inside Alpaca, unless a regulator asks for it | No name or passport number appears in the file |

**Requirement 3 matters most at the end of the year.** The Korean market is closed on December 31 and January 1. So trades
made on December 29 and 30 settle only in January, after the quarter has ended. A comparison that ignores this would show
differences that are not real, in the very week when the report is being prepared.

## How to tell if it works

| Measure | Target |
|---|---|
| Reports sent by the 10th day after the quarter ends | All of them, because the rule sets this date |
| Differences found on the day they happen | All of them, because a daily comparison should miss none |
| Differences still open at the end of the day | To be set after the pilot |

## What I do not know yet

- **How often the report will be due.** If the regulators change this, Alpaca has to adjust to it.
- **Which codes the report uses for a client's country and investor type.** The official form does not take words such
  as "Singapore" or "individual". It takes codes from a list in the manual of the regulator's reporting system. I did
  not find that list in public sources, so Alpaca would get it from the Korean broker.
- **How Alpaca and its Korean broker will share this work.** The memorandum between Alpaca and Eugene covers the omnibus
  account, but its details are not public.
