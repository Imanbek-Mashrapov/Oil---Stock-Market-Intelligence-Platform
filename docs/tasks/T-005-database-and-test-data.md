# T-005: PostgreSQL, schema and fixed test data

- **Status:** done
- **Owner:** Data Engineer
- **Stage:** 1
- **Major component:** no

## Objective
A database that starts with one command, plus a small fixed dataset that makes every test repeatable.

## Requirements
FR-012 to FR-015, NFR-008, NFR-009, NFR-011, NFR-016, TRD 6, D-04, D-14, D-16

## Dependencies
T-001, T-002, T-003. Implements `CONTRACTS.md` sections 2, 3 and 7.

## Expected deliverables
- `docker-compose.yml` with the service `db`
- `db/migrations/`, `python -m db.setup`, `python -m db.seed_test_data`
- The fixed dataset as a file in `db/test_data/`
- New variables in `.env.example`

## Acceptance criteria
- [ ] `docker compose up -d --wait db` ends with the service healthy, and `docker compose ps` shows `127.0.0.1:5434->5432`.
- [ ] `python -m db.setup` succeeds twice in a row, and both databases have the columns, types, nullability and constraints in the contract.
- [ ] As `oil_app`: selecting from `mart.fact_market_prices` works. Selecting from `raw.market_prices` and inserting anywhere are refused.
- [ ] As `oil_loader`: insert and update on `raw.market_prices` work, and delete is refused.
- [ ] Inserting a second row with the same symbol, date and source is refused.
- [ ] `python -m db.seed_test_data` gives the same row count when run twice, and refuses to run when `TEST_DB_NAME` does not end in `_test`.
- [ ] The dataset meets every row of the table below. The handoff shows a query for each.

### Fixed test dataset
Made-up prices only, because the S&P 500 data may not be republished (D-05). Tests use `APP_TODAY=2025-07-01`. Every `collected_at` is `2025-07-01 06:00 UTC`.

| Part | Content | Needed for |
|---|---|---|
| **A** | Brent and S&P 500 only, on the 33 weekdays from 2024-01-02 to 2024-02-15. Prices follow `METRICS.md` section 5, Example B, starting at 100 and 1,000. The full range gives `0.60` with 32 paired returns. | TC-03, TC-04 |
| **A, shorter** | 2024-01-02 to 2024-02-12 has 30 shared prices and 29 paired returns, so a warning must appear. | TC-07 |
| **Gap** | No prices from 2024-02-16 to 2025-01-01. | TC-08 |
| **B** | All five instruments on weekdays from 2025-01-02, with the last dates given below. | TC-01, TC-02, TC-05 |
| **B, rolling** | For Brent and S&P 500 from 2025-01-02 to 2025-07-01, the latest rolling values for 30, 60 and 90 differ from each other by at least 0.10. | TC-05 |
| **B, negative price** | WTI is -36.98 on 2025-04-21, with positive prices before and after. WTI with S&P 500 has 2 excluded pairs. | D-04 in the app. No test case depends on it: TC-12 is a unit test with its own prices. |
| **B, missing dates** | At least two weekdays have Brent but no S&P 500, and at least one before 2025-06-24 has S&P 500 but no Brent. | TC-13 |
| **B, last dates** | WTI 2025-06-10 (21 days old, outdated). Brent 2025-06-24 (7 days, current). S&P 500, NASDAQ and VIX 2025-06-30 (current). | TC-09 |

---

## Proposed implementation
*(Implementer, for major components.)* Approach, files, risks, and changes suggested to the acceptance criteria.
**Approved by the user:** no

## Handoff
**State on 2026-12-21: every criterion run against PostgreSQL 17.12 in Docker and passed.** No code changes were needed.

**Files:** `docker-compose.yml`, `db/connection.py`, `db/setup.py`, `db/seed_test_data.py`, `db/migrations/0001_initial_schema.sql`, `db/test_data/market_prices.csv`, `db/test_data/generate.py`, `.env.example`.

