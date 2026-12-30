# Rules and sources

This page lists every rule and fact used in this repository, with its source. It is for looking things up, not for reading from
start to end. If a Korean term is new to you, [Korean stocks in five minutes](KOREA_BASICS.md) explains it.

Everything was checked on December 29, 2026. The "Basis" column says how sure a rule is:

| Basis | Meaning |
|---|---|
| Rulebook | The text of a KRX regulation, with the number of the article |
| Official | Another page or document from KRX, from a Korean regulator (the FSC or the FSS), or from KOFIA, the industry association of securities firms |
| Press | News coverage or a research note |
| Design choice | A rule that I made up for the tool. The market does not require it |

### The rulebook

KRX publishes its regulations in its [legal portal](https://rule.krx.co.kr/). Each regulation has a second text with the
detailed rules. I checked the rules here against the original Korean texts that were in force in December 2026. The short names
in the first column are mine.

| Short name | Regulation | In force since |
|---|---|---|
| KOSPI rule, KOSPI detail | KOSPI Market Business Regulation (유가증권시장 업무규정) and its detailed rules (시행세칙) | September 14, 2026 |
| KOSDAQ rule, KOSDAQ detail | KOSDAQ Market Business Regulation (코스닥시장 업무규정) and its detailed rules | September 14, 2026 |
| Surveillance rule, Surveillance detail | Market Surveillance Regulation (시장감시규정) and its detailed rules | January 29 and October 2, 2026 |
| Clearing rule, Clearing detail | Securities Market Clearing and Settlement Regulation (증권시장 청산결제 업무규정) and its detailed rules | April 27 and September 14, 2026 |
| KOSPI listing regulation, KOSDAQ listing regulation | Listing regulations (상장규정) of the two markets | September 23, 2026 |
| KOSPI disclosure rule, KOSDAQ disclosure detail | Disclosure regulations (공시규정) of the two markets | August 3 and September 14, 2026 |
| Derivatives rule, Derivatives detail | Derivatives Market Business Regulation (파생상품시장 업무규정) and its detailed rules | June 29 and December 7, 2026 |

### Rules in the code

Each rule in the two tools has an id, such as `tick-size`. The tools print this id with every problem they find, so you can look
it up here.

#### Stock codes

Korean stocks have a six-character code instead of letters such as AAPL. The market code after the colon says on
which of KRX's two stock markets the company is listed.

| Id | Rule in the code | Basis | Source |
|---|---|---|---|
| `symbols` | A stock is written as `CODE:MARKET`. The market is `XKRX` for KOSPI, the main market, and `XKOS` for KOSDAQ, the second one | Alpaca's format for non-US stocks. `XKOS` is my assumption, see open question 6 | [Alpaca global stocks guide](https://docs.alpaca.markets/us/docs/global-stocks) |
| `symbols` | A code has six characters, and zeros at the front count. If a code is shorter, the tool suggests the full one and never changes it silently | Design choice |  |

#### Shares and prices

These rules decide which sizes and prices are valid on a given day.

| Id | Rule in the code | Basis | Source |
|---|---|---|---|
| `lots` | An order has at least one share, and only whole shares | Official | [KRX trading unit](https://global.krx.co.kr/contents/GLB/06/0602/0602010201/GLB0602010201T4.jsp) |
| `tick-size` | Prices move in fixed steps. There are seven price bands, and the step grows from 1 to 1,000 KRW. The steps have been the same in KOSPI and KOSDAQ since January 25, 2023 | Official. Start date from press | [KRX on KOSPI](https://global.krx.co.kr/contents/GLB/06/0602/0602010201/GLB0602010201T3.jsp), [KRX on KOSDAQ](https://global.krx.co.kr/contents/GLB/06/0602/0602020201/GLB0602020201.jsp), [Money Today](https://www.mt.co.kr/stock/2022/11/01/2022110109480750705) |
| `price-limits` | A stock can trade only within 30% of its base price for the day. The official method rounds the result in three steps. The tool takes the base price as an input and does not work it out from the last trade. The reason is that a stock without any trade can still get a new closing price from its best open order | Official. The no-trade rule is from a broker guide | [KRX daily price limits](https://global.krx.co.kr/contents/GLB/06/0602/0602010201/GLB0602010201T5.jsp), [Eugene Investment](https://www.eugenefn.com/serv/svwc/getSvwc300p.do?svwcHeader=300&svwcLeft=300) |
| `price-limits` | On its first trading day after an IPO, a stock can trade from 60% to 400% of the offer price | Official. Fitting both ends to a valid price step is my reading | [KRX on the first trading day](https://global.krx.co.kr/contents/GLB/06/0602/0602020202/GLB0602020202T4.jsp) |
| `price-limits` | A stock that is about to be removed from the market has no price range in its last trading days, called liquidation trading. Price steps still apply. Trades happen every 30 minutes, for seven trading days | Rulebook | KOSPI rule, Article 20(3), and KOSPI detail, Article 56. KOSDAQ rule, Article 23(2), and KOSDAQ detail, Article 28. [KRX daily price limits](https://global.krx.co.kr/contents/GLB/06/0602/0602010201/GLB0602010201T5.jsp), [Ministry of Finance glossary](https://mofe.go.kr/sisa/dictionary/detail?idx=2242) |
| `price-limits` | **Not covered by the tool:** stocks whose base price is set by the opening auction of the same day. These are stocks that return after the company was split or reduced its capital, and stocks that trade again after a halt of 30 trading days or more | Rulebook | KOSPI detail, Articles 2 and 30. KOSDAQ detail, Article 2 |

#### Trading hours

KRX has a regular session during the day and an evening session, the After-Market. An order sent at another time has to
wait.

| Id | Rule in the code | Basis | Source |
|---|---|---|---|
| `sessions` | KRX takes orders from 08:30. The regular session runs from 09:00 to 15:30, and the After-Market from 16:00 to 20:00, Seoul time | Official | [KRX trading hours](https://global.krx.co.kr/contents/GLB/06/0602/0602010201/GLB0602010201T1.jsp) |
| `sessions` | The After-Market opened on September 14, 2026. It takes no market orders. Some stocks do not trade there: exchange-traded funds, stocks on the watchlist, stocks at market alert level 2 or 3, stocks that trade only by auction, stocks in liquidation trading, and any stock that had no trade that day | Rulebook. Start date from press | KOSPI detail, Articles 14 and 51-4. [SBS Biz](https://biz.sbs.co.kr/amp/article/20000334035) |
| `sessions` | The market is closed on December 31, 2026. On January 4, 2027, it opens one hour late, at 10:00 | Press | [SBS Biz](https://biz.sbs.co.kr/amp/article/20000353397) |
| `sessions` | An order sent while KRX is closed waits for the next opening auction. The tool then says that it has to be checked again | Alpaca already keeps such orders in its other non-US markets. The second check is a design choice | [Alpaca global stocks guide](https://docs.alpaca.markets/us/docs/global-stocks) |
| `sessions` | `extended_hours: true` sends an order to the After-Market. Without it, the order waits for the next day | Design choice, to match Alpaca's US field. Alpaca's guide says not to send it for non-US stocks today | [Alpaca global stocks guide](https://docs.alpaca.markets/us/docs/global-stocks) |

#### Order types

Alpaca's names for how long an order lasts are used here: `day` ends with the trading day, `gtc` stays open until it is
cancelled, `ioc` fills at once as far as it can, and `fok` fills at once in full or not at all.

| Id | Rule in the code | Basis | Source |
|---|---|---|---|
| `orders` | The tool takes only `limit` and `market` orders | Design choice. KRX has more types, including a stop-limit order that ends the same day |  |
| `orders` | There is no `gtc`. An order is valid only on the day KRX receives it. An order that did not fill in the regular session also does not carry over into the After-Market | Rulebook | KOSPI rule, Article 12. KOSPI detail, Article 13 |
| `orders` | `ioc` and `fok` work only while orders fill one by one, and not during an auction, where all orders wait and fill together | Rulebook | KOSPI detail, Article 14(2). KOSDAQ detail, Article 8 |
| `orders` | There are no market orders for a stock in liquidation trading, or for a newly listed stock before its first price | Rulebook | KOSPI detail, Article 14(2). KOSDAQ detail, Article 8 |
| `order-size` | KRX limits how many shares one order may have. The limit depends on how much the whole company is worth. At 10 trillion KRW or more, it is 100 billion KRW divided by the base price. From 100 billion KRW, it is 1% of the company's shares. From 20 billion KRW, it is 1 billion KRW divided by the base price. Below that, it is 5% of the shares. The Korean broker must split a larger order into several | Rulebook | KOSPI detail, Article 14(1) and (3). KOSDAQ detail, Article 8(4) and (5) |
| `order-size` | The tool rejects a `fok` order above that size | Design choice. Once an order is split, it can no longer be all or nothing |  |

#### When trading stops

KRX stops trading in three ways: a two-minute pause of one stock, a longer halt of one stock, and a circuit breaker for a
whole market. In a pause, orders wait. In a halt or a circuit breaker, they are rejected.

| Id | Rule in the code | Basis | Source |
|---|---|---|---|
| `halts` | **Two-minute pause.** Its official name is volatility interruption (VI), and orders placed during it fill together at the end. For the 200 large companies in the KOSPI 200 index, it starts when the price moves 3% from the last trade. For other stocks, it starts at 6%. A move of 10% from the last auction price also starts it. During the closing auction, 2% and 4% are enough | Rulebook | KOSPI detail, Articles 35 and 41-2. KOSDAQ detail, Articles 20 and 28-5 |
| `halts` | **Halt of one stock.** New orders are refused. An order entered during the halt has no effect, but a cancellation works. After a circuit breaker of the third level, even cancelling is impossible | Rulebook, and official for the third circuit breaker | KOSPI detail, Article 13(1). [KRX circuit breakers](https://global.krx.co.kr/contents/GLB/06/0602/0602010204/GLB0602010204T2.jsp) |
| `halts` | **Circuit breaker.** It stops a whole market for 20 minutes at levels 1 and 2. Afterwards, trading starts again with a 10-minute auction. The same auction follows the halt of one stock | Official, and rulebook for the auction | [KRX circuit breakers](https://global.krx.co.kr/contents/GLB/06/0602/0602010204/GLB0602010204T2.jsp). KOSPI detail, Article 35. KOSDAQ detail, Article 20 |
| `halts` | Every auction ends at a random moment, up to 30 seconds after its set time. The tool shows the set time | Rulebook | KOSPI detail, Article 35. KOSDAQ detail, Article 20 |
| `halts` | Stocks that are overheated or hardly trade may be allowed to trade only by auction, every 30 minutes | Official and press | [KRX on overheated stocks](https://global.krx.co.kr/contents/GLB/06/0602/0602010204/GLB0602010204T8.jsp), [Dailian](https://www.dailian.co.kr/news/view/1724746/) |
| `halts` | The tool gives the reason for a halt as one of six codes: `DELISTING_REVIEW` (KRX is deciding whether to remove the stock), `DISCLOSURE` (company news), `SHARE_CHANGE` (a change in the number of shares), `PRICE_SURGE` (an unusual rise), `MARKET_WIDE` (a circuit breaker) or `OTHER`. It also passes on the exchange's own words | Design choice. Alpaca's US stream already has a reason code and a reason message | [Alpaca US stock data](https://docs.alpaca.markets/us/docs/real-time-stock-pricing-data) |
| `halts` | The tool shows the end time that KRX announces with a halt, and does not work it out | Design choice, because the time depends on when the company published its news. See [when a halt for company news ends](#when-a-halt-for-company-news-ends) | [Example of a KRX halt notice](https://www.specialtimes.co.kr/news/articleView.html?idxno=489701) |

#### Risky stocks

Korean brokers show a warning label next to these stocks. The tool sends the same warnings as data, so that an app abroad can
show them.

| Id | Rule in the code | Basis | Source |
|---|---|---|---|
| `risk-flags` | Four groups of stocks can still be traded but carry a warning: stocks on their first trading day, stocks in liquidation trading, stocks on the watchlist (official name: administrative issue), and stocks under a market alert | Korean brokers mark the same stocks on their screens and in their APIs. Keeping them open is a design choice | [Kiwoom Securities](https://download.kiwoom.com/hero4_help_new/0154.htm), [fields in Korea Investment & Securities' API](https://algolab.co.kr/blog/kis-mang-issu-cls-code-managed-stock-filter-2026) |
| `risk-flags` | KOSDAQ also has a list of companies with weak finances or weak internal controls (`ATTENTION_ISSUE`, 투자주의 환기종목). These stocks do not trade in the After-Market | Rulebook | KOSDAQ listing regulation, Article 52. KOSDAQ detail, Article 25-4 |
| `risk-flags` | A client who buys a stock at market alert level 2 or 3 has to pay in full, in cash, before the order | Rulebook | KOSPI rule, Article 89(5). KOSDAQ rule, Article 42(9) |
| `risk-flags` | A buy of a stock on its first trading day or in liquidation trading needs `risk_confirmed: true`. A sell never does | Design choice. Alpaca has no such field today |  |

#### Limits for foreign investors

Some Korean companies limit foreign ownership, and an omnibus account, the shared account for all foreign clients, has extra
limits.

| Id | Rule in the code | Basis | Source |
|---|---|---|---|
| `foreign-limits` | For some companies, Korean law caps how much all foreigners together may own. If a buy would pass this cap, or if the Korean broker cannot tell, the broker must reject the whole order. The tool can suggest a smaller size, but only as a new order | Official, Article 6-6 of the foreign investment regulation | [FSS and KOFIA guidebook, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=268) |
| `foreign-limits` | A few companies also limit how much each foreign investor may own. A Korean broker cannot check this for each client in an omnibus account, so it must reject every buy of these stocks | Official | [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |
| `etfs` | Foreign omnibus accounts cannot trade exchange-traded funds before January 1, 2027. Even after that, funds that multiply or reverse the market's moves stay excluded | Rule notice and press | [FSC notice](https://www.fsc.go.kr/po040301/view?noticeId=4151), [Money Today](https://www.mt.co.kr/stock/2026/09/18/2026091719593286111) |

#### Settlement and the quarterly report

These rules belong to the second tool, which compares records and drafts the report.

| Id | Rule in the code | Basis | Source |
|---|---|---|---|
| `settlement` | Shares and money change hands two Korean trading days after the trade | Official | [KRX trading hours](https://global.krx.co.kr/contents/GLB/06/0602/0602010201/GLB0602010201T1.jsp) |
| `omnibus` | After each quarter, the foreign broker sends every client's trades to the Korean broker by the 10th of the next month. The Korean broker reports them to the regulator, the FSS, by the 15th. Both keep the records for 10 years | Official, amended March 13, 2026 | [FSS and KOFIA guidebook, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=268) |
| `omnibus` | The report has the same fields in the same order as the official form | Official form | [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |
| `omnibus` | The report may use codes instead of names (up to 100 letters) and instead of identity numbers (up to 20 letters and digits). Each client keeps the same code | Official | [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |
| `omnibus` | The tool accepts only codes of one fixed shape | Design choice, so that a real name or passport number cannot get into the report |  |
| `omnibus` | A client has to be an individual, a company or a fund. Pension funds and similar investors are refused | Official | [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |
| `omnibus` | Buys and sells may not be offset against each other, so the tool compares each side on its own | Official | [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |

### When a halt for company news ends

When a company publishes important news, KRX stops trading in its stock so that everyone can read it first. How long this lasts
depends on when the news came out.

| The news came out | Trading starts again | Source |
|---|---|---|
| Before the open | 09:30 | KOSDAQ disclosure detail, Article 18(2) |
| During the day | 30 minutes after the news | KOSDAQ disclosure detail, Article 18(2) |
| In the last 60 minutes, from 14:30 | 09:00 on the next trading day | KOSDAQ disclosure detail, Article 18(2) |
| After the close | 09:00 on the next trading day, so no After-Market either | [Halt at 16:38 on November 24, 2026](https://www.specialtimes.co.kr/news/articleView.html?idxno=489701) |

The first three rows come from the rules for KOSDAQ. I have not checked the matching text for KOSPI yet, but two cases there fit:
[Samsung Biologics on May 22, 2025](https://www.fnnews.com/news/202505220903333754) and [a halt at 15:14 on November 6,
2026](https://www.specialtimes.co.kr/news/articleView.html?idxno=482581).

Nextrade, the second trading venue for Korean stocks, can behave differently. In August 2025, HD Hyundai Heavy Industries was
halted on KRX until 09:00 but [traded on Nextrade from 08:00](https://biz.sbs.co.kr/amp/article/20000257346).

## Used in the basics page

| Fact | Source |
|---|---|
| One US dollar was worth 1,335.8 KRW at the close on December 28, 2026. The pages round this to 1,340 | [TokenPost](https://www.tokenpost.kr/news/insights/461288) |
| KOSPI is KRX's main board. KOSDAQ lists mainly venture, small and medium-sized companies | [Baker McKenzie, cross-border listings guide](https://resourcehub.bakermckenzie.com/en/resources/cross-border-listings-guide/asia-pacific/south-korea-stock-exchange/topics/overview-of-exchange) |
| Orders for the opening auction are collected from 08:30 to 09:00, and for the closing auction in the last 10 minutes, from 15:20 to 15:30. After a halt or a circuit breaker, they are collected for 10 minutes from the moment when the stop ends, and during a volatility interruption for its two minutes. Each auction then ends at a random moment within 30 seconds | KOSPI detail, Articles 11 and 35. KOSDAQ detail, Article 20 |
| The cases that put a stock on the watchlist, and when the stock is then removed. The market value lines are 30 billion KRW on KOSPI and 20 billion KRW on KOSDAQ until June 30, 2027, and 50 billion and 30 billion KRW after that. The test for a share price below 1,000 KRW started on July 1, 2026 | KOSPI listing regulation, Articles 47 to 49, and its addenda of July 9, 2025 and May 13, 2026. KOSDAQ listing regulation, Articles 53, 54 and 56, and its addendum of May 13, 2026 |
| Liquidation trading lasts seven trading days, unless KRX decides otherwise. The limit on the day's price does not apply to these stocks, and orders fill together every 30 minutes | KOSPI listing regulation, Article 9. KOSPI rule, Article 20(3). KOSPI detail, Article 56. KOSDAQ listing regulation, Article 23. KOSDAQ rule, Article 23(2). KOSDAQ detail, Article 28 |
| Only members can trade on KRX, and customers place orders through them | KOSPI rule, Articles 2 and 77 |
| Foreigners together may own up to 49% of KT and 40% of KEPCO. At KEPCO, one investor may own up to 3%. In April 2026, 31 companies had a limit set by law | [FSS and KOFIA guidebook, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=268) |
| Korea allows sales of borrowed shares under set conditions. A foreign omnibus account cannot be used for them, because the Korean broker cannot check them for each client | KOSPI rule, Article 17(2). KOSDAQ rule, Article 9-2(2). [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |

## Used in the PRDs and the market guide

### What Alpaca has and plans

| Fact | Source |
|---|---|
| Alpaca plans to add Korean and Saudi stocks in the coming months | [Alpaca, December 2, 2026](https://alpaca.markets/blog/alpaca-launches-uk-stocks-and-ucits-etfs/) |
| Alpaca's data on trading days and hours has covered KRX since December 3, 2026 | [Alpaca changelog](https://docs.alpaca.markets/us/changelog/2026-12-03-calendar-markets-c195d7e) |
| Alpaca has more than 300 partners in over 60 countries, as of December 2026 | [About Alpaca](https://alpaca.markets/about) |
| Its customers include broker-dealers, investment advisors, wealth managers, hedge funds and crypto exchanges | [Alpaca Broker API](https://alpaca.markets/broker-api), [About Alpaca](https://alpaca.markets/about), [Alpaca, July 2026](https://alpaca.markets/blog/alpaca-raises-135-million-to-scale-agent-first-brokerage-infrastructure-for-tokenized-markets-and-ai-native-financial-services) |
| Its CEO calls South Korea "a priority market," and the company says that South Korea "has become a focus of our growth this year." Alpaca and Dunamu, which runs the crypto exchange Upbit, signed a memorandum to explore the trading and clearing of US stocks for Koreans | [Alpaca, December 29, 2026](https://alpaca.markets/blog/alpaca-signs-mou-with-dunamu-to-explore-us-market-access-in-south-korea/) |
| For US stocks, OmniSub gives each partner one omnibus account at Alpaca and a sub-account for each client. Trades are copied from one to the other automatically | [Alpaca OmniSub guide](https://docs.alpaca.markets/us/docs/omnisub.md) |
| A market is switched on for each account, with names such as `hk_equity` and `ksa_equity` | [Alpaca global stocks guide](https://docs.alpaca.markets/us/docs/global-stocks), [Alpaca Saudi guide](https://docs.alpaca.markets/us/docs/global-stocks-xsau.md) |
| The guide for non-US stocks says how long orders last, what happens when a market is closed, what Alpaca charges, and which corporate actions it supports | [Alpaca global stocks guide](https://docs.alpaca.markets/us/docs/global-stocks) |
| Hong Kong stocks started with regular hours only, without fractional shares, and only for partners whose access Alpaca has turned on | [Alpaca, December 1, 2026](https://alpaca.markets/blog/alpaca-enables-hong-kong-stocks) |
| Alpaca shows balances for its global stocks in euros, pounds, Hong Kong dollars and Saudi riyals. It offers fractional shares in Germany and the Netherlands, and in London only for ETFs | [Alpaca global stocks guide](https://docs.alpaca.markets/us/docs/global-stocks) |
| Alpaca says that fractional shares are "coming soon" for Hong Kong | [Alpaca, December 1, 2026](https://alpaca.markets/blog/alpaca-enables-hong-kong-stocks) |
| For Hong Kong stocks, Alpaca sends `lot_size`, the smallest number of shares. Its guide does not mention price steps or a daily range | [Alpaca global stocks guide](https://docs.alpaca.markets/us/docs/global-stocks) |
| For crypto, Alpaca sends `price_increment`, `min_order_size` and `min_trade_increment`. Its reference marks all three as crypto only | [Alpaca assets reference](https://docs.alpaca.markets/us/reference/get-v2-assets-1.md) |
| Alpaca's live data for markets outside the US has no messages about trading stops, and no upper and lower price limits | [Alpaca market data v3](https://docs.alpaca.markets/us/docs/real-time-stock-data-v3) |
| Its live data for US stocks has both | [Alpaca US stock data](https://docs.alpaca.markets/us/docs/real-time-stock-pricing-data) |
| Alpaca rejects a US limit price with too many decimals | [Alpaca order guide](https://docs.alpaca.markets/us/docs/orders-at-alpaca.md) |
| The error for this has the code 42210000 | [Alpaca order guide](https://docs.alpaca.markets/us/docs/orders-at-alpaca.md) |
| Two different mistakes, a price of $150.001 and a `gtc` order for 1.5 shares, both came back with that code. An order with both mistakes got only the message about the price | My test with an Alpaca paper account, December 29, 2026. [examples/paper_test.py](../examples/paper_test.py) repeats it |
| None of the 14,457 US stocks and funds in the asset list has a field for the price step or for the smallest number of shares. Bitcoin's data has `price_increment` | The same account, December 29, 2026 |

### How other markets work

| Fact | Source |
|---|---|
| A US stock at $1 or more has a price step of one cent. A new step of half a cent for some stocks is postponed until November 2027 | [Alpaca order guide](https://docs.alpaca.markets/us/docs/orders-at-alpaca.md), [SEC order, 2026](https://www.sec.gov/files/rules/exorders/2026/34-105656.pdf) |
| In the US, a price band of 5%, 10% or 20% follows the average price of the last five minutes for most stocks. If a price stays at the band for 15 seconds, the stock is paused for five minutes. At night, the band is a fixed 20% | [SEC investor bulletin](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/measures), [FINRA](https://finra.org/investors/insights/guardrails-market-volatility) |
| Hong Kong has its own price steps, which depend on the price | [HKEX](https://www.hkex.com.hk/services/trading/securities/overview/trading-mechanism/reduction-of-minimum-spreads) |
| Hong Kong has no daily price limit | [IFEC, Hong Kong](https://ifec.org.hk/web/en/financial-products/investment/stock/stockconnect/all-about-the-shanghai-and-shenzhen-stock-markets.html) |
| In Japan, domestic stocks trade in units of 100 shares. The daily limit is a number of yen that depends on the base price, such as 500 yen for a price from 2,000 to below 3,000 yen. The price step depends on the price, and stocks in the TOPIX 500 index have smaller steps. From March 1, 2027, the step will depend on how actively a stock trades and no longer on the index | [JPX on trading units](https://www.jpx.co.jp/english/equities/trading/domestic/03.html), [on price limits](https://www.jpx.co.jp/english/equities/trading/domestic/06.html), [on price steps](https://www.jpx.co.jp/english/equities/trading/domestic/07.html) |
| In Taiwan, stocks trade in units of 1,000 shares, and smaller orders have their own rules. A stock can move 10% a day. There are six price steps, from 0.01 to 5 Taiwan dollars | [Taiwan Stock Exchange](https://www.twse.com.tw/en/products/system/trading.html), [Taipei Exchange](https://www.tpex.org.tw/en-us/mainboard/trading/rules/system.html) |
| In Saudi Arabia, most stocks can move up to 10% a day. New stocks can move 30% on each of their first three days | [Sahm Capital](https://www.sahmcapital.com/education/article/rules-for-trading-in-the-saudi-arabia-stock-market/2/saudi-stocks-basics), [Argaam](https://www.argaam.com/en/article/articledetail/id/1417019) |
| In Saudi Arabia, each client has to be registered with the local depository first | [Alpaca Saudi guide](https://docs.alpaca.markets/us/docs/global-stocks-xsau.md) |
| Saudi Arabia allows no short sales and no margin orders. `gtc` and `opg` orders "are accepted and then rejected by the venue" | [Alpaca Saudi guide](https://docs.alpaca.markets/us/docs/global-stocks-xsau.md) |

### The Korean market

| Fact | Source |
|---|---|
| There were 53,372 two-minute price pauses from January to October 2026. The whole KOSPI market was stopped by a circuit breaker 11 times in 2026, up to early November | [eToday](https://etoday.co.kr/news/view/2644023), [eToday](https://www.etoday.co.kr/news/view/2644976) |
| This makes about 264 price pauses per trading day: 53,372 divided by 202 trading days | My calculation |
| A circuit breaker starts at its first level when KOSPI has been at least 8% below the previous close for one minute | [KRX circuit breakers](https://global.krx.co.kr/contents/GLB/06/0602/0602010204/GLB0602010204T2.jsp) |
| Every sale of a stock is taxed at 0.20% in 2026, in KOSPI and in KOSDAQ. For KOSPI, most of this (0.15 points) is formally a separate tax for rural areas | [Tax Times](https://www.taxtimes.co.kr/news/article.html?no=272624) |
| Korea takes 22% of a dividend paid to a foreign investor: 20%, plus a local tax of 2% | [Deloitte, 2026](https://www.deloitte.com/content/dam/assets-shared/docs/services/tax/2026/dttl-tax-koreahighlights-2026.pdf), [PwC](https://taxsummaries.pwc.com/republic-of-korea/corporate/withholding-taxes) |
| KOSPI companies that paid a dividend for 2025 paid 2.63% of the price of a common share on average | [ET News, from KRX data, April 2026](https://www.etnews.com/20260420000290) |
| On $10,000 of stocks, 2.63% is $263. The difference between 22% and 15% of that is about $18 | My calculation |
| Korean law treats a share as one piece. Korean brokers offer fractional shares through a trust, which holds the share and issues certificates for its parts | [FSC, September 2021](https://fsc.go.kr/eng/pr010101/76533) |
| Each Korean broker sets its own commission, has to publish it, and can charge it when a trade settles | KOSPI rule, Article 100. The KOSDAQ rule says the same |
| KRX charged 0.0023% of a trade until December 2025. It then cut the fee for two months, to 0.00134% for limit orders and 0.00182% for market orders. I did not find the rate for December 2026 | [Kukinews, December 2025](https://www.kukinews.com/article/view/kuk202512150002) |
| For its global stocks, Alpaca lists stamp duties, levies and exchange fees in each partner's fee schedule, and includes an estimate in the buying power for a buy | [Alpaca global stocks guide](https://docs.alpaca.markets/us/docs/global-stocks) |
| For US stocks, clients can vote and can choose to take part in events such as rights offerings. Alpaca charges $100 per client for each such event. For its global stocks, neither is supported | [Alpaca on voting](https://alpaca.markets/support/do-fractional-shares-retain-voting-rights-shareholders-of-fractional-shares-have-voting-rights-their-experience-is-identical-to-that-of-full-share-position-holders-all-votes-of-fraction), [Alpaca on voluntary corporate actions](https://docs.alpaca.markets/us/docs/voluntary-corporate-actions), [Alpaca global stocks guide](https://docs.alpaca.markets/us/docs/global-stocks) |
| The holder of a Korean omnibus account can vote, also in different ways for different clients, and can receive new shares and dividends and divide them among its clients | [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |

### Foreign investors in Korea

| Fact | Source |
|---|---|
| Foreign investors held Korean stocks worth 1,692.6 trillion KRW at the end of November 2026, or 33.0% of the market | [Kyunghyang Shinmun, from FSS data](https://khan.co.kr/article/202612180741001) |
| From January to November 2026, they sold 259.9 trillion KRW more than they bought | [ET News, from FSS data](https://etnews.com/20261217000319) |
| Korea ended the registration of foreign investors on December 14, 2023 | [FSC, June 2023](https://fsc.go.kr/eng/pr010101/80123?curPage=1) |
| Since January 2026, any foreign securities firm may open an omnibus account | [Korea Herald](https://www.koreaherald.com/article/10734597) |
| Before that, only a subsidiary or a major shareholder of a Korean financial firm could open one. With an omnibus account, clients can trade without an account at a Korean broker | [FSC, November 2025](https://fsc.go.kr/eng/pr010101/85747) |
| Interactive Brokers started with Samsung Securities in May 2026 | [Interactive Brokers, May 2026](https://www.interactivebrokers.com/en/general/about/mediaRelations/5-7-26.php). The name of the Korean broker is from [Bizwatch, November 2026](https://news.bizwatch.co.kr/article/market/2026/11/12/0049) |
| From the end of April to November 12, 2026, trades through Samsung's omnibus account for Interactive Brokers came to about 60 trillion KRW. Thousands of foreign investors used it each day. Samsung Securities says that buying in this account continued while foreign investors as a whole sold | [Bizwatch, November 2026](https://news.bizwatch.co.kr/article/market/2026/11/12/0049) |
| Webull opened Korean stocks to its clients in Hong Kong on November 23, 2026, through an omnibus account at Meritz Securities. The two had signed a memorandum in November 2025 and a contract in February 2026 | [Financial Today, November 2026](https://www.ftoday.co.kr/news/articleView.html?idxno=370646), [eToday, May 2026](https://www.etoday.co.kr/news/view/2582367) |
| Webull charges from 0.08% of a trade and no platform fee. It also has a partnership with another Korean broker, Kiwoom Securities, signed on February 12, 2026 | [Finance Magnates, November 2026](https://www.financemagnates.com/forex/brokers/webull-opens-korean-stocks-to-hong-kong-clients-four-months-after-futu/), [News2day, February 2026](https://www.news2day.co.kr/article/20260213500199) |
| At Interactive Brokers, individuals had 64% of the accounts, 37% of client equity and 54% of commissions in the third quarter of 2021. The rest came from hedge funds, proprietary trading firms, financial advisors and introducing brokers. I found no newer split | [Earnings call, October 2021](https://stockanalysis.com/stocks/ibkr/transcripts/6323-q3-2021/) |
| Alpaca's own clients trade US stocks, ETFs, options and crypto through its Trading API. Foreign companies with a US listing are among the stocks, and SK hynix on Nasdaq is one of them | [Alpaca for individuals](https://alpaca.markets/algotrading). SK hynix is from my paper account at Alpaca, December 29, 2026 |
| Alpaca announced its German, London and Hong Kong stocks for broker partners, through its Broker API. I found no page that offers them to its own clients, and an individual paper account has none of them | [Germany, July 2026](https://alpaca.markets/blog/alpaca-launches-german-equities-trading-via-deutsche-borse-xetra-for-broker-partners/), [London, December 2026](https://alpaca.markets/blog/alpaca-launches-uk-stocks-and-ucits-etfs/), [Hong Kong, December 2026](https://alpaca.markets/blog/alpaca-enables-hong-kong-stocks). Paper account, December 29, 2026 |
| Alpaca's customers include investing apps such as Midas, Dime! and GoTrade, and also hedge funds and trading firms. Webull's logo is on Alpaca's home page. Alpaca does not publish how much each group trades | [Alpaca's home page](https://alpaca.markets/), [Alpaca Broker API](https://alpaca.markets/broker-api) |
| 60 trillion KRW in about six and a half months makes about 110 trillion KRW, or roughly $80 billion, in a year | My calculation |
| How much Alpaca's clients would trade (1% to 10% of what those of Interactive Brokers trade), how much of a trading fee Alpaca keeps (0.02% to 0.04%) and what the team costs ($1 million a year) | My assumptions. I found no public number |
| A member of KRX needs a Korean license for investment trading or brokerage. A member for stocks only needs at least 10 billion KRW of capital | [KRX member qualifications](https://global.krx.co.kr/contents/GLB/01/0102/0102070100/GLB0102070100.jsp) |
| Koscom, a company in the KRX group, sells the licenses for KRX's live prices | [KRX data](https://data.krx.co.kr/contents/RDC/DATAINFO/sub/realtime.jsp) |
| Futu started with Hana Securities on July 27, 2026 | [eToday](https://www.etoday.co.kr/news/view/2607715), [Finance Magnates, November 2026](https://www.financemagnates.com/forex/brokers/webull-opens-korean-stocks-to-hong-kong-clients-four-months-after-futu/) |
| Interactive Brokers announced more than 2,700 Korean securities at the start, and Futu more than 2,700 KOSPI and KOSDAQ stocks. Another page of Interactive Brokers says more than 1,800. Webull opened both markets, KOSPI and KOSDAQ, and gave no number | [Interactive Brokers, May 2026](https://www.interactivebrokers.com/en/general/about/mediaRelations/5-7-26.php), [Interactive Brokers on KRX](https://www.interactivebrokers.com/en/trading/krx-exchange.php), [Webull, November 2026](https://technode.global/prnasia/webull-hk-launches-korean-stock-trading/), [Finance Magnates, November 2026](https://www.financemagnates.com/forex/brokers/webull-opens-korean-stocks-to-hong-kong-clients-four-months-after-futu/) |
| Interactive Brokers added Nextrade at the start of July 2026. It sends each order to the venue with the better price, KRX or Nextrade. Nextrade is open from 08:00 to 20:00 in Seoul, with short breaks | [Interactive Brokers](https://www.interactivebrokers.com/en/trading/nextrade.php), [Seoul Economic Daily, July 2026](https://en.sedaily.com/finance/2026/07/02/morgan-stanley-merrill-lynch-join-koreas-nxt-alternative) |
| Nextrade opened on March 4, 2025. It trades 598 stocks in December 2026 and 630 from January 2027. KRX lists more than 2,600 | [Hankyung, February 2025](https://www.hankyung.com/article/2025022615816), [Korea Economic TV, December 2026](https://www.wowtv.co.kr/NewsCenter/News/Read?articleId=A202612240159), [Seoul Economic Daily, September 2026](https://m.sedaily.com/article/20095241) |
| Foreign investors made up 19.18% of the trading on Nextrade from December 7 to 11, 2026, and 13.97% in July | [Seoul Economic Daily, December 2026](https://m.sedaily.com/article/20126563) |
| The Korean broker and the foreign broker sign a contract first, and then open the custody account and the omnibus account. The guidelines say what the contract must contain | [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |
| The Korean broker checks the license that the foreign broker holds at home. For a US firm, the examples are FINRA and SEC records. The guidelines do not ask for a Korean license | [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |
| In an omnibus account, the tax on a dividend is taken at the full rate for foreigners, because the account is in the foreign broker's name. The client with a right to a lower treaty rate, or the firm that paid the dividend, can claim the difference back afterwards | [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |
| Under the tax treaty between Korea and Singapore, Korea may take at most 15% of a dividend from a small investor. This includes the local tax | [Tax treaty, Articles 2 and 10](https://www.iras.gov.sg/irashome/uploadedFiles/IRASHome/Quick_Links/Singapore-Korea%20DTA%20(Ratified)(17%20Dec%202019).pdf) |
| Clients must be told that their identity may go to Korean regulators, and they must agree | [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |
| The foreign broker can send client orders one by one, or add up all buys and all sells of a stock. The won for them can come from a custodian, another bank or a registered foreign institution | [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |

### One account, many clients

An omnibus account is one account that many foreign clients share. These rules decide what happens to all of them when one client
causes a problem.

KRX applies the rules to an account, or to the customer who places the order. An omnibus account is opened in the name of the
foreign broker, so I read "the customer" as the foreign broker. I found no public answer from KRX, the FSC or the FSS on what this
means for the clients behind the account, so the effect on them is my own reading.

| Fact | Source |
|---|---|
| The Korean broker must open an account with the customer before it takes an order. The rule does not define the customer in words | KOSPI rule, Articles 2 and 77 |
| Normally an account is in the name of the person the trades are for. An omnibus account is an exception, in the foreign broker's name | [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |
| If a customer does not pay for a buy, the customer has to pay for every buy in full and in cash before the order, for 30 days. If a customer does not deliver sold shares, every sale needs the shares first, for 120 days | KOSPI rule, Article 89(1). KOSDAQ rule, Article 42(5) |
| These two measures follow the customer and not the single account. They also apply to a customer who did not pay or deliver at another Korean broker | KOSPI rule, Article 89(1) |
| They do not apply if the unpaid amount is 100,000 KRW or less, or if the Korean broker accepts that the customer was not at fault | KOSPI rule, Article 89(2) |
| Normally, a customer who sells only has to own the shares at the time of the order and hands them over by settlement day. Shares that were bought but have not settled yet count as owned, and so do shares that are confirmed to be at another custodian | KOSPI rule, Articles 17(1) and 96(4) |
| The Korean broker can stop trading in an omnibus account if the foreign broker does not hand over client records | [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |
| Some orders are treated as a sign of unfair trading: large orders with little chance of filling, orders that are changed and cancelled again and again, and trades with oneself | Surveillance rule, Article 4 |
| The Korean broker must watch for such orders, and warn the customer or refuse its orders | Surveillance rule, Article 6. Surveillance detail, Articles 2-2 and 3-8 |
| The foreign broker needs its own system for refusing a client's suspicious orders. The Korean broker checks regularly that it works | [KOFIA guidelines, April 2026](https://kofia.or.kr/brd/m_52/view.do?seq=262) |
| Algorithmic trading means that a system decides, creates and sends orders by fixed rules, with no person involved. The Korean broker must report an account that does this to KRX without delay | KOSPI rule, Articles 2 and 104-2 |
| High-speed algorithmic trading is a separate category with its own registration. It means that the client's order system stands in the Korean broker's data center or in the same building. An order sent through Alpaca's API from abroad does not fit this description | KOSPI rule, Articles 2 and 104-3 |
| In an emergency, the broker can ask KRX to cancel every order of such an account and block new ones, for at least 10 minutes | KOSPI rule, Article 104-2. KOSPI detail, Article 130-2 |
| For derivatives, the Korean broker reports each client in an omnibus account who trades by algorithm, and the omnibus account then counts as reported too. The rules for stocks have no such article | Derivatives detail, Article 114-5(3) |
| Every order sent to KRX says whether it comes from an omnibus account and whether an algorithm made it | KOSPI detail, Article 12(1) |
| A sidecar holds program trades for five minutes and leaves all other orders alone. It holds buys after a rise and sells after a fall. The held orders then join in the order in which they arrived. It can start once a day, from five minutes after the open until 40 minutes before the close | KOSPI rule, Article 16. KOSDAQ rule, Article 13 |
| For KOSPI, a sidecar starts when KOSPI 200 futures have been 5% above or below their base price for one minute. For KOSDAQ, KOSDAQ 150 futures have to move 6% and the KOSDAQ 150 index 3% | KOSPI rule, Article 16. KOSDAQ rule, Article 13 |
| A program trade is either index arbitrage, or one investor's trade in many stocks at the same time: 15 or more in KOSPI, 10 or more in KOSDAQ. Buys and sells are counted separately, and stocks traded on Nextrade count too. The Korean broker marks such orders | KOSPI rule, Article 2. KOSPI detail, Articles 6-5 and 12(1). KOSDAQ rule, Article 2. KOSDAQ detail, Article 2(10) |
| In 2026, up to December 4, there were 64 sidecars in KOSPI and 42 in KOSDAQ | [eToday, December 2026](https://www.etoday.co.kr/news/view/2657069) |
| Interactive Brokers offers API access for algorithmic trading in Korean stocks. It works with Samsung Securities through an omnibus account | [Interactive Brokers](https://www.interactivebrokers.com/en/trading/krx-exchange.php), [Bizwatch, October 2026](https://news.bizwatch.co.kr/article/market/2026/10/20/0027) |
| A foreigner may open more than one trading account if the Korean broker confirms the need | FSC regulation, Article 6-15, in the [FSS and KOFIA guidebook](https://kofia.or.kr/brd/m_52/view.do?seq=268) |
| KRX can give relief for a very large mistaken trade. Among other conditions, the loss has to be 10 billion KRW or more, the price has to be more than 10% off, and all the mistaken trades have to fall within 30 minutes. Trades in an auction do not qualify. The broker has to apply within 30 minutes of the mistake, and KRX decides by 17:00 on the next trading day. KRX does not cancel the trade. It moves the settlement price to 10% above the earlier price for a mistaken buy, or 10% below it for a mistaken sale | KOSPI rule, Article 28-2. KOSPI detail, Articles 47-2 to 47-4. KOSDAQ rule, Article 27-2 |
| To receive a dividend, an investor must buy at least two trading days before the record date. The ex-date is one trading day before the record date | KOSPI detail, Article 132 |

## Used in the Korea plan

### The three businesses

| Fact | Source |
|---|---|
| Eugene Investment & Securities will execute the orders, hold the shares, settle the trades and run the omnibus account. The work starts with foreign investors. Foreign stocks for Korean investors are under review | [Insight Korea, July 2026](https://www.insightkorea.co.kr/news/articleView.html?idxno=249644) |
| Daishin Securities signed on July 1, 2026. Its agreement is mainly about Korean stocks for foreigners, through an omnibus account. Daishin also plans to work with Alpaca on US stocks for Koreans | [Korea Economic TV](https://www.wowtv.co.kr/NewsCenter/News/Read?articleId=A202607060121), [Asia Business Daily](https://view.asiae.co.kr/en/article/2026070609082708852) |
| Eugene Investment & Futures signed on October 27, 2026. The work starts with options | [Alpaca](https://alpaca.markets/blog/alpaca-partners-with-eugene-investment-futures-to-expand-access-to-korean-derivatives/) |

### Korean derivatives

| Fact | Source |
|---|---|
| Alpaca offers options on four US indexes: SPX, XSP, VIX and DJX. They can be exercised only on their last day, pay out in cash, and are switched on for each account. An account at Level 2 may buy calls and puts, and may also sell puts that are covered by cash | [Alpaca index options guide](https://docs.alpaca.markets/us/docs/index-options.md), [Alpaca options levels](https://docs.alpaca.markets/us/docs/options-trading-overview) |
| KRX's product page gives the value of one point, the price limits, the last trading days, the hours and the largest position for KOSPI 200 options | [KRX product page](https://global.krx.co.kr/contents/GLB/02/0201/0201040202/GLB0201040202.jsp) |
| The price step of a standard contract is 0.01 points below a price of 10 points, and 0.05 from there. For the mini, it is 0.01 below 3 points, 0.02 from 3 and 0.05 from 10 | Derivatives detail, Article 6-2 |
| Options that expire every week exist for the standard contract and not for the mini | Derivatives detail, Article 5-4 |
| In an omnibus account, the margin and the position limit are calculated for each client. The margins are then added up | Derivatives detail, Article 114-5 |
| The Korean broker must file a new omnibus account with KRX within 20 minutes after the day session closes at 15:45, on the trading day before the account is used. A trade at night belongs to the next trading day | Derivatives detail, Article 114-3 |
| The clients behind the account must be foreigners who do not live in Korea. The Korean broker gives each one a 12-digit code. The foreign broker must come from a country in one of two international groups against money laundering, FATF or APG | Derivatives detail, Articles 114-2 and 114-3 |
| One point of the mini contract is worth 50,000 KRW, and the mini also trades at night | [KRX night session guide](https://open.krx.co.kr/contents/OPN/01/01041401/Guide_to_Night_Session_in_KRX_Derivatives_Market.pdf) |
| For 2027, 19 firms have agreed to quote prices in the mini options (market makers) | [eToday, December 2026](https://www.etoday.co.kr/news/view/2665105) |
| The night session for KOSPI 200 futures averaged 4.9 trillion KRW per night in December 2025 and 14.6 trillion KRW from May 1 to 7, 2026. These figures count buys and sells | [Seoul Economic Daily, May 2026](https://www.sedaily.com/article/20042111) |
| A contract does not trade at night on its last day. Position limits count day and night together | [KRX night session guide, April 2025](https://global.krx.co.kr/contents/GLB/02/0201/0201041003/Guide_to_Night_Session_in_KRX_Derivatives_Market.pdf) |
| Foreign brokers have been able to use omnibus accounts for derivatives since June 26, 2017 | [Edaily](https://edaily.co.kr/News/Read?mediaCodeNo=257&newsId=01640006615925312) |
| Clients have to deposit margin before the order, except for certain institutions. The Korean broker can ask for the name, nationality, address and trades of each client behind an omnibus account | [Shinhan Securities account terms, May 2026](https://file.shinhansec.com/filedoc/clause/y_24.pdf) |
| In the US, KRX options may be offered only to large institutions with experience in US options. KRX may not give US persons direct electronic access | [SEC no-action file, September 2018](https://www.sec.gov/files/divisions/marketreg/mr-noaction/2018/korea-exchange-091818-qib.pdf) |
| The CFTC, the US derivatives regulator, revoked its certification of KOSPI 200 futures and mini KOSPI 200 futures on July 22, 2026. The certification had let ordinary US investors trade them | [CFTC list of foreign futures](https://cftc.gov/IndustryOversight/IndustryFilings/ForeignOrganizationProducts), checked December 29, 2026 |
| US law treats an index as narrow when one company makes up more than 30% of it, or the five largest more than 60%. In June 2026, the five largest made up 65.58% of the KOSPI 200. Ordinary US clients then lose access to the futures, and large institutions keep it through a registered broker | [Yonhap Infomax, June 2026](https://kbthink.com/news-list/view.html?newsId=20260624080958153), [SEC order, June 2009](https://www.sec.gov/file/34-60194) |
| The same change happened in February 2024. The KOSPI 200 counted as broad again from February 6, 2025 | [CFTC Letter 25-03](https://www.cftc.gov/csl/25-03/download) |

### US stocks for Korean investors

| Fact | Source |
|---|---|
| Alpaca executes US stock orders for SBI Securities | [Alpaca, November 2025](https://alpaca.markets/blog/alpaca-launches-us-stock-execution-service-for-sbi-securities-japans-largest-online-brokerage/) |
| Alpaca's overnight trading runs from 20:00 to 04:00 in New York. Before the exchanges joined, US stocks traded at night only on ATSs: Blue Ocean, Bruce and Moon | [Alpaca 24/5 guide](https://docs.alpaca.markets/us/docs/245-trading.md), [Alpaca guide to overnight exchanges](https://docs.alpaca.markets/us/docs/nms-exchanges-235-overnight-dec-6-2026) |
| Since December 6, 2026, five US exchanges also trade at night. They are closed from 20:00 to 21:00 in New York, while the ATSs stay open. Partners cannot choose a venue, and usually see only the firm that handled the order. Prices from exchanges and from ATSs come separately | [Alpaca guide to overnight exchanges](https://docs.alpaca.markets/us/docs/nms-exchanges-235-overnight-dec-6-2026) |
| Korean investors held about $197.5 billion of US stocks in September 2026, in data up to September 21 | [SBS Biz, from KSD data](https://biz.sbs.co.kr/amp/article/20000336701) |
| Shinhan, a large Korean broker, offers one order that stays valid across all US sessions | [Economist Korea, December 2026](https://economist.co.kr/article/view/ecn202612030059) |
| Alpaca takes orders by FIX. It also has an account for institutions in which shares are delivered against payment (DVP) | [Alpaca for broker-dealers](https://alpaca.markets/broker-dealers), [Alpaca DVP account agreement](https://files.alpaca.markets/disclosures/Alpaca+DVP+Account+Application+&+Agreement.pdf) |
| Bruce, an ATS, ran its first weekend session in December 2026 | [MTN, December 2026](https://news.mtn.co.kr/article/2026121516165664644) |
| Alpaca describes its account models for broker-dealers on two pages | [Alpaca for broker-dealers](https://alpaca.markets/broker-dealers), [OmniSub](https://docs.alpaca.markets/us/docs/omnisub.md) |
| When a Korean buys a US stock, the Korean broker changes the currency and deposits the shares with the Korea Securities Depository (KSD). KSD chooses the custodian abroad | [Shinhan Securities disclosure, September 2026](http://file.shinhansec.com/filedoc/clause/k_3.pdf) |
| A paper by KSD staff explains the law behind this deposit rule, the daily deadline of 21:00 in New York, and how fractional shares work | [KSD staff paper, 2024](https://smallake.kr/wp-content/uploads/2024/01/%EC%99%B8%ED%99%94%EC%A6%9D%EA%B6%8C-%ED%88%AC%EC%9E%90%EC%A7%80%EC%9B%90-%EC%84%9C%EB%B9%84%EC%8A%A4-%ED%98%84%ED%99%A9-%EB%B0%8F%EB%B0%9C%EC%A0%84-%EB%B0%A9%ED%96%A5.pdf). The authors' views, not KSD's |
| A Korean broker that offers US trading during the Korean day needs at least two routes and a way to reverse failed trades. In August 2024, Blue Ocean cancelled about 633 billion KRW of orders in about 90,000 accounts. Some clients still could not trade after the US market had opened | [Bizwatch, September 2025](https://news.bizwatch.co.kr/article/market/2025/09/24/0017), [Blockmedia, August 2024](https://www.blockmedia.co.kr/archives/642225) |
| When DriveWealth had an outage in October 2025, five Korean firms were hit according to one source and six according to another. Daishin is on both lists. All of the firms had more than one US broker. One source says that trading was back to normal within 10 minutes. The other says that most firms had recovered by about 23:00 in Seoul, half an hour after the outage began. Toss has a licensed US broker in its group | [Kukinews](https://www.kukinews.com/article/view/kuk202510100109) and [Bizwatch](https://news.bizwatch.co.kr/article/market/2025/10/10/0038), October 2025 |
| The FSS told firms in June 2026 what to check at their US brokers. In August, it found a firm that sent about 99% of its orders to one of them | [Green Economy, August 2026](https://www.greened.kr/news/articleView.html?idxno=347198) |
| A foreign broker that works from abroad through a Korean broker is not treated as running an investment business in Korea. If its clients live in Korea, this is true only as long as it does not approach them or advertise to them. This is my reading and not legal advice | [Enforcement Decree of the Capital Markets Act, Article 7(4)6, in force December 9, 2026](https://www.law.go.kr/LSW//lsLawLinkInfo.do?lsJoLnkSeq=1000932160&chrClsCd=010202) |
| Alpaca sends a message when a US trade is cancelled or corrected | [Alpaca trade events](https://docs.alpaca.markets/us/reference/subscribetotradev2sse.md) |
| Alpaca's support page lists 16 local currencies, and won is not one of them | [Alpaca support](https://alpaca.markets/support/local-currency-trading-faq) |

## Older sources that say something else

A reader who checks these facts may find older pages with different numbers. These are the ones I know of.

- The [FSC guidelines of November 2025](https://fsc.go.kr/eng/pr010101/85747) say the omnibus report is
  monthly. The 2026 amendment made it quarterly.
- The [KRX night session guide of April
  2025](https://global.krx.co.kr/contents/GLB/02/0201/0201041003/Guide_to_Night_Session_in_KRX_Derivatives_Market.pdf)
  gives 15:45 to 16:15 for the filing of an omnibus account. The rule now allows 20 minutes, so until 16:05.
- An undated
  [KRX trading guide](https://global.krx.co.kr/contents/GLB/01/0109/0109000000/guide_to_trading_in_the_korean_stock_market.pdf)
  still shows smaller price steps for KOSDAQ. They ended in January 2023.

## Open questions

I could not settle these points from public sources. For each one, this is what the documents or the tools assume for now.

1. **Is a whole omnibus account reported when one client trades by algorithm?** I assume yes. The rule for stocks says to report
   the account, and it has no article about the clients inside one. I found no public answer from KRX, so the Korean broker
   should confirm it.
2. **Which codes does the report use for a client's country and investor type?** The official form takes them from the manual of
   the regulator's reporting system (FIMS), which I did not find in public. The tool writes plain values such as `SG` and
   `INDIVIDUAL` until someone has the list.
3. **Which quarter does a trade belong to?** The tool goes by the day of the trade. A trade on December 30 is therefore in the
   fourth quarter, even though it settles in January.
4. **What if the 10th, the due date of the report, is not a business day?** I did not find a rule for this. To be safe, the tool
   also shows the last trading day before it.
5. **Who stops short sales?** They are not allowed in an omnibus account, but the order checker does not know which shares a
   client owns. So the foreign broker has to stop them in its own system.
6. **What is the market code for KOSDAQ?** Alpaca's [market clock](https://docs.alpaca.markets/us/reference/clock-2) lists `KRX`
   and `XKRX` for Korea, and nothing for KOSDAQ. The tool uses `XKOS`, the international standard code. If someone mixes up the
   two markets, it suggests the right one.
7. **Do orders from different clients in an omnibus account count as one program trade?** The rule speaks of one investor who
   trades 15 or more KOSPI stocks at once, and it does not mention omnibus accounts. The tools do not cover program trades, and
   the Korean broker should confirm how it marks these orders.
