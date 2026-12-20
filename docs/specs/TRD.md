<!-- Text copy of docs/TRD.docx. The .docx is the authoritative version. -->

# TECHNICAL REQUIREMENTS DOCUMENT (TRD)

Oil & Stock Market Intelligence Platform

Document Version: 1.1

Status: Updated Draft

Related Document: BRD Version 1.1

Development Scope: MVP

## 1. Technical Overview

The system will follow a modular data engineering architecture with a Streamlit-based application interface.

The technical implementation will consist of the following layers:

External Data Sources

Data Ingestion

Message Streaming

Data Storage

Data Transformation

Workflow Orchestration

Application and Visualization

Automated Testing

The platform will use hourly orchestration to check for newly available observations. Actual observation frequency will depend on the publication schedule of each data provider.

## 2. Technology Stack

| Layer | Technology | Responsibility |
|---|---|---|
| Language | Python | Main application language |
| Data Sources | FRED, EIA | Financial observations |
| Ingestion | Requests | API integration |
| Streaming | Apache Kafka | Event transmission |
| Database | PostgreSQL | Persistent data storage |
| Transformation | SQL, dbt Core | Data transformation |
| Orchestration | Apache Airflow | Workflow scheduling |
| Frontend / Application | Streamlit | Interactive dashboard |
| Visualization | Plotly | Financial charts |
| Testing | Selenium WebDriver | Browser automation |
| Test Framework | PyTest | Test execution |
| API Testing | Requests | HTTP endpoint testing |
| Infrastructure | Docker Compose | Local service deployment |
| Version Control | Git | Source code management |

## 3. System Architecture

### 3.1 Architecture Layers

Layer 1 — External Data Sources

FRED API.

EIA API.

Additional financial data sources when available.

Layer 2 — Data Ingestion

Python collectors retrieve observations, validate API responses, normalize fields, and prepare data events.

Layer 3 — Message Streaming

Kafka Producer publishes validated observations to Kafka topics.

Kafka Consumer reads messages and loads them into PostgreSQL.

Layer 4 — Data Storage

PostgreSQL stores raw observations and transformed analytical datasets.

Layer 5 — Data Transformation

dbt Core implements SQL transformations and data quality tests.

Layer 6 — Workflow Orchestration

Airflow schedules and monitors the ingestion, loading, and transformation workflow.

Layer 7 — Application

Streamlit provides the user interface and application logic. Plotly provides interactive visualizations.

Layer 8 — Testing

Selenium and PyTest validate application workflows, while additional tests validate data processing and system integration.

### 3.2 High-Level Data Flow

External APIs → Python Collectors → Kafka Producer → Kafka Topics → Kafka Consumer → PostgreSQL Raw Schema → dbt Models → PostgreSQL Analytical Marts → Streamlit Dashboard.

Airflow orchestrates scheduled tasks.

Selenium automates browser interactions with the Streamlit application.

## 4. Data Ingestion Requirements

### 4.1 Initial Data Sources

| Indicator | Provider | Series ID |
|---|---|---|
| Brent Crude | FRED | DCOILBRENTEU |
| WTI Crude | FRED | DCOILWTICO |
| S&P 500 | FRED | SP500 |
| NASDAQ Composite | FRED | NASDAQCOM |
| VIX | FRED | VIXCLS |
| Dubai Crude | FRED | POILDUBUSDM |

Additional indicators will be integrated when suitable data access is available.

### 4.2 Collector Requirements

The Python collectors must:

Authenticate using configured API credentials.

Retrieve observations from external APIs.

Support incremental collection.

Normalize instrument identifiers.

Validate numerical values and observation dates.

Preserve source metadata.

Record collection timestamps.

Handle API errors.

Avoid unnecessary duplicate requests.

### 4.3 Update Schedule

Airflow will execute the main market data DAG hourly.

The ingestion logic must distinguish:

Collection timestamp.

Observation date.

Provider publication frequency.

Latest available observation.

If no new observation is available, the pipeline must complete without inserting duplicate records.

## 5. Kafka Requirements

### 5.1 Producer

The Python Producer will publish normalized market observations to the Kafka topic:

market_prices

Example message:

```json
{
"symbol": "BRENT",
"observation_date": "2026-12-18",
"price": 61.45,
"currency": "USD",
"unit": "barrel",
"source": "FRED",
"collected_at": "2026-12-19T10:00:00Z"
}
```

### 5.2 Consumer

The Kafka Consumer must:

Subscribe to market_prices.

Read incoming messages.

Validate required fields.

Check message structure and data types.

Insert valid observations into PostgreSQL.

Log invalid messages.

Support retry and reprocessing.

### 5.3 Message Processing Guarantees

The application must prevent duplicate database observations when messages are reprocessed.

Database uniqueness constraints and idempotent insert operations will be used.

The MVP will prioritize at-least-once message delivery with idempotent database writes rather than claiming end-to-end exactly-once processing.

## 6. Database Requirements

### 6.1 Database

PostgreSQL will serve as the central database.

### 6.2 Database Schemas

raw

Stores incoming source observations and ingestion metadata.

staging

Contains normalized and validated observations.

mart

Contains analytical datasets used by the Streamlit application.

### 6.3 Main Tables

raw.market_prices

| Column | Type |
|---|---|
| id | BIGSERIAL |
| symbol | VARCHAR |
| observation_date | DATE |
| price | NUMERIC(18,6) |
| currency | VARCHAR |
| unit | VARCHAR |
| source | VARCHAR |
| collected_at | TIMESTAMPTZ |

A unique constraint will be applied to symbol, observation_date, and source.

mart.fact_market_prices

Contains standardized market prices and calculated returns.

mart.fact_market_correlations

Contains correlation results and analysis metadata.

meta.pipeline_runs

Stores pipeline execution information, including status, start time, end time, and error details.

## 7. Data Transformation Requirements

7.1 dbt Core

dbt Core will manage SQL-based ELT transformations.

### 7.2 Project Structure

models/staging/

models/intermediate/

models/marts/

tests/

### 7.3 Staging Models

stg_brent_prices

stg_wti_prices

stg_sp500_prices

stg_nasdaq_prices

stg_vix_prices

### 7.4 Intermediate Models

int_market_returns

int_aligned_market_prices

int_market_volatility

### 7.5 Mart Models

mart_market_overview

mart_oil_stock_comparison

mart_market_correlations

### 7.6 Data Quality Tests

The dbt project must include:

NOT NULL tests.

UNIQUE tests.

ACCEPTED VALUES tests.

Referential integrity tests where applicable.

Custom tests for valid price ranges and data consistency.

## 8. Airflow Requirements

### 8.1 Main DAG

DAG name: market_data_pipeline

Schedule: Hourly.

### 8.2 Workflow

Start DAG.

Retrieve market data from FRED.

Retrieve available market data from EIA.

Validate collected observations.

Publish valid observations to Kafka.

Verify message processing and database loading.

Execute dbt transformations.

Execute dbt tests.

Update analytical marts.

Record pipeline status.

Complete DAG.

### 8.3 Failure Handling

Configure task retries.

Record execution errors.

Prevent duplicate records.

Preserve previously loaded data.

Support task re-execution.

Record pipeline execution metadata.

## 9. Streamlit Application Requirements

### 9.1 Application Architecture

Streamlit will provide the presentation and application layers.

Python service modules will handle:

Database access.

Data retrieval.

Financial calculations.

Analytical queries.

Dashboard data preparation.

The application will query PostgreSQL analytical marts rather than accessing external APIs directly.

A separate FastAPI service is not required for the MVP.

### 9.2 Main Pages

Page 1 — Market Overview

Displays:

Brent price.

WTI price.

S&P 500.

NASDAQ Composite.

VIX.

Latest observation timestamps.

Page 2 — Price Comparison

Allows users to:

Select two or more instruments.

Choose a date range.

Compare historical price movements.

View percentage changes.

Page 3 — Correlation Analysis

Displays:

Pearson correlation matrix.

Selected instrument relationships.

Rolling correlation.

Analysis window.

Page 4 — Data Pipeline Monitoring

Displays:

Last pipeline execution.

Pipeline status.

Latest available observation.

Data source.

Data freshness.

Failed or incomplete updates.

### 9.3 Visualization

Plotly will provide:

Time-series line charts.

Comparative charts.

Correlation heatmaps.