| # | Criterion | Result |
|---|---|---|
| 1 | Starts healthy on `127.0.0.1:5434` | Pass |
| 2 | `db.setup` twice, structure of both databases | Pass |
| 3 | `oil_app` rights | Pass |
| 4 | `oil_loader` rights | Pass |
| 5 | Unique (symbol, date, source) | Pass |
| 6 | Seeding twice, refusal without `_test` | Pass |
| 7 | Fixed dataset, a query for each row | Pass |

All commands were run from the project folder with `.venv\Scripts\python.exe`. Role checks connect over TCP to `127.0.0.1:5434` with the passwords from `.env`. Structure and dataset queries were run with `docker exec -i oil-stock-market-db-1 psql -U postgres -d <db>`. Every write made by the role checks was rolled back.

**1. Start**

```
> docker compose up -d --wait db
 Container oil-stock-market-db-1  Started
 Container oil-stock-market-db-1  Waiting
 Container oil-stock-market-db-1  Healthy
exit=0
> docker compose ps
NAME                    IMAGE         ...  SERVICE   STATUS                   PORTS
oil-stock-market-db-1   postgres:17   ...  db        Up 3 seconds (healthy)   127.0.0.1:5434->5432/tcp
> docker exec oil-stock-market-db-1 postgres --version
postgres (PostgreSQL) 17.12 (Debian 17.12-1.pgdg13+1)
```

**2. Setup twice and structure**

```
> python -m db.setup
oil_stock: 0001_initial_schema.sql
oil_stock_test: 0001_initial_schema.sql
exit=0
> python -m db.setup
oil_stock: already up to date
oil_stock_test: already up to date
exit=0
```

Query: `information_schema.columns` for schemas `raw`, `mart` and `meta`, and `pg_get_constraintdef` for every constraint in `raw` and `meta`. The output was identical for `oil_stock` and `oil_stock_test`:

```
 object                  | column_name      | data_type                | size | is_nullable | default
 raw.market_prices       | id               | bigint                   | 64,0 | NO  | nextval('raw.market_prices_id_seq'::regclass)
 raw.market_prices       | symbol           | character varying        | 20   | NO  |
 raw.market_prices       | observation_date | date                     |      | NO  |
 raw.market_prices       | price            | numeric                  | 18,6 | NO  |
 raw.market_prices       | currency         | character varying        | 3    | YES |
 raw.market_prices       | unit             | character varying        | 20   | NO  |
 raw.market_prices       | source           | character varying        | 20   | NO  |
 raw.market_prices       | collected_at     | timestamp with time zone |      | NO  |
 meta.pipeline_runs      | id               | bigint                   | 64,0 | NO  | nextval('meta.pipeline_runs_id_seq'::regclass)
 meta.pipeline_runs      | started_at       | timestamp with time zone |      | NO  |
 meta.pipeline_runs      | finished_at      | timestamp with time zone |      | YES |
 meta.pipeline_runs      | status           | character varying        | 10   | NO  |
 meta.pipeline_runs      | rows_inserted    | integer                  | 32,0 | NO  | 0
 meta.pipeline_runs      | rows_updated     | integer                  | 32,0 | NO  | 0
 meta.pipeline_runs      | error_message    | text                     |      | YES |
 mart.fact_market_prices | symbol, observation_date, price, currency, unit, source, collected_at
                         | same types and sizes as raw.market_prices; PostgreSQL reports every view column as YES

 raw.market_prices  | market_prices_pkey                  | PRIMARY KEY (id)
 raw.market_prices  | uq_market_prices_symbol_date_source | UNIQUE (symbol, observation_date, source)
 meta.pipeline_runs | pipeline_runs_pkey                  | PRIMARY KEY (id)
 meta.pipeline_runs | ck_pipeline_runs_status             | CHECK (status IN ('running', 'success', 'failed'))
 meta.schema_migrations | schema_migrations_pkey          | PRIMARY KEY (name)
schemas: mart, meta, raw   (no staging, as the contract says)
```

**3 to 5. Rights and the unique constraint**

Each statement ran in its own transaction that was then rolled back. `ZZTEST` is a symbol used only for this check. Identical in both databases:

