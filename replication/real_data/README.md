# Public-data virtual broker study

Research snapshot retrieved on December 12, 2026. The original experiments remain available at the repository root. Observations retain their source dates. No forward or backward filling is used. Missing dates include holidays and unpublished observations. The snapshots are current-vintage downloads; they do not reconstruct historical release vintages.

## Source registry

| Series or dataset | Unit, currency and observation convention | Role and rights |
|---|---|---|
| SP500 / JPM | Index points / USD per share, US market close, New York date | S&P index distributed via FRED / Yahoo Finance unadjusted JPM close. Observed prices. JPM excludes dividends. Vendor terms apply. |
| VIXCLS | Annualized percent, Cboe daily close | Option-implied index for approximately 30 days. Used as a volatility proxy at other tenors. Cboe terms apply. |
| DGS10 / SOFR | US Treasury constant-maturity yield / USD overnight secured rate, annual percent, US business date | Federal Reserve / New York Fed via FRED. Flat-rate and funding benchmarks. |
| BAMLH0A0HYM2 | Annual percentage-point US high-yield index spread, US close | ICE via FRED. Counterparty-spread proxy. ICE terms apply. |
| DEXHKUS | HKD per USD, New York noon reference rate | Federal Reserve. Inverted for USD reporting. |
| DCOILWTICO | USD per barrel, Cushing spot, source observation date | EIA via FRED. Daily market context. |
| Cboe DataShop sample 217 | SPXW option NBBO in index points, 15:45 New York, August 25, 2023 | Listed European options. Sample access under Cboe/OPRA terms. Only derived summaries committed. |
| SEC company facts / CICC reports | USD consolidated XBRL facts / named subsidiary financial summaries, original currencies and reporting periods | Public filings. Retain attribution. SEC accession, filing date and concept provide the source locator. XBRL page numbers are missing. CICC source links contain PDF page locators. |

The source-specific FRED series pages are at https://fred.stlouisfed.org/series/ followed by the series ID. See [FRED terms](https://fred.stlouisfed.org/legal), [Cboe product specification](https://datashop.cboe.com/option-eod-summary), [SEC filings](https://www.sec.gov/edgar/search/) and the URLs in fetch.py. Access to a series does not establish redistribution rights. Raw market and option archives are local rebuild inputs. The coverage table counts distinct source observation dates against the union calendar; it is not an exchange-session completeness score.

## Reproduction

From the repository root, download the archives outside the checkout. Replace CACHE and CONTACT below with a local directory and a contact user agent. Python 3.10+ is required; install Matplotlib for the figure.

```sh
python3 -m real_data.fetch CACHE --contact CONTACT
python3 -m real_data.pipeline CACHE/fred.zip CACHE/stock.json CACHE/sec.json
python3 -m real_data.calibrate CACHE/options.zip CACHE/fred.zip CACHE/stock.json
python3 -m real_data.experiments CACHE/fred.zip CACHE/stock.json
python3 -m real_data.illustrations CACHE/fred.zip CACHE/stock.json
python3 -m unittest
```

## Calibration and validation

The option experiment retains SPXW calls with 7 to 180 calendar days to expiry, strike/spot from 1.00 to 1.10 and positive, uncrossed quotes. Per expiry, alternate strikes train a piecewise-linear implied-volatility smile. Only bracketed intervening strikes enter validation. Fit to midpoint with the active underlying, preceding business day's SOFR, ACT/365 maturity and assumed 1.5% continuous dividend yield. Across 29 expiry slices, 694 held-out quotes give a mean absolute error of 0.0296 index points; 679 fitted prices fall within their observed NBBO. This measures same-date interpolation. A later-date option-chain test, an arbitrage-constrained surface and executable OTC quotes remain unavailable in this sample. Adjacent strikes share market conditions; 97.8% inside the spread is not a trading win rate.

The independent standardized-contract interface covers vanilla calls, deliverable FX forwards, payer IRS, equity total-return swaps, fixed-coupon notes and autocallable snowballs. Contract definitions and settlement conventions appear in contracts.py. Examples use flat curves, assumed foreign rate and dividends. The two notes use a single GBM underlying, monthly monitoring, a 75% knock-in and fixed seed. The FCN pays its 8% coupon at maturity. The snowball can autocall monthly starting in month three at the initial spot and pays accrued coupon at call. Remaining knocked-in notes bear downside at maturity. Monte Carlo standard errors measure sampling uncertainty only. These contracts are hypothetical. Check pricing identities, spot-bump convergence and joint-shock controls in the repository's pricing tests and risk audit.

## Historical stress and institutional scale

The latest common market state is December 4, 2026. The two call positions and HKD receivable form a fixed hypothetical USD book. Replay consecutive equity-close moves with all required fields. Missing required observations at an equity close break the pair. Spot, VIX and inverse FX use relative shocks; rate and spread use absolute changes. The five-factor Shapley columns reconcile to full P&L. The OAS source truncates the complete five-factor history to December 2023. Annual mean absolute approximation errors are USD 0.033, 0.074, 0.166 and 0.112 over 12, 248, 246 and 229 shocks respectively. The endpoint years are partial.

![Approximation errors by shock year](historical-errors.png)

