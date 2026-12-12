# Research figure gallery

### Research architecture

![Research architecture](figures/png/01.png)

Funding enters the objective; admissibility depends on capital, liquidity and modeled stress loss. CSA carry remains unidentified.

### Coverage and observation counts

![Coverage and observation counts](figures/png/02.png)

Bars show endpoints. Holidays and publication calendars account for within-range gaps. Credit spread availability limits joint replay.

### Risk-factor dynamics

![Risk-factor dynamics](figures/png/03.png)

Changes span adjacent common dates and may bridge holidays. Standardization facilitates comparisons across different units.

### Empirical dependence

![Empirical dependence](figures/png/04.png)

A pooled correlation can mask regime shifts. Realized moves preserve dependence without imposing a Gaussian correlation model.

### Institutional coverage

![Institutional coverage](figures/png/05.png)

US consolidated disclosures span 23 reporting dates. The separately sourced CICC observations describe named entities.

### Local smile interpolation

![Local smile interpolation](figures/png/06.png)

Implied volatilities are calculated from price observations. Only training neighbors enter the fitted line. The band measures quote width.

### Volatility surface support

![Volatility surface support](figures/png/07.png)

The scatter displays observed training locations, leaving unsupported maturities and wings blank. The implementation interpolates within expiry only.

### Predicted versus observed

![Predicted versus observed](figures/png/08.png)

The identity line is a benchmark. At this scale, pricing differences are difficult to see; the spread-normalized diagnostic measures them directly.

### Bid–ask validation

![Bid–ask validation](figures/png/09.png)

The shaded band is the observed spread. Locked quotes are excluded from this normalized diagnostic.

### Pricing benchmarks

![Pricing benchmarks](figures/png/10.png)

Both methods use the same training neighbors. The earlier date independently tests a frozen procedure; it does not measure future price changes.

### Pricing error by maturity

![Pricing error by maturity](figures/png/11.png)

Each point averages one expiry. Eligibility restricts strikes to the interval from spot to 110 percent of spot.

### Normalized pricing errors

![Normalized pricing errors](figures/png/12.png)

A value above one-half places the prediction outside the quote. Near-zero widths amplify the normalized error.

### Path-dependent payoff branches

![Path-dependent payoff branches](figures/png/13.png)

Conditional terminal cash flows on USD 1,000 principal. Autocall pays earlier and is absent from the terminal branch.

### Model risk diagnostic

![Model risk diagnostic](figures/png/14.png)

Points above the diagonal underestimate loss. Red marks a full-limit breach at the selected cell; repeated holdings can overlap.

### Stress severity

![Stress severity](figures/png/15.png)

Every factor scales together. The response curve describes one synthetic book and direction.

### Error distribution

![Error distribution](figures/png/16.png)

The 224 historical moves reprice a fixed book. Most daily errors are small but the upper tail is material.

### Tail concentration

![Tail concentration](figures/png/17.png)

The largest move alone accounts for 42 percent of total absolute error; the observations are not independent tail draws.

### Five-factor waterfall

![Five-factor waterfall](figures/png/18.png)

Each bar starts at the preceding cumulative P&L. Reconciliation uses full precision across all 32 market states.

### Interaction and approximation residuals

![Interaction and approximation residuals](figures/png/19.png)

Residuals overlap. Summing them would double count components.

### Historical shock replay

![Historical shock replay](figures/png/20.png)

Observed market changes are applied to the December 2026 synthetic book. The resulting series is not a daily trading account.

### Economic profit bridge

![Economic profit bridge](figures/png/21.png)

Example is the selected row with highest funding expense. Actual collateral remuneration and legal capital charges are unobserved.

### Funding-rate sensitivity

![Funding-rate sensitivity](figures/png/22.png)

New sensitivity at fixed holdings. The 0–12 percent range is a scenario grid, not a forecast.

### Break-even funding before execution

![Break-even funding before execution](figures/png/23.png)

Divide pre-funding profit by financed liquidity. Other costs lower each threshold.

### Funding and selected annual objective

![Funding and selected annual objective](figures/png/24.png)

Equally weighted design cells repeat conditions. This is a model comparison, not an institution-level average return.

### Funding benchmark versus consolidated debt-cost proxy

![Funding benchmark versus consolidated debt-cost proxy](figures/png/25.png)

SOFR prices overnight secured borrowing. The JPMorgan proxy divides annual debt interest by average long-term debt.

### Optimal allocation phase diagram

![Optimal allocation phase diagram](figures/png/26.png)

Five-dollar grid, identical colors per book. Legend gives calls / half-call hedges / receivables. Regions describe selected integer holdings.

### Feasibility disagreement

![Feasibility disagreement](figures/png/27.png)

Red indicates a full-revaluation violation. Thirty of 153 matched cells breach.

### Overlap of all profit-maximizing holdings

![Overlap of all profit-maximizing holdings](figures/png/28.png)

Partial overlap occurs at capital 160 and loss limit 290. Both models admit the same profit-maximizing choice there.

### Liquidity-induced substitution

![Liquidity-induced substitution](figures/png/29.png)

Full model, capital 120 and limit 270. At 45 and 50, lower-capital books enter the optimal set. Annual profit stays at four dollars.

### Capital efficiency

![Capital efficiency](figures/png/30.png)

The ratio rises from 3.33 to 4 percent entirely through a smaller denominator.

### Trade-off frontier

![Trade-off frontier](figures/png/31.png)

Full limit 270 and capital at most 120. These equal-profit books exchange liquidity for capital.

### Constraint response

![Constraint response](figures/png/32.png)

Flat cells are integer optima. The two-dimensional projection avoids implying feasible fractional lots.

### Factorial design

![Factorial design](figures/png/33.png)

Averages over three stress scales and three limits. A model objective may violate the common full limit.

### Matched severity

![Matched severity](figures/png/34.png)

Product units and market baseline are fixed. End years have partial coverage.

### Breach counts under controlled replacements

![Breach counts under controlled replacements](figures/png/35.png)

Each single replacement changes one switch at the original base. Full-model selections satisfy their own limit by construction.

### Valuation-base dependence

![Valuation-base dependence](figures/png/36.png)

Market levels, FX denomination and strike reset vary jointly across blocks. Their individual effects remain unidentified.

### Institution-scale allocation

![Institution-scale allocation](figures/png/37.png)

Each point averages eight model and budget cells. These are hypothetical desk results.

### Performance trade-offs

![Performance trade-offs](figures/png/38.png)

All three holdings earn four dollars annually. Their stress and resource footprints differ.

### Evidence summary

![Evidence summary](figures/png/39.png)

The evidence supports model-validation and conditional allocation conclusions. Actual regulatory impact needs legal mapping and post-event data.