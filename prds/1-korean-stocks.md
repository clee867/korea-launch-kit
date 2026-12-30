# 1. Launch plan: Korean stocks on Alpaca

Draft, December 29, 2026. Written from outside Alpaca, from public information only.

*New to the Korean market? [Korean stocks in five minutes](../docs/KOREA_BASICS.md) explains every Korean term used
here.*

## Summary

Alpaca [plans to add Korean stocks](https://alpaca.markets/blog/alpaca-launches-uk-stocks-and-ucits-etfs/) in the
coming months. This plan suggests how to launch them for investors outside Korea, who would trade through the apps of
Alpaca's partners.

**The main proposal is to use one omnibus account.** Only member firms can send orders to the Korea Exchange (KRX), so
Alpaca needs a Korean broker. Normally that broker would open an account for every single client. With an omnibus
account, it opens just one, in Alpaca's name, and all clients trade through it. The clients stay in the app they already
use and never deal with a Korean firm. Alpaca can build on an agreement it already has: in July 2026 it signed a
memorandum with a Korean broker, Eugene Investment & Securities, that covers this kind of account.

Much of what Alpaca built for [other non-US stocks](https://docs.alpaca.markets/us/docs/global-stocks), such as Hong
Kong, can be used again. Three parts need new work, because Korea differs from the markets Alpaca serves today:

1. **Order rules.** In Korea, prices move in fixed steps, a stock can move only ±30% a day, and some companies limit how
   much foreigners may own. An order that breaks one of these rules is rejected.
2. **Trading stops.** Korea often interrupts trading, sometimes for two minutes and sometimes for months. Clients need to
   know why their order is waiting or was refused.
3. **Reports on clients' trades.** The Korean broker sees one account and not the people behind it. So after every
   quarter, Alpaca has to report what each client bought and sold. This has to work before the first trade.

**I suggest a small start:** one partner, limit orders that last one day, and regular trading hours only. Everything else
brings extra Korean rules, so it can follow once the basics work.

**The choice of stocks can be wide from the first day.** Two brokers that already offer Korea, Interactive Brokers and
Futu, each announced more than 2,700 Korean securities at the start, which is about the whole market. The [order
rules](2-order-rules.md) already cover stocks that carry a warning or limit foreign ownership, so small companies do not
have to wait.

*This plan covers one of the three businesses in the [Korea plan](../docs/KOREA_PLAN.md). The other two have their own
documents: [Korean investors who trade US stocks](4-us-stocks-for-korea.md) and [foreign investors who trade Korean index
options](5-kospi-200-options.md).*

## Why now

- **Korea is already a priority.** Alpaca's CEO calls South Korea "[a priority
  market](https://alpaca.markets/blog/alpaca-signs-mou-with-dunamu-to-explore-us-market-access-in-south-korea/)," and
  the company says that it "has become a focus of our growth this year." Korean stocks are on its roadmap. Investors
  around the world already know companies such as Samsung Electronics and SK hynix.
- **A Korean rule changed in January 2026.** Until then, a foreign firm could open an omnibus account only if it was a
  subsidiary or a major shareholder of a Korean financial firm. Now any foreign securities firm can open one, so Alpaca
  can too.
- **Other global brokers have started, and their clients trade a lot.** Interactive Brokers went live in May 2026 with
  Samsung Securities, a Korean broker. Futu followed in July and Webull in November. By mid-November, clients of
  Interactive Brokers had traded about 60 trillion KRW (about $45 billion) through the omnibus account at Samsung
  Securities.
- **It gives partners a reason to stay.** These brokers offer Korea to their own clients. Alpaca can reach more than 300
  partners in over 60 countries, and a partner that gets US, European and Asian stocks through one connection has less
  reason to add a second provider. Webull shows that a firm may not wait: its logo is on Alpaca's [home
  page](https://alpaca.markets/), and it signed with a Korean broker itself. This is my own reading, not a statement by
  Alpaca.

## What it could earn

*This is a rough estimate from public numbers. Alpaca has the real ones.*

**The market exists.** The $45 billion above took clients of Interactive Brokers about six and a half months. At that pace,
they would trade about $80 billion of Korean stocks in a year.

**I count on only a small part of it,** from 1% to 10%. These are scenarios and not a forecast. I keep them low for two
reasons:

- **Interactive Brokers has more large clients.** It serves individuals, but also hedge funds, trading firms, advisors
  and other brokers. In 2021, the last year for which [I found numbers](../docs/RULES.md#foreign-investors-in-korea),
  individuals had 64% of the accounts there but only 37% of the money. Alpaca has large clients too, but many of its
  partners are investing apps for individuals, who usually trade smaller amounts.
- **Alpaca offers stocks listed outside the US through partners.** Interactive Brokers can offer Korea to all its clients
  at once. At Alpaca, each partner has to switch Korea on first. Alpaca also has clients of its own, who use its Trading
  API. They can trade stocks listed in the US, including foreign companies such as SK hynix on Nasdaq. But Alpaca
  announced its German, London and Hong Kong stocks for partners, and not for them. So I do not count them here.

The kind of client could change the result a lot, because a few trading firms can trade more than thousands of app
users. So the first number I would ask for inside Alpaca is how much each kind of client trades today.

**The fee is small.** Webull charges its clients in Hong Kong from 0.08% of each trade. A fee of that size has to pay
the partner, Alpaca and the Korean broker. So I assume that Alpaca keeps between 0.02% and 0.04%.

| If Alpaca's clients trade | Amount in a year | Alpaca keeps 0.02% | Alpaca keeps 0.04% |
|---|---|---|---|
| 1% as much as those of Interactive Brokers | $0.8 billion | $160,000 | $320,000 |
| 5% as much | $4 billion | $800,000 | $1.6 million |
| 10% as much | $8 billion | $1.6 million | $3.2 million |

**Trading fees are one part of the return.** In these examples they come to between $160,000 and $3.2 million a year. For
scale, a team that costs $1 million a year would be covered if Alpaca's clients traded about 3% to 6% as much as those of
Interactive Brokers. That cost is my placeholder, because the real one is not public. Alpaca may also earn something when
dollars are changed into won, which I have not counted.

**The other part is what Korea adds for partners.** A partner can offer one more large market through the connection it
already has, and it does not need a second provider for Korea. That also supports the US trading it does with Alpaca
today. This is hard to put into a number, so I would judge the launch first by how many partners switch Korea on.

## What to build and what to buy

The first choice is how to reach the exchange.

| Way to reach KRX | For | Against | Choice |
|---|---|---|---|
| Become a member of KRX | Full control | Needs a Korean license, at least 10 billion KRW (about $7.5 million) of capital, and its own staff and systems | No |
| Go through another global broker that already offers Korea | Little to set up | That broker would see every order and decide what to charge | No |
| **Go through a Korean broker, with one omnibus account** | No Korean license is needed. The Korean broker checks that Alpaca is licensed at home, for example in its FINRA record | Alpaca depends on the Korean broker's systems | **Yes** |

The Korean broker provides the account, but partners need more than that. I would build the parts that only Alpaca can
do well, and buy the rest.

| Part | What it does | Build or buy |
|---|---|---|
| Order rules and trading stops | Tells a partner's app which orders work for a stock, and checks every order that still arrives | **Build.** Every partner needs it. See the [order rules PRD](2-order-rules.md), with working code |
| Reports on clients' trades | Compares Alpaca's records with the Korean broker's every day, then drafts the quarterly report | **Build.** The records of all partners' clients come together only at Alpaca. See the [client reports PRD](3-client-reports.md), with working code |
| Balances in won | Shows partners how much a client can spend on Korean stocks | **Build.** Alpaca already does this for its other global stocks, in euros, pounds, Hong Kong dollars and riyals. Its guide does not list won yet |
| Account and money | Holds the shares, changes dollars into won and settles the trades | **Buy** from the Korean broker and a custodian bank |
| Price data | Lets partners show KRX prices | **Buy.** This needs a license for KRX's data |

## Who can use it at launch

Korean rules decide part of this. An omnibus account may serve individuals, companies and funds, but not pension funds
and similar investors. It also does not allow short selling, which means selling borrowed shares.

| Client | At launch |
|---|---|
| People who use a partner's broker or investing app | Yes |
| Clients of advisors and wealth managers | Yes |
| Hedge funds | Yes for buying, and for selling shares they own. Short selling needs separate accounts, so it comes later |
| Pension funds and similar investors | No |

## One account, shared trouble

One shared account is simple for clients, but it carries a risk. KRX applies its rules to the account, or to the customer
who opened it. Here that customer is Alpaca. So if one client makes a mistake, the measure that follows can reach every
other client in the account.

The table shows five ways this can happen. It is my reading of the [KRX rules and the industry
guidelines](../docs/RULES.md#one-account-many-clients), so it is the first thing to confirm with the Korean broker.

| If one client | Then the whole account may | So Alpaca needs |
|---|---|---|
| Buys shares and does not pay, and Alpaca does not pay for the client in time | Have to pay for every buy in full and in cash before the order, for 30 days | To set aside the client's full payment before the order leaves |
| Sells shares, and they do not arrive by settlement day | Have to hand over the shares before every sale, for 120 days. Normally the client only has to own them at the time of the order, and they are handed over two trading days later | To check that the client owns the shares before the order leaves, and that the custodian sends them in time |
| Sends orders that could move a price unfairly, such as large orders that are changed and cancelled again and again | Have its orders refused by the Korean broker, unless Alpaca stops that client first | To watch each client, and to be able to stop one client without stopping the others |
| Trades with an algorithm that goes wrong | Have all its orders cancelled and new ones blocked for at least 10 minutes, if the Korean broker asks KRX for this | To limit how many orders each client can send |
| Is under review by a Korean regulator, and Alpaca does not hand over the client's records | Have its trading stopped by the Korean broker | To keep client records ready, so that they can go out the day someone asks |

**Algorithms matter most for Alpaca,** because so many of its clients trade through an API. If a system decides on an
order and sends it with no person involved, KRX calls this algorithmic trading. It is allowed, and Interactive Brokers
already offers it for Korean stocks. But the Korean broker has to report the account to KRX, and as I read the rule,
that means the whole omnibus account even if only one client trades this way.

**A second account for these clients would help.** It keeps a broken algorithm away from everyone else. It does not help
after an unpaid buy, because that measure follows Alpaca to every account it has in Korea.

## The shared account also costs clients some dividend tax

Korea taxes every dividend before the money leaves the country. The rate for a foreign investor is 22%. Many countries
have a tax treaty with Korea that lowers it. A small investor in Singapore, for example, should pay no more than 15%.

**An omnibus account cannot use the lower rate right away.** The [official
guidelines](../docs/RULES.md#foreign-investors-in-korea) say that the full rate is taken first, because the account is in
the foreign broker's name. The difference can be claimed back later from the Korean tax office.

| On a dividend of 10,000 KRW (about $7.50) | A client in Singapore |
|---|---|
| Tax taken at first | 2,200 KRW |
| Most that the treaty allows | 1,500 KRW |
| What can be claimed back | 700 KRW |

**I would launch with the full rate and say so clearly.** For most clients, the difference is small. KOSPI companies that
paid a dividend for 2025 paid 2.63% of their share price on average. On $10,000 of Korean stocks, that is $263 a year, and
the extra tax is about $18. But partners should show the 22% before the first purchase, because a client who finds out later
will contact support. Claiming the difference back for all clients at once could be a later service.

## Launch steps

A partner should come in only after the account, the price data, the order rules and the report all work. Steps 2, 3 and
4 do not depend on each other, so they can run at the same time.

| # | Step | Can start after | Finished when |
|---|---|---|---|
| 1 | Sign a contract with one Korean broker | | The contract says how to answer regulators, who checks the clients, and what happens to the other clients if one breaks a rule |
| 2 | Open the accounts and arrange payment in won | 1 | A test payment in won arrives before settlement day |
| 3 | Get a license for KRX prices | | Partners are allowed to show them |
| 4 | Build the order rules and test them next to the Korean broker's own system | The broker sends its technical guide | Both systems give the same answer to every test order |
| 5 | Practice the quarterly report | 2 and 4 | The Korean broker accepts a practice report |
| 6 | Run a pilot with one partner | 1 to 5 | No wrong order got through, and every difference in the records has an explanation |
| 7 | Add more partners | 6 | The guide for developers is public, and each partner has signed |

**How long it could take.** Webull signed a memorandum with a Korean broker, Meritz Securities, in November 2025 and a
contract in February 2026. It opened Korean stocks in November 2026, a year after the memorandum. Alpaca and Eugene
signed their memorandum in July 2026, so the same pace would mean a launch around July 2027.

**What comes later:** Nextrade (see below), KRX's evening session (the After-Market), exchange-traded funds once Korean
rules allow them in an omnibus account, and short selling through separate accounts.

**Fractional shares are the feature that clients may ask for first.** One share of SK hynix costs about 1.2 million KRW
(about $880), which is too much for many app users. Alpaca already offers fractional shares in Germany and has announced
them for Hong Kong. Korea is harder, because its law treats a share as one piece. Korean brokers solve this with a trust
that holds the share and issues certificates for its parts. I do not know whether an omnibus account could work the same
way, so I would ask the Korean broker early.

### Start with KRX, then add Nextrade

Korean stocks also trade on Nextrade, a newer venue that opened in March 2025. It is Korea's version of an alternative
trading system (ATS) in the US. I would launch on KRX alone and make Nextrade the next step, for two reasons:

- **KRX is needed in any case.** It has every listed stock, more than 2,600. Nextrade trades only about 600 of them.
- **Each venue has its own rules.** Nextrade is open longer, from 08:00 to 20:00 in Seoul, and trading there can stop and
  start again at other times than on KRX. So the order rules have to be built and tested for each venue.

Nextrade should not wait long, though. Interactive Brokers added it about two months after it started on KRX, and
foreign investors made up 19% of the trading there in the second week of December 2026. The connection should be a small
step, because the Korean broker sends the order to one venue or the other. I could not confirm whether Eugene would open
Nextrade to an omnibus account, so I would ask before the contract is signed.

## What I do not know yet

Alpaca already plans to add Korean stocks, so the question is not whether to do it. Two things are still open: how much
clients will trade, and which partners should go first.

| Open question | What I found | How to find out |
|---|---|---|
| How much will clients trade? | **Good signs:** clients of Interactive Brokers traded about 60 trillion KRW in the first six and a half months, and Samsung Securities says that they kept buying while foreign investors as a whole sold. **Bad sign:** from January to November 2026, foreign investors as a whole sold about 260 trillion KRW (about $195 billion) more Korean stock than they bought | Ask partners how many of their clients asked for Korean stocks in the last 90 days |
| Which partner should go first, and what does it need? | Nothing public | Ask the partners that are interested what they need on the first day, and what would stop them |

**I would ask while the build is under way.** The answers would change the order of the work, and not the decision to do
it. The partner that is ready first would join the pilot. If many partners need the same thing, such as fractional
shares, I would move it up.

## How to tell if it works

- **The number of partners that switch on Korean stocks.** Alpaca builds the connection once, so it pays off only when
  many partners use it.
- **The share of clients who place a second order within 30 days.** A first order may be curiosity. A second one shows real
  use.

I have not set target numbers. They need Alpaca's own data, and the pilot would give the first figures.

## Decisions for the team

| Decision | My suggestion |
|---|---|
| Should Alpaca send each client's order on its own, or add all buy orders for a stock together? Korea allows both | Send them one by one at launch. Then every trade belongs to one client, and the report is easier |
| Should clients who trade by algorithm share the account with everyone else? | No. The rules allow a second account if the Korean broker confirms the need. Without one, start only with orders that people place by hand in partners' apps |
| Who changes dollars into won, and when? | Ask the Korean broker and its custodian bank for a joint offer |
| Who checks that Korean stocks are suitable for a client? | The partner, because it knows the client. The agreement with the partner should say so |

## Risks

- **The reporting rule may change.** If the regulators change how often the report is due, Alpaca has to adjust to it.
- **Some clients may lose out in a rights offering,** in which a company offers new shares to its current shareholders.
  Alpaca supports this for US stocks, but not yet for its global stocks. A client who cannot take part ends up with a
  smaller share of the company, so partners need to warn their clients. Korean rules allow it through an omnibus
  account, so Alpaca could add it later.
