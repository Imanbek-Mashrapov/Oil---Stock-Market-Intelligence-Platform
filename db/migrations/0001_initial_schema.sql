-- Tables, the view the app reads, and the rights of the two application roles.
-- The roles are created by db/setup.py before this runs.

CREATE SCHEMA raw;
CREATE SCHEMA mart;
CREATE SCHEMA IF NOT EXISTS meta;  -- already there: it holds the list of applied migrations

CREATE TABLE raw.market_prices (
    id               BIGSERIAL PRIMARY KEY,
    symbol           VARCHAR(20)   NOT NULL,
    observation_date DATE          NOT NULL,
    price            NUMERIC(18,6) NOT NULL,  -- can be zero or negative
    currency         VARCHAR(3),              -- null for indices
    unit             VARCHAR(20)   NOT NULL,
    source           VARCHAR(20)   NOT NULL,
    collected_at     TIMESTAMPTZ   NOT NULL,  -- first stored or last changed
    CONSTRAINT uq_market_prices_symbol_date_source UNIQUE (symbol, observation_date, source)
);

CREATE TABLE meta.pipeline_runs (
    id            BIGSERIAL PRIMARY KEY,
    started_at    TIMESTAMPTZ NOT NULL,
    finished_at   TIMESTAMPTZ,
    status        VARCHAR(10) NOT NULL,
    rows_inserted INTEGER     NOT NULL DEFAULT 0,
    rows_updated  INTEGER     NOT NULL DEFAULT 0,
    error_message TEXT,
    CONSTRAINT ck_pipeline_runs_status CHECK (status IN ('running', 'success', 'failed'))
);

CREATE VIEW mart.fact_market_prices AS
SELECT symbol, observation_date, price, currency, unit, source, collected_at
FROM raw.market_prices;

GRANT USAGE ON SCHEMA raw, meta TO oil_loader;
GRANT SELECT, INSERT, UPDATE ON raw.market_prices, meta.pipeline_runs TO oil_loader;
GRANT USAGE ON SEQUENCE raw.market_prices_id_seq, meta.pipeline_runs_id_seq TO oil_loader;

GRANT USAGE ON SCHEMA mart TO oil_app;
GRANT SELECT ON mart.fact_market_prices TO oil_app;
