<!-- Text copy of docs/BRD.docx. The .docx is the authoritative version. -->

# BUSINESS REQUIREMENTS DOCUMENT (BRD)

Oil & Stock Market Intelligence Platform

Document Version: 1.1

Status: Updated Draft

Project Type: Academic Software Engineering Project

Development Scope: Minimum Viable Product (MVP)

## 1. Executive Summary

The Oil & Stock Market Intelligence Platform is a web-based financial analytics application designed to collect, process, store, and visualize information from global oil and stock markets.

The platform will integrate external financial data providers, including FRED and EIA, to obtain historical and periodically updated market observations.

The application will provide an interactive analytical interface built with Streamlit, allowing users to monitor crude oil benchmarks, stock market indices, compare historical price movements, and investigate statistical relationships between oil and equity markets.

The project will incorporate modern Data Engineering technologies, including Apache Kafka, PostgreSQL, dbt Core, and Apache Airflow. An automated software testing framework based on Selenium WebDriver and PyTest will validate the application and its principal user workflows.

The initial implementation will follow an MVP approach, prioritizing core functionality, reliable data processing, and demonstrable automated testing.

## 2. Business Background

Oil prices influence numerous economic activities, including international trade, energy production, transportation, industrial costs, and inflation expectations.

Financial markets also react to economic developments and geopolitical events that may affect energy prices.

Analyzing relationships between oil benchmarks and stock market indices requires collecting data from different sources, aligning historical observations, and applying consistent analytical methods.

The proposed platform will consolidate selected market indicators into one analytical environment.

## 3. Business Problem Statement

The project addresses the following problems:

Market information is distributed across multiple external providers.

Historical financial data requires normalization before meaningful comparison.

Manual data collection and analysis are time-consuming.

Users need a unified environment for monitoring oil and stock market indicators.

Data pipelines and analytical applications require systematic quality validation.

Manual verification of application functionality is insufficient for repeated testing.

## 4. Project Objectives

The project objectives are:

Establish an automated financial data collection process.

Implement hourly pipeline orchestration.

Introduce Kafka-based data transmission.

Store historical market observations in PostgreSQL.

Transform and validate data using dbt Core.

Provide an interactive Streamlit dashboard.

Implement financial time-series and correlation analysis.

Automate critical application workflows using Selenium.

Demonstrate Data Engineering and Software Testing practices.

## 5. Stakeholder Analysis

| Stakeholder | Interest |
|---|---|
| Project Owner / Student | Development and maintenance |
| Academic Supervisor | Evaluation of academic and technical requirements |
| Financial Market Analysts | Monitoring financial indicators |
| Energy Industry Professionals | Oil market analysis |
| Students and Researchers | Educational and research applications |
| External Data Providers | Supplying market observations |

## 6. Target Users

### 6.1 Financial Market Analysts

Users interested in comparing oil price movements with stock market performance.

### 6.2 Energy Industry Professionals

Users interested in monitoring crude oil benchmarks and related financial indicators.

### 6.3 Students and Researchers

Users conducting educational or research activities involving financial time series.

## 7. Project Scope

### 7.1 In Scope — MVP

A. Market Data Collection

Retrieve Brent and WTI prices.

Retrieve S&P 500 and NASDAQ Composite observations.

Retrieve VIX data.

Retrieve Dubai crude data where available.

Support additional oil benchmarks when accessible.

Check available sources for new observations every hour.

Maintain historical records.

B. Data Engineering

Implement Python API collectors.

Implement Kafka Producer and Consumer.

Store raw observations in PostgreSQL.

Develop SQL transformations.

Implement dbt models and data quality tests.

Use Airflow for pipeline orchestration.

Implement error logging and retry mechanisms.

C. Financial Analytics

Historical price visualization.

Comparison of selected financial instruments.

Daily percentage returns.

Pearson correlation analysis.

Rolling correlation analysis.

Date-range filtering.

D. Application Development

Develop a Streamlit dashboard.

Provide interactive financial charts using Plotly.

Display market data freshness.

Display data pipeline status.

Provide analytical results.

E. Software Testing

Prepare a Test Strategy.

Develop 10–20 Test Cases.

Implement Selenium browser automation.

Implement PyTest-based test execution.

Test principal user workflows.

Perform integration and data quality testing.

Generate test execution reports.

### 7.2 Out of Scope

The following are excluded from the MVP:

Real-time trading.

Brokerage integration.

Automated investment decisions.

Production-grade financial forecasting.

Advanced machine learning models.

Enterprise-scale distributed infrastructure.

Dedicated React frontend.

Separate FastAPI backend.

Commercial market data subscriptions.

## 8. Business Requirements

| ID | Requirement | Priority |
|---|---|---|
| BR-001 | Centralize selected oil and stock market data. | High |
| BR-002 | Automate market data collection. | High |
| BR-003 | Check external sources hourly for new observations. | High |
| BR-004 | Maintain historical financial observations. | High |
| BR-005 | Support Kafka-based data transmission. | High |
| BR-006 | Provide an interactive market dashboard. | High |
| BR-007 | Allow comparison of oil and stock market indicators. | High |
| BR-008 | Provide correlation analysis. | High |
| BR-009 | Support historical date filtering. | Medium |
| BR-010 | Display the latest available observation and update timestamp. | High |
| BR-011 | Implement automated data quality validation. | High |
| BR-012 | Support automated software testing. | High |
| BR-013 | Provide pipeline execution status. | High |

## 9. Business Success Criteria

The MVP will be considered successful when:

At least two external data providers are integrated.

The pipeline checks for new observations hourly.

Kafka Producer and Consumer successfully exchange market data.

PostgreSQL stores historical observations.

dbt transformations and data quality tests execute successfully.

Airflow orchestrates the main pipeline.

Streamlit displays selected financial indicators.

Users can compare oil prices and stock indices.

Correlation analysis produces valid results.

Selenium executes the defined critical user workflows.

Test results are documented and demonstrable.

## 10. Business Constraints

The system primarily uses free data sources.

Data availability depends on external providers.

Hourly collection checks do not guarantee hourly publication of observations.

Different instruments have different publication frequencies and trading calendars.

The initial implementation is limited to MVP functionality.

The application is intended for educational and analytical purposes.

## 11. Assumptions and Dependencies

FRED and EIA API access is available.

API limits are sufficient for hourly polling.

PostgreSQL is the central relational database.

Kafka is available in the development environment.

Airflow executes the scheduled pipeline.

Streamlit is used as the application interface.

The system operates in a Docker-based or local environment.

## 12. Risks and Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| API unavailability | Missing updates | Retries and error logging |
| Rate limits | Failed collection | Request management |
| Different publication frequencies | Stale observations | Track observation dates separately |
| Kafka failures | Interrupted ingestion | Retry and message recovery |
| Duplicate messages | Duplicate records | Idempotent database loading |
| Airflow failures | Delayed processing | Monitoring and task retries |
| Selenium instability | False test failures | Stable Streamlit element keys |
| Missing observations | Incomplete analysis | Data quality validation |

## 13. Acceptance Criteria

The MVP must demonstrate:

Successful application startup.

Retrieval of market observations.

Hourly pipeline scheduling.

Kafka message transmission.

PostgreSQL storage.

dbt transformation execution.

Airflow DAG execution.

Streamlit dashboard functionality.

Financial comparison and correlation analysis.

Successful execution of defined Selenium workflows.

Documented test results.

## 14. Conclusion

The platform will integrate financial data collection, Data Engineering, analytical visualization, and automated software testing into one modular application.

The MVP will prioritize reliable data processing and functional demonstration rather than enterprise-scale infrastructure or advanced financial prediction.