The institution-scale experiment uses the two disclosed 2025 CICC equity balances as scale anchors, converts HKD to USD at the common date, and assumes desk capital and liquidity budgets of 0.000006% and 0.000002% of equity. These fractions and lot coefficients are researcher choices. For each shock year, constrain the worst whole-portfolio loss across that year's observed joint moves to USD 90. Enumerate the same integer books under both risk models and all four capital/liquidity switches. For the separate international group-scale comparison, apply the same equity fractions to JPMorgan consolidated equity. Estimate its average 2025 long-term funding rate from disclosed long-term debt interest expense divided by mean opening and closing long-term debt including capital leases (4.278% approximately). This accounting proxy applies only to the group example. For the two CICC examples financing assumes one year at observed SOFR on the lot-level liquidity requirement. The one-way option execution proxy is the validation sample's average quoted half-spread with a USD 1 multiplier; this 2023 proxy is assumed transferable to the synthetic 2026 book. Actual desk borrowing spreads, collateral remuneration, agreement-specific haircuts, hedge turnover and receivable execution costs remain unknown. The objective represents hypothetical annual fees less assumed hedge cost, benchmark funding and the execution proxy.

Across 96 cells the optimizer selected 12 distinct portfolios. The full-revaluation cap was breached in 0 selected rows. This differs from the earlier hypothetical shock grid. Institutions, currencies, funding, shocks and constraints differ, so the comparison does not isolate any single cause. Optimal and feasible sets, resource usage, profits, funding, transaction costs and breaches are reported separately.

## Financial coverage and outstanding evidence

The source panel includes three named CICC entities across the annual file and the new 2026 interim file, plus JPMorgan Chase & Co. consolidated financials. SEC instant observations use June and December reporting dates; duration observations require January 1 starts. For each metric and period the pipeline chooses the earliest retrieved eligible filing and records its filing date. Filing facts can subsequently be restated. The original six CICC entity-years and two interim records retain their report-specific scale. Hong Kong observations prior to 2023, some consolidated metrics, trading revenue, complete collateral balances and entity-level regulatory capital remain gaps. Subsidiary summaries are not verified Hong Kong OTC segments. No internal positions, customer data or statutory FRR estimates enter the experiment. The post-implementation milestone remains open.

## Independent quote date and controlled counterfactuals

Run the following after downloading the inputs. Sample 215 contributes its February 2, 2022 09:39 New York SPXW snapshot. It predates sample 217. This is an independent date for the frozen interpolation procedure, not a forward forecast of option levels. The selected snapshot is the SPXW-bearing file, whereas the September 2023 interval file contains SPX and AAPL roots.

```sh
python3 -m real_data.quote_audit CACHE/options.zip CACHE/intervals.zip CACHE/fred.zip CACHE/stock.json
python3 -m real_data.counterfactual CACHE/fred.zip CACHE/stock.json
```

The original method itself was linear interpolation in implied volatility. Both dates use the original eligibility rules and odd-strike holdout. Eligibility requires an observed positive uncrossed quote; its price is used to score predictions only after splitting. The prediction function accepts the held-out strike and underlying level, with prices only for the two training neighbors. No vendor IV is read and no hyperparameter is selected on held-out errors. Linear interpolation in midpoint price uses the identical neighbors. [Audit](quote-audit.csv) reports signed price-minus-mid bias, absolute midpoint error in index points, inside-spread counts, mean bid-ask width and nearest training-strike distance by expiry, width and moneyness. The sample excludes calls beyond 10% OTM. The data support local interpolation in relatively dense chains.

The controlled design fixes 40 candidate books and a USD 90 stress limit within each comparison. It crosses four binary switches: annual historical worst shock vs original synthetic shock, institution funding proxy vs no incremental funding charge, institution-scaled vs reference budgets (120 capital, 40 liquidity), and observed half-spread proxy vs zero execution cost. Original objective coefficients already embed illustrative costs. Resource switches, entity and year match the 96 public-data cells. Repeated baseline rows are design cells, not independent observations. Separately run this entire design at the original synthetic valuation base and the December 2026 public-data base. The synthetic shock preserves relative equity and FX changes and absolute volatility, rate and spread changes. Historical shocks retain the replay's relative VIX convention. Changing the valuation base also changes the reference FX denomination/level and strike; the block comparison cannot isolate these effects individually.

On the original base, the baseline produces 48 breaches in 96 cells, all among 48 Greeks decisions. Historical shocks alone reduce the count to zero. Changing budgets alone reduces it to 36; funding and execution alone leave it at 48. With historical shocks, the budget switch changes the breach count by zero, compared with minus 12 under synthetic stress. This difference-in-differences of 12 cells is a descriptive interaction. On the public-data base all 16 combinations produce zero breaches. Either changing the shock family at the old base or changing the base at the original relative shock suffices in this design. The older 30/153 grid varied the loss limit; its frequency has a different denominator. All losses are scenario or sample maximum losses; no VaR or ES confidence level is implied.

[Original base](original-base-controlled-cells.csv) and [public-data base](controlled-cells.csv) report the complete design. Compare [original-base severity](original-base-matched-severity.csv) and [public-data severity](matched-severity.csv) for identical lots. The institution budgets remain assumptions scaled to disclosed equity, and funding is a benchmark or group accounting proxy. Applicable legal-entity liquidity, product FTP and CSA terms are unverified.
