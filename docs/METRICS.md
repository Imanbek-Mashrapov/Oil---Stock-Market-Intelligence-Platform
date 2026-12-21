# Metrics

This file is the single definition of every number the app shows in Stage 1. The code in `analytics/` follows it, and the tests check the code against its worked examples.

**Sources:** SRS FR-018, FR-019 and FR-030 to FR-037, TRD 9.2 and 10, and decisions D-03, D-04, D-06 and D-09 in `REQUIREMENTS_REVIEW.md`. Rules that those documents do not settle are listed in [section 10](#10-rules-chosen-here).

**Not in Stage 1:** volatility and Dubai crude.

## Boundaries at a glance

| Question | Answer |
|---|---|
| Does the minimum of 30 count prices or returns? | **Paired returns**, after excluded pairs are dropped. With no exclusions, that takes at least **31 shared price dates**. |
| Is exactly 30 enough? | Yes. 30 is shown, 29 is not. |
| Which dates does the analysis period cover? | From the **first price used** to the **last price used**, not from the first return. |
| Is a price before the selected start date ever used? | No, not for Price Comparison or Correlation Analysis. |
| Is a value exactly at the age limit outdated? | No. It is outdated one day later. |

## 1. Rules for every metric

**Instruments and units**

| Instrument | Unit of the value |
|---|---|
| BRENT, WTI | US dollars per barrel |
| SP500, NASDAQ, VIX | Index points, never dollars |

- **Observation:** one stored price for one instrument on one date. A date without a price has no observation, and a null price counts as no observation. Two prices for the same instrument and date are a data error. Do not average them or pick one.
- **Missing dates:** never fill, carry forward or interpolate a price.
- **Date range:** the selected start and end dates are both included.
- **Shared date:** a date on which every instrument being compared has an observation.
- **Precision:** calculate with full precision and round only for display.
- **Percent:** percentages are held in percent units, so `2.5` means 2.5%.

**Display**

| Value | Format | Example |
|---|---|---|
| Price or index level | 2 decimals, thousands separator | `4,100.00` |
| Change in value | 2 decimals, always signed | `-4.10` |
| Percentage | 2 decimals, always signed | `+2.50%` |
| Rebased price | 2 decimals | `102.50` |
| Correlation | 2 decimals, signed only if negative | `0.60` |
| Counts | Whole number | `30` |
| Dates | `YYYY-MM-DD` | `2020-04-20` |
| Percentage that cannot be calculated | `n/a` | |

Zero has no sign: show `0.00`, never `-0.00` or `+0.00`.

All prices in the examples are illustrative, except WTI at -36.98 on 2020-04-20, which is the real EIA value.

## 2. Daily percentage return

The change from one available observation to the next (FR-018).

**Formula:** `return(t) = 100 × (price(t) / price(t-1) - 1)`

- `t-1` is the previous available observation, not the previous calendar day. Monday is normally compared with Friday.
- The return belongs to the later date, `t`.

| | |
|---|---|
| **Input** | One instrument's prices, sorted by date. For a pair, the prices left after alignment (section 5). |
| **Missing values** | The first observation has no return. If either price is zero or negative, the return is null and counted as **excluded**. The first observation is not counted as excluded. |
| **Minimum** | 2 observations |
| **Unit and display** | Percent, `+2.50%` |

**Example A**

| Observation | Price | Calculation | Return |
|---|---|---|---|
| 1 | 80.00 | none | none |
| 2 | 82.00 | 82.00 / 80.00 = 1.025 | +2.50% |
| 3 | 77.90 | 77.90 / 82.00 = 0.95 | -5.00% |

**Example B: negative WTI price**

| Date | WTI | Return | Why |
|---|---|---|---|
| 2020-04-17 | 18.00 | none | First observation |
| 2020-04-20 | **-36.98** | null, excluded | The price is negative |
| 2020-04-21 | 9.00 | null, excluded | The previous price is negative |
| 2020-04-22 | 13.50 | +50.00% | 13.50 / 9.00 = 1.5 |

One negative price removes two returns, so the excluded count is 2. Without this rule the formula would give -124.34% for 2020-04-21, a fall on a day when the price rose.

Remove the **return**, not the price. Deleting the 2020-04-20 price first would create a false return of -50.00% from 2020-04-17 to 2020-04-21.

## 3. Latest value and change (Market Overview)

The most recent observation of each instrument and how it differs from the one before (FR-025).

**Formulas**
- `latest value` = the price on the instrument's most recent observation date
- `change` = latest price - previous available price
- `change %` = the daily percentage return of section 2 for the latest date

| | |
|---|---|
| **Input** | All stored prices of one instrument. No date range applies. Instruments are not aligned, so their dates can differ and each shows its own. |
| **Missing values** | No observation: the instrument is shown as unavailable. One observation: the value is shown and both changes are `n/a`. Either price zero or negative: `change` is shown and `change %` is `n/a`. |
| **Minimum** | 1 observation for the value, 2 for the changes |
| **Unit and display** | Value and `change` in the instrument's unit, `change %` in percent |

**Example**

| Instrument | Previous | Latest | Change | Change % |
|---|---|---|---|---|
| BRENT | 82.00 | 77.90 | -4.10 | -5.00% |
| VIX | 16.00 | 18.00 | +2.00 | +12.50% |
| WTI, latest date 2020-04-20 | 18.00 | -36.98 | -54.98 | n/a |
| WTI, latest date 2020-04-21 | -36.98 | 9.00 | +45.98 | n/a |

## 4. Prices rebased to 100 (Price Comparison)

This puts instruments with different units on one chart (FR-030). Every line starts at 100.

**Formulas**
- `rebased(t) = 100 × price(t) / price(base date)`
- `change over the period = rebased(last shared date) - 100`, in percent

**Steps**
1. Keep the prices inside the selected range.
2. Keep only the dates shared by **all** selected instruments.
3. The base date is the first shared date on which **every** selected instrument has a price above zero. It is the same for all lines.
4. Start the chart at the base date.

**When the first price is zero or negative,** dividing by it would turn the chart upside down or fail. The base date therefore moves to the next shared date that meets step 3. Earlier dates are not drawn, and the page states the base date.

| | |
|---|---|
| **Missing values** | Dates that are not shared are not drawn and are counted as unmatched (section 8). A zero or negative price **after** the base date is drawn at its true rebased value, which is zero or below. |
| **Change over the period** | `n/a` if the last price is zero or negative |
| **Minimum** | 2 shared dates, counting from the base date. Otherwise show "insufficient data" and no chart. |
| **Unit and display** | Rebased price has no unit (base date = 100), 2 decimals. Change over the period, `+2.50%`. |

**Example A: normal range**

| Shared date | BRENT | SP500 | BRENT rebased | SP500 rebased |
|---|---|---|---|---|
| 1 (base) | 80.00 | 4,000.00 | 100.00 | 100.00 |
| 2 | 84.00 | 4,040.00 | 105.00 | 101.00 |
| 3 | 76.00 | 4,100.00 | 95.00 | 102.50 |

Change over the period: BRENT -5.00%, SP500 +2.50%.

**Example B: the range starts on 2020-04-20**

| Date | WTI | SP500 | WTI rebased | SP500 rebased |
|---|---|---|---|---|
| 2020-04-20 | **-36.98** | 2,750.00 | not drawn | not drawn |
| 2020-04-21 (base) | 9.00 | 2,700.00 | 100.00 | 100.00 |
| 2020-04-22 | 13.50 | 2,754.00 | 150.00 | 102.00 |

**Example C: the range starts on 2020-04-17.** The base price is 18.00, so the negative price is drawn below zero.

| Date | WTI | WTI rebased |
|---|---|---|
| 2020-04-17 (base) | 18.00 | 100.00 |
| 2020-04-20 | **-36.98** | -205.44 |
| 2020-04-21 | 9.00 | 50.00 |
| 2020-04-22 | 13.50 | 75.00 |

## 5. Pearson correlation of returns

How closely the daily percentage returns of two instruments move together in a straight-line relationship, from -1 to +1 (FR-031). It always uses returns, never price levels (D-03).

**Steps, in this order**
1. Keep the prices of both instruments inside the selected range.
2. Keep only the dates shared by **these two** instruments.
3. Calculate each instrument's returns between consecutive shared dates (section 2).
4. Drop a pair of returns if either one is null. Count it as one excluded pair, even if both are null.
5. Calculate the correlation from the remaining `n` pairs.

**Formula,** where `x` and `y` are the paired returns and `x̄` and `ȳ` are their means:

```
dx = x - x̄        dy = y - ȳ
r  = Σ(dx × dy) / √( Σ(dx²) × Σ(dy²) )
```

| | |
|---|---|
| **Minimum** | `n ≥ 30` paired returns, counted after step 4 |
| **Below the minimum** | "Insufficient data" with the number of pairs found, and no coefficient |
| **No variation** | If either instrument's returns are all equal, the formula divides by zero. Show "insufficient data". Treat returns as equal when the largest and smallest differ by less than 0.000000001 percentage points, because computer arithmetic is not exact. |
| **Limits** | If rounding error puts `r` slightly outside -1 to +1, set it to the nearest limit. |
| **Unit and display** | No unit, 2 decimals, always with the details in section 8 |

If more than two instruments are selected on Price Comparison, each pair has its own correlation. It uses the dates shared by that pair, which can be more than the dates on the chart.

### Boundary cases

| Shared price dates | Zero or negative prices | Returns | Excluded pairs | `n` | Result |
|---|---|---|---|---|---|
| 30 | none | 29 | 0 | 29 | Insufficient data |
| 31 | none | 30 | 0 | 30 | **Shown** |
| 32 | one, in the middle | 31 | 2 | 29 | Insufficient data |
| 33 | one, in the middle | 32 | 2 | 30 | **Shown** |
| 32 | one, on the first or last date | 31 | 1 | 30 | **Shown** |

### Example A: the arithmetic

This has only 4 pairs to keep it short. **The app would refuse to show this result** because it needs 30. The price moves are exaggerated to give round numbers.

| Date | BRENT | SP500 | Shared? | BRENT return `x` | SP500 return `y` |
|---|---|---|---|---|---|
| 2024-01-10 | 100.00 | 1,000.00 | yes | none | none |
| 2024-01-11 | 110.00 | 1,300.00 | yes | +10% | +30% |
| 2024-01-12 | 99.00 | 1,170.00 | yes | -10% | -10% |
| 2024-01-15 | 108.00 | no price | **no** | not used | not used |
| 2024-01-16 | 118.80 | 1,287.00 | yes | +20% | +10% |
| 2024-01-17 | 118.80 | 900.90 | yes | 0% | -30% |

The means are `x̄ = 20 / 4 = 5` and `ȳ = 0 / 4 = 0`.

| `dx` | `dy` | `dx × dy` | `dx²` | `dy²` |
|---|---|---|---|---|
| 5 | 30 | 150 | 25 | 900 |
| -15 | -10 | 150 | 225 | 100 |
| 15 | 10 | 150 | 225 | 100 |
| -5 | -30 | 150 | 25 | 900 |
| **Sum** | | **600** | **500** | **2,000** |

`r = 600 / √(500 × 2,000) = 600 / 1,000 = 0.60`

**Why the order matters:** on 2024-01-16 both returns must run from 2024-01-12. Calculating returns before aligning would measure Brent from 2024-01-15 (+10%) but the S&P 500 from 2024-01-12, and would give 0.67 instead of 0.60.

### Example B: a result the app shows

Repeat the four return pairs of Example A eight times, starting from 100 and 1,000. That makes 33 shared prices and `n = 32`. All the sums are eight times larger, so `r = 4,800 / √(4,000 × 16,000) = 4,800 / 8,000 = 0.60`.

### Example C: the negative WTI price in a pair

| Date | WTI | SP500 | WTI return | SP500 return | Pair |
|---|---|---|---|---|---|
| 2020-04-17 | 18.00 | 2,800.00 | none | none | none |
| 2020-04-20 | **-36.98** | 2,750.00 | null | -1.79% | excluded |
| 2020-04-21 | 9.00 | 2,700.00 | null | -1.82% | excluded |
| 2020-04-22 | 13.50 | 2,754.00 | +50.00% | +2.00% | used |

Result: 4 shared dates, 2 excluded pairs, `n = 1`, insufficient data.

## 6. Correlation matrix

The correlation of section 5 for every pair of BRENT, WTI, SP500, NASDAQ and VIX (FR-032). That is 10 different pairs.

- **Each pair is aligned on its own.** A date missing for NASDAQ does not affect BRENT with WTI.
- **Each cell has its own** `n`, excluded count and analysis period. The counts can differ between cells.
- **Symmetric:** BRENT with WTI equals WTI with BRENT.
- **Diagonal:** an instrument compared with itself is 1.00, with `n` equal to its own number of non-null returns. The minimum and the no-variation rule apply here too.

| | |
|---|---|
| **Missing values** | As in section 5, for each cell. One cell with insufficient data does not hide the others. Never show it as 0. |
| **Minimum** | `n ≥ 30` in each cell |
| **Unit and display** | No unit, 2 decimals |

**Example of the counts.** It has too few dates for the app to show a correlation.

| Date | BRENT | WTI | SP500 |
|---|---|---|---|
| 1 | price | price | price |
| 2 | price | price | none |
| 3 | price | none | price |
| 4 | price | price | price |
| 5 | price | price | price |

| Pair | Shared dates | `n` |
|---|---|---|
| BRENT with WTI | 1, 2, 4, 5 | 3 |
| BRENT with SP500 | 1, 3, 4, 5 | 3 |
| WTI with SP500 | 1, 4, 5 | 2 |
| BRENT with BRENT | 1 to 5 | 4 |

Aligning all three together would wrongly give `n = 2` everywhere.

## 7. Rolling correlation

The correlation of section 5 recalculated over a moving window, to show how the relationship changes (FR-033).

**Window `W`:** 30, 60 or 90 **paired returns**, default 30. It does not count calendar days or prices.

**Steps**
1. Follow steps 1 to 4 of section 5 for the whole selected range. This leaves `n` pairs in date order.
2. For each pair from number `W` onward, calculate `r` from that pair and the `W - 1` pairs before it.
3. Place the value on the date of the window's **last** pair.

An excluded pair takes no place in a window. The window reaches one pair further back, so it always holds exactly `W` pairs.

| | |
|---|---|
| **Number of windows** | `n - W + 1` |
| **Minimum** | `n ≥ W`, which takes at least `W + 1` shared price dates: 31, 61 or 91. Otherwise show "insufficient data" and no line, even if the correlation for the whole range can be shown. |
| **No variation in a window** | Leave a gap at that date. Do not draw 0 and do not join the line across the gap. |
| **Unit and display** | No unit, 2 decimals |

**Example A: the arithmetic, with a window of 3.** The app does not offer this window.

| Pair | `x` | `y` | Window | Rolling correlation |
|---|---|---|---|---|
| 1 | 1% | 1% | none | none |
| 2 | 2% | 2% | none | none |
| 3 | 3% | 3% | 1 to 3 | 1.00, because `x` and `y` are identical |
| 4 | 1% | 3% | 2 to 4 | 0.00 |
| 5 | 4% | 3% | 3 to 5 | gap, because `y` does not vary |

For pairs 2 to 4, `dx = 0, 1, -1` and `dy = -2/3, 1/3, 1/3`. The products add up to `0 + 1/3 - 1/3 = 0`, so `r = 0`. There are `5 - 3 + 1 = 3` windows, and 2 of them give a value.

**Example B: a window of 30.** Section 5, Example B has `n = 32`, so there are 3 windows. To 4 decimals their values are 0.6014, 0.6009 and 0.6014, and each is displayed as 0.60. Windows of 60 and 90 give insufficient data.

## 8. Analysis details shown with a result

Every correlation, matrix cell and rolling chart carries these values (FR-034). On the page, a matrix cell shows them in its hover text. The rolling chart uses the details line of the selected pair.

| Value | Definition |
|---|---|
| **Analysis period, start** | The date of the **earlier** price in the first pair of returns used |
| **Analysis period, end** | The date of the last pair of returns used |
| **Paired observations (`n`)** | Pairs of returns used, after exclusions. This is **not** the number of prices. |
| **Excluded pairs** | Pairs dropped because a price was zero or negative |
| **Unmatched dates** | Dates in the selected range on which at least one of the compared instruments has a price but not all do |

- The period can be shorter than the selected range, for example when the range starts on a weekend. Show the period, not the selected range, as the period of the result.
- An excluded pair in the middle does not change the period.
- With insufficient data, the same definitions apply. If `n = 0` there is no period.
- For a rolling chart, the values describe all pairs in the range. A single point covers only its own window, from the earlier price of the window's first pair to the point's own date.
- For the Price Comparison chart, the period runs from the base date to the last shared date, and unmatched dates are counted across all selected instruments.

**Unit and display:** dates as `YYYY-MM-DD`, counts as whole numbers. Zero counts are valid.

**Examples**

| Result | Period | `n` | Excluded | Unmatched |
|---|---|---|---|---|
| Section 5, Example A | 2024-01-10 to 2024-01-17 | 4 | 0 | 1 |
| Section 5, Example C | 2020-04-21 to 2020-04-22 | 1 | 2 | 0 |

In Example A the period starts on 2024-01-10, although the first return is dated 2024-01-11, because that return starts from the price of 2024-01-10.

## 9. Outdated check

Tells the user when the latest observation is too old to call current (FR-037, D-06).

**Formula**
- `age = today - latest observation date`, in calendar days
- The instrument is **outdated** when `age > limit`

| Instrument | Limit | Still current | Outdated from |
|---|---|---|---|
| SP500, NASDAQ, VIX | 5 days | 0 to 5 days | 6 days |
| BRENT, WTI | 12 days | 0 to 12 days | 13 days |

| | |
|---|---|
| **Today** | The current date in UTC. The calculation receives it as an input, so tests can fix it. |
| **Which date counts** | The observation date, not the collection time. Collecting an old price again does not make it current. |
| **Missing values** | With no observation, the instrument is **unavailable**, not outdated. |
| **Minimum** | 1 observation |
| **Unit and display** | Whole days. An outdated value stays visible and is marked. |

Oil has a higher limit because EIA publishes these daily prices about once a week.

**Example, with today = 2026-12-21**

| Instrument | Latest observation | Age | Limit | Result |
|---|---|---|---|---|
| SP500 | 2026-12-16 | 5 | 5 | Current |
| SP500 | 2026-12-15 | 6 | 5 | **Outdated** |
| BRENT | 2026-12-09 | 12 | 12 | Current |
| BRENT | 2026-12-08 | 13 | 12 | **Outdated** |

## 10. Rules chosen here

The specs and decisions leave these points open. This file settles them as follows.

| Topic | Rule |
|---|---|
| Minimum of 30 | Counts paired returns after exclusions, not prices |
| Analysis period | Runs from the first price used to the last price used |
| Selected range | Prices before the start date are not used, so the first shared date has no return |
| Base date | Moves forward to the first shared date on which all prices are positive |
| Price Comparison dates | Shared by all selected instruments; at least 2 are needed |
| Rolling window | Counts only valid pairs and skips excluded ones |
| Matrix diagonal | 1.00 only when the instrument passes the same checks |
| No variation | Reported as insufficient data |
| Outdated check | Uses the UTC date, and a value exactly at the limit is still current |
| Display | Rounding and signs as in section 1 |

D-04 (zero and negative prices) and D-06 (age limits) are working defaults for Stage 1, as recorded in `REQUIREMENTS_REVIEW.md`. They were not approved individually. If either changes, this file must change too.

## How to read these numbers

- **Correlation is not causation.** It does not show that oil prices cause stock markets to move, or the reverse. Something else, such as economic news, can move both.
- **Nothing here is investment advice,** and nothing here is a forecast. Every number describes the past.
- **The sign gives the direction.** Near +1, the two returns usually rise and fall together. Near -1, they usually move in opposite directions. Near 0, there is no clear straight-line relationship, although another kind of relationship may exist.
- **Check the number of paired observations.** With only 30 pairs, a value between about -0.36 and +0.36 can easily appear by chance when there is no relationship.
- **A rolling line moves even when nothing has changed.** Neighboring points share almost all of their data, and short windows vary more.
- **The same date is not the same moment.** Oil and stock prices for one day can be recorded at different hours.
- **Rebased lines compare growth, not price.** A line at 105 is 5% above its own starting price. Another base date gives a different picture.
- **VIX is an index of expected stock market volatility,** not a price. A rise of 2 points is not a rise of 2%.