```
oil_app    SELECT count(*) FROM mart.fact_market_prices   allowed
oil_app    SELECT ... FROM raw.market_prices              REFUSED: 42501 permission denied for schema raw
oil_app    SELECT ... FROM meta.pipeline_runs             REFUSED: 42501 permission denied for schema meta
oil_app    SELECT ... FROM meta.schema_migrations         REFUSED: 42501 permission denied for schema meta
oil_app    INSERT INTO raw.market_prices                  REFUSED: 42501 permission denied for schema raw
oil_app    INSERT INTO mart.fact_market_prices            REFUSED: 42501 permission denied for view fact_market_prices
oil_app    INSERT INTO meta.pipeline_runs                 REFUSED: 42501 permission denied for schema meta
oil_app    CREATE TABLE public.x                          REFUSED: 42501 permission denied for schema public
oil_app    CREATE TEMP TABLE t                            REFUSED: 42501 permission denied to create temporary tables
oil_loader INSERT, then UPDATE in the same transaction    inserted=1 updated=1 price_after_update=2.000000
oil_loader DELETE FROM raw.market_prices                  REFUSED: 42501 permission denied for table market_prices
oil_loader TRUNCATE raw.market_prices                     REFUSED: 42501 permission denied for table market_prices
oil_loader INSERT / UPDATE meta.pipeline_runs             allowed
oil_loader DELETE FROM meta.pipeline_runs                 REFUSED: 42501 permission denied for table pipeline_runs
oil_loader INSERT status 'other' into pipeline_runs       REFUSED: 23514 violates check constraint "ck_pipeline_runs_status"
oil_loader INSERT the same symbol, date and source twice  REFUSED: 23505 duplicate key value violates unique constraint "uq_market_prices_symbol_date_source"
oil_loader same symbol and date, sources FRED and EIA     allowed (2 rows), as the contract's key includes the source
rows left with symbol ZZTEST afterwards: 0 in both databases
```

**6. Seeding**

```
> python -m db.seed_test_data
Loaded 679 rows into the test database          exit=0   rows=679 max_id=679
> python -m db.seed_test_data
Loaded 679 rows into the test database          exit=0   rows=679 max_id=679
> TEST_DB_NAME=oil_stock python -m db.seed_test_data
Seeding failed: TEST_DB_NAME must end in _test, but it is 'oil_stock'          exit=1
> TEST_DB_NAME=oil_stock_testx python -m db.seed_test_data
Seeding failed: TEST_DB_NAME must end in _test, but it is 'oil_stock_testx'    exit=1
rows in oil_stock_test after both refusals: 679
```

**7. Fixed dataset in `oil_stock_test`**, after seeding. All queries read `mart.fact_market_prices`, the object the app reads.

Totals: `SELECT symbol, count(*), min(observation_date), max(observation_date), string_agg(DISTINCT collected_at ...), source, currency, unit ... GROUP BY symbol`

```
 symbol | rows | first      | last       | collected_at         | source | currency | unit
 BRENT  |  156 | 2024-01-02 | 2025-06-24 | 2025-07-01 06:00 UTC | EIA    | USD      | barrel
 WTI    |  112 | 2025-01-02 | 2025-06-10 | 2025-07-01 06:00 UTC | EIA    | USD      | barrel
 SP500  |  159 | 2024-01-02 | 2025-06-30 | 2025-07-01 06:00 UTC | FRED   | null     | index_points
 NASDAQ |  126 | 2025-01-02 | 2025-06-30 | 2025-07-01 06:00 UTC | FRED   | null     | index_points
 VIX    |  126 | 2025-01-02 | 2025-06-30 | 2025-07-01 06:00 UTC | FRED   | null     | index_points
 meta.pipeline_runs: 0 rows
```

The return and correlation queries follow `METRICS.md` sections 2 and 5: the prices of the two symbols are joined on shared dates, `return = 100 * (price / lag(price) OVER (ORDER BY date) - 1)`, and `corr()` is taken over the pairs where both returns exist.