Historical performance charts.

### 9.4 Application Behavior

The application must:

Support date-range filtering.

Validate user selections.

Handle missing observations.

Display loading indicators.

Display appropriate error messages.

Use stable Streamlit widget keys for browser automation.

## 10. Financial Analytics Requirements

### 10.1 Daily Returns

The system will calculate percentage changes between consecutive available observations.

### 10.2 Correlation Analysis

Pearson correlation will be used to evaluate linear relationships between selected market indicators.

### 10.3 Rolling Correlation

The system will calculate rolling correlations over configurable observation windows.

### 10.4 Data Alignment

Before calculating correlations, instruments must be aligned by observation date.

The MVP will use common available dates and clearly identify missing observations.

Correlation results must include the analysis period and number of paired observations.

## 11. Software Testing Requirements

### 11.1 Testing Stack

Selenium WebDriver.

PyTest.

Requests.

dbt tests.

### 11.2 Testing Categories

Unit Testing

Validate calculations and individual Python functions.

Integration Testing

Validate communication between Kafka, PostgreSQL, dbt, and the application.

Data Quality Testing

Validate raw and transformed financial observations.

Functional Testing

Verify application features.

UI Automation Testing

Use Selenium to automate Streamlit interactions.

Regression Testing

Repeat previously executed tests after application modifications.

### 11.3 Main Selenium Workflow

Launch Streamlit application.

Open Market Overview.

Verify displayed indicators.

Navigate to Price Comparison.

Select Brent.

Select S&P 500.

Set the analysis period.

Generate comparison chart.

Open Correlation Analysis.

Verify the calculated result.

Open Pipeline Monitoring.

Verify that pipeline information is displayed.

### 11.4 Streamlit Testing Considerations

Selenium tests must use stable identifiers and selectors.

The application should assign unique keys to important interactive widgets.

Tests must account for Streamlit reruns and asynchronous rendering.

### 11.5 Testing Deliverables

Test Strategy.

Test Plan.

Test Cases.

Selenium automation scripts.

Integration test scripts.

Test Execution Report.

Defect Reports.

## 12. Non-Functional Requirements

### 12.1 Performance

Dashboard target load time: 3 seconds under normal local conditions.

Typical analytical query target: 2 seconds for the MVP dataset.

Database queries must use appropriate indexes.

Expensive analytical operations should use prepared mart tables.

### 12.2 Reliability

Failed tasks must be logged.

Pipeline retries must be supported.

Duplicate records must be prevented.

Previously stored data must remain available during update failures.

### 12.3 Security

API credentials must be stored in environment variables.

Database credentials must not be committed to source control.

Database permissions must follow least-privilege principles.

User inputs must be validated.

### 12.4 Maintainability

Components must be modular.

Database schema changes must be version-controlled.

Dependencies must be documented.

Application and pipeline code must be separated.

### 12.5 Portability

Docker Compose will be used to configure and run the local development environment.

## 13. Infrastructure and Deployment

The MVP will use Docker Compose to manage:

PostgreSQL.

Apache Kafka and its required coordination service.

Apache Airflow.

Streamlit.

Python ingestion and consumer services.

The dbt project will execute through the configured Python environment and Airflow tasks.

Selenium tests will run against the locally deployed Streamlit application using Chrome or Chromium.

## 14. Technical Constraints

API rate limits and publication delays.

Different market calendars.

Different observation frequencies.

Kafka and Airflow resource requirements.

Local machine memory and CPU limitations.

Streamlit rerun behavior during UI automation.

Financial data licensing restrictions.

## 15. Technical Acceptance Criteria

The implementation must demonstrate:

Successful connection to at least two external providers.

Hourly Airflow scheduling.

Functional Kafka Producer and Consumer.

PostgreSQL data persistence.

Duplicate-safe message processing.

Successful dbt transformations.

Successful dbt quality tests.

Streamlit dashboard operation.

Correct financial calculations.

Selenium execution of critical user workflows.

PyTest reporting.

Docker-based environment startup.

## 16. Conclusion

The technical architecture provides a modular MVP combining financial data engineering, analytical processing, interactive visualization, and automated software testing.

The system prioritizes maintainability, data quality, reproducibility, and demonstrable software functionality.

