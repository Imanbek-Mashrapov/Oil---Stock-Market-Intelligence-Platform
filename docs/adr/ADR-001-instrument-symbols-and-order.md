# ADR-001: Symbols and standard order for nine instruments

- **Status:** proposed (2026-12-21). It becomes accepted when the user approves D-31.
- **Decision record:** `docs/REQUIREMENTS_REVIEW.md`, D-30 and D-31
- **Tasks:** T-302 freezes the contract. T-303, T-304, T-305, T-307 and T-311 implement it.

## Context
Stage 2a adds four FRED series: `DJIA`, `NIKKEI225`, `DGS10` and `DTWEXBGS` (D-26, D-30). A symbol is stored in every row of `raw.market_prices`. It is part of widget keys such as `overview_DJIA_price` and `cmp_pair_BRENT_DJIA_coefficient`, and of test names and expected values. Renaming a symbol later would need a data migration, a contract change and new test values. The standard order (`CONTRACTS.md` section 1) fixes list order, matrix rows and columns, and which symbol comes first in a pair key.

The Stage 1 suite (174 tests) depends on the five existing symbols, their order and the 5 by 5 matrix.

## Decision
1. **Symbols** are the FRED series IDs: `DJIA`, `NIKKEI225`, `DGS10`, `DTWEXBGS`. A symbol never contains `_`, because `_` separates the two symbols of a pair key.
2. **Order:** the four new symbols are appended after the Stage 1 five:
   `BRENT, WTI, SP500, NASDAQ, VIX, DJIA, NIKKEI225, DGS10, DTWEXBGS`.
3. The Stage 1 symbols, their order and every Stage 1 key stay as they are.
4. A page may show instruments in visual groups, for example oil, stock indices, and rates and currency. Within the data, every list, column and pair follows the standard order.

## Options considered
| Option | For | Against |
|---|---|---|
| Append (chosen) | The Stage 1 5 by 5 matrix stays the top-left block of the 9 by 9 matrix, so TC-05 values grow without moving. All Stage 1 keys stay valid. | VIX sits between the US indices and the Dow Jones in the matrix. |
| Grouped (`... NASDAQ, DJIA, NIKKEI225, VIX, DGS10, DTWEXBGS`) | Reads better: equities together | VIX moves, so the TC-05 matrix rows and columns move as well |
| Readable symbols (`DOW`, `NIKKEI`, `UST10Y`, `USDIDX`) | Shorter keys | A second name to keep in line with the series ID. The working-tree draft (D-37) already used `DOW`, which shows how easily names drift. |

## Consequences
- `get_latest_prices` returns nine items, and `get_correlations` returns 45 (36 pairs and 9 diagonal cells) (`CONTRACTS.md` section 8).
- TC-01, TC-02, TC-05, TC-09 and TC-10 change in their counts, lists or matrices. The Stage 1 values for the first five instruments do not change, provided the test data keeps those rows unchanged (T-304).
- Whether `DGS10` takes part in return-based figures is decided separately (D-32). This ADR fixes only its symbol and position.