| Part | Query | Output |
|---|---|---|
| A | Rows per symbol from 2024-01-02 to 2024-02-15, weekend rows, weekdays in the range from `generate_series`, price on 2024-01-02 | BRENT 33 rows, SP500 33 rows, 0 weekend rows, 33 weekdays in the range, first prices 100.000000 and 1000.000000. No other symbol in the range. |
| A | Correlation BRENT with SP500, 2024-01-02 to 2024-02-15 | 33 shared prices, 32 paired returns, r = 0.6000 |
| A, shorter | Same, 2024-01-02 to 2024-02-12 | 30 shared prices, 29 paired returns (below 30, so the warning applies) |
| Gap | `count(*) WHERE observation_date BETWEEN '2024-02-16' AND '2025-01-01'` | 0 |
| B | Per symbol from 2025-01-02: first, last, rows, weekend rows | All five start 2025-01-02 with 0 weekend rows. BRENT 123, WTI 112, SP500 126, NASDAQ 126, VIX 126 rows. |
| B, rolling | BRENT with SP500 from 2025-01-02 to 2025-07-01, `corr()` over the last 30, 60 and 90 paired returns | 0.7992 (30), 0.2194 (60), -0.1239 (90), from 120 paired returns. The smallest difference is 0.34. |
| B, negative price | WTI from 2025-04-17 to 2025-04-23 | 66.03, 66.15, **-36.98** (2025-04-21), 69.17, 68.96 |
| B, negative price | WTI with SP500 from 2025-01-02: pairs where either price or its predecessor is 0 or below | 2 excluded pairs, 109 paired returns. The whole dataset has 1 price of 0 or below. |
| B, missing dates | BRENT dates from 2025-01-02 with no SP500 row, and SP500 dates from 2025-01-02 to 2025-06-23 with no BRENT row | BRENT without SP500: 2025-02-17, 2025-05-26. SP500 without BRENT: 2025-05-05. |
| B, last dates | `max(observation_date)` per symbol and `DATE '2025-07-01' - max(...)` | BRENT 2025-06-24 (7 days), WTI 2025-06-10 (21 days), SP500, NASDAQ and VIX 2025-06-30 (1 day) |

Example of the correlation query (part A):

```sql
WITH p AS (
  SELECT b.observation_date AS d, b.price AS x, s.price AS y
  FROM mart.fact_market_prices b JOIN mart.fact_market_prices s USING (observation_date)
  WHERE b.symbol = 'BRENT' AND s.symbol = 'SP500'
), r AS (
  SELECT d, 100*(x/lag(x) OVER w - 1) AS rx, 100*(y/lag(y) OVER w - 1) AS ry
  FROM p WINDOW w AS (ORDER BY d)
)
SELECT count(*) FILTER (WHERE rx IS NOT NULL AND ry IS NOT NULL) AS paired_returns,
       round(corr(rx, ry)::numeric, 4) AS r
FROM r WHERE d > DATE '2024-01-02' AND d <= DATE '2024-02-15';
```

**Done in `oil_stock` before the real load (T-006):** the rolled-back role checks had used up a few sequence values, so with both tables still empty (0 prices, 0 runs) I ran `TRUNCATE raw.market_prices, meta.pipeline_runs RESTART IDENTITY` as `postgres`. The first real run therefore has id 1.

**Left running for QA:** container `oil-stock-market-db-1`, healthy. `oil_stock_test` holds the 679 seeded rows.

**Notes**
- `meta.schema_migrations` is an extra table that is not in the contract. `db.setup` uses it to remember which migrations are applied. Neither application role can read it.
- PostgreSQL reports every view column as nullable. The "Null" column for `mart.fact_market_prices` holds because of the table below it.
- The unique constraint includes the source. A second source for a symbol would therefore put two rows per date in the view. The loader cannot cause this, because each symbol has one provider in `ingestion/models.py`.

## QA verification
*(QA Engineer.)*

Checked on 2026-12-21 with my own commands and queries, against container `oil-stock-market-db-1` (PostgreSQL 17.12) on `127.0.0.1:5434`, using `.venv\Scripts\python.exe` (Python 3.11.5, psycopg 3.3.10). Role checks connect over TCP as each role; every write was rolled back.

| Criterion | Result | Command and evidence |
|---|---|---|
| 1. Starts healthy, `127.0.0.1:5434->5432` | Pass | `docker compose up -d --wait db`: `Container oil-stock-market-db-1 Healthy`, exit 0. `docker compose ps`: `Up 5 minutes (healthy)   127.0.0.1:5434->5432/tcp`. `postgres --version`: `17.12 (Debian 17.12-1.pgdg13+1)`. |
| 2. `db.setup` twice, structure of both databases | Pass | `python -m db.setup` twice: `oil_stock: already up to date`, `oil_stock_test: already up to date`, exit 0 both times. A fresh database also migrates: `DB_NAME=oil_stock_qa python -m db.setup` printed `oil_stock_qa: 0001_initial_schema.sql` (scratch database, dropped afterwards). The `information_schema.columns` + `pg_constraint` + schema list output was saved per database and `diff` printed `IDENTICAL`. Every column, type, size, nullability and default of `raw.market_prices` and `meta.pipeline_runs` matches CONTRACTS section 2; constraints `market_prices_pkey`, `uq_market_prices_symbol_date_source UNIQUE (symbol, observation_date, source)`, `pipeline_runs_pkey`, `ck_pipeline_runs_status` (running, success, failed). The view has the seven contract columns. Schemas: `mart, meta, public, raw`. Extra table `meta.schema_migrations` (not in the contract, unreadable by both application roles). |
| 3. `oil_app` rights | Pass | Script `role_checks.py`, in both databases: `SELECT count(*) FROM mart.fact_market_prices` ALLOWED (679 and 12568). REFUSED 42501: SELECT on `raw.market_prices`, `meta.pipeline_runs`, `meta.schema_migrations`; `nextval('raw.market_prices_id_seq')`; INSERT into `raw.market_prices`, `mart.fact_market_prices`, `meta.pipeline_runs`; UPDATE and DELETE on the view; `CREATE TABLE public.qa_x`; `CREATE TEMP TABLE`. |
| 4. `oil_loader` rights | Pass | In `oil_stock_test`: INSERT then UPDATE in one transaction ALLOWED, `('QAZZ', 2.000000)`. INSERT/UPDATE `meta.pipeline_runs` ALLOWED. In both databases REFUSED 42501: DELETE and TRUNCATE on `raw.market_prices`, DELETE on `meta.pipeline_runs`, SELECT/INSERT on `meta.schema_migrations`, DROP VIEW. Write checks were not run in `oil_stock`, so no sequence values of the real data were used (`raw.market_prices_id_seq` 12874 before and after). |
| 5. Unique (symbol, date, source) | Pass | Same row inserted twice: REFUSED `23505 duplicate key value violates unique constraint "uq_market_prices_symbol_date_source"`. Same symbol and date with sources EIA and FRED: ALLOWED (2 rows), as the key includes the source. Also: status `other` REFUSED 23514, price NULL REFUSED 23502. Rows with symbol `QAZZ` afterwards: 0 in both databases. |
| 6. Seeding twice, refusal without `_test` | Pass | `python -m db.seed_test_data` twice: `Loaded 679 rows into the test database`, exit 0, count 679 and max id 679 both times. `TEST_DB_NAME=oil_stock`, `oil_stock_testx` and `oil_stock_TEST`: `Seeding failed: TEST_DB_NAME must end in _test, but it is '...'`, exit 1. Afterwards `oil_stock` still 12568 rows, `oil_stock_test` 679. |
| 7. Fixed dataset meets every row | Pass | My own queries (`dataset.sql`) on `mart.fact_market_prices` in `oil_stock_test`. **Totals:** BRENT 156, WTI 112, SP500 159, NASDAQ 126, VIX 126; every `collected_at` `2025-07-01 06:00` UTC; sources EIA/FRED and currency/unit as the contract; 0 weekend rows; 0 duplicate dates. **A:** BRENT and SP500 33 rows each = 33 weekdays in range, first prices 100.000000 and 1000.000000, returns repeat `10 -10 20 0` and `30 -10 10 -30` (Example B), only these two symbols in range; to 2024-02-15: 33 shared, 32 paired, r = 0.6000. **A shorter:** to 2024-02-12: 30 shared, 29 paired (to 2024-02-13: 31 and 30). **Gap:** 0 rows. **B:** all five start 2025-01-02. **Rolling:** 120 paired returns; last 30/60/90: 0.7992, 0.2194, -0.1239 (smallest difference 0.34). **Negative:** WTI 66.15 (04-18), -36.98 (2025-04-21), 69.17 (04-22); the only price <= 0 in the dataset; WTI with SP500 from 2025-01-02: 2 excluded pairs, 109 valid. **Missing dates:** BRENT without SP500 2025-02-17, 2025-05-26; SP500 without BRENT before 2025-06-24: 2025-05-05. **Last dates:** BRENT 2025-06-24 (7 days), WTI 2025-06-10 (21), SP500, NASDAQ, VIX 2025-06-30 (1). |

**Extra checks (try to break it):**
- `DB_PORT` unset and `DB_PORT` empty: `db.connection.connect` was called with `psycopg.connect` replaced by a recorder, so no connection was made to any server. Both gave `host=127.0.0.1 port=5434`. Ports 5432 and 5433 were not contacted.
- `oil_app` on `meta.schema_migrations` and on the sequences: refused (see criterion 3).

Not tested: a fresh `docker compose up` on an empty volume (the existing volume was kept, and `docker compose down -v` was not run).

**Verdict:** pass

## Review
*(Project Manager.)* Reviewed on 2026-12-21.

**Verdict: done.**

**What I read:** `docker-compose.yml`, `.env.example`, `db/connection.py`, `db/setup.py`, `db/seed_test_data.py` and `db/migrations/0001_initial_schema.sql`, alongside the handoff and the QA table. A separate full run on 2026-12-21 (`174 passed, 1 warning in 96.35s`) and SQL on `oil_stock` agree with the state left for QA.

| Criterion | Evidence | Accepted |
|---|---|---|
| 1. Healthy on `127.0.0.1:5434` | Handoff and QA both show `Healthy` and `127.0.0.1:5434->5432/tcp`. The compose file binds to 127.0.0.1 and falls back to 5434. | yes |
| 2. `db.setup` twice, structure | Both runs shown. QA ran a `diff` of both databases (`IDENTICAL`), and also ran setup on a new scratch database. The migration matches CONTRACTS section 2 column by column. | yes |
| 3. `oil_app` rights | Refusals with 42501 for `raw`, `meta`, inserts, `CREATE` and temporary tables. `REVOKE ALL ... FROM PUBLIC` in `db/setup.py` explains the last two. | yes |
| 4. `oil_loader` rights | Insert and update allowed. Delete and truncate refused. The grants in the migration are exactly the contract's. | yes |
| 5. Unique key | `23505` on `uq_market_prices_symbol_date_source` | yes |
| 6. Seeding | 679 rows twice. Refused for `oil_stock`, `oil_stock_testx` and `oil_stock_TEST`. | yes |
| 7. Fixed dataset | One query per row of the table, run by both the implementer and QA, with the same numbers: r = 0.6000 with 32 pairs, 29 pairs in the shorter range, an empty gap, rolling values 0.80/0.22/-0.12, WTI -36.98 with 2 excluded pairs, the missing dates, and the last dates. | yes |

**Contract drift:** none in the shared columns, keys, roles, ports or commands. Three points from the handoff notes were decided on 2026-12-21:
- `meta.schema_migrations` was added to CONTRACTS section 2 as an internal table (D-19).
- The view's "Null" column now refers to the data, not to PostgreSQL's catalog (D-20).
- One row per symbol and date in the view, given a key that includes `source`, is accepted for Stage 1 (D-21).

No code change is needed for any of the three.

**Scope and stack:** in scope. PostgreSQL 17, Docker Compose and psycopg only. The fixed dataset is made up, so committing `db/test_data/market_prices.csv` does not conflict with D-05.

**Follow-ups (do not block this task)**
- Nobody has run `docker compose up` on an empty volume. The README check in T-011 must start from `docker compose down -v`, or from a new clone with a new project name.
- The handoff reset the sequences in `oil_stock` with `TRUNCATE ... RESTART IDENTITY` before the first real load. This is fine once, on empty tables. It must never become a documented step.
