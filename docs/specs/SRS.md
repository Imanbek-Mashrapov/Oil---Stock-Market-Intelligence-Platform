<!-- Text copy of docs/SRS.docx. The .docx is the authoritative version. -->

# SOFTWARE REQUIREMENTS SPECIFICATION (SRS)

Oil & Stock Market Intelligence Platform

Document Version: 1.0

Status: Draft

Related Documents: BRD v1.1, TRD v1.1

Standard Reference: IEEE 29148

Development Scope: MVP

## 1. Introduction

### 1.1 Purpose

This document specifies the functional and non-functional requirements of the Oil & Stock Market Intelligence Platform.

It defines system behavior, user interactions, external interfaces, data processing requirements, and acceptance conditions.

The document serves as the primary reference for application development, system integration, and software testing.

### 1.2 Product Scope

The platform will collect financial observations from external data providers, process them through an automated Data Engineering pipeline, store them in PostgreSQL, and present analytical results through a Streamlit dashboard.

The application will also provide automated software testing capabilities using Selenium WebDriver and PyTest.

### 1.3 Definitions

| Term | Definition |
|---|---|
| API | Application Programming Interface |
| ETL/ELT | Extract, Transform, Load |
| DAG | Directed Acyclic Graph |
| Market Data | Financial observations and market indicators |
| Kafka Producer | Application publishing events |
| Kafka Consumer | Application receiving events |
| dbt | Data Build Tool |
| Data Mart | Structured analytical dataset |
| Selenium | Browser automation framework |
| Test Case | Documented procedure for verifying functionality |

## 2. Overall System Description

### 2.1 Product Perspective

The platform consists of interconnected data engineering services and an interactive analytical application.

External financial data providers supply market observations. Python collectors retrieve the data and publish validated records to Kafka.

Kafka Consumers load observations into PostgreSQL. dbt transforms the data into analytical models, while Apache Airflow orchestrates the execution of the pipeline.

Streamlit retrieves prepared analytical datasets and displays them through interactive dashboards.

### 2.2 User Classes

General User

Views market indicators.

Selects financial instruments.

Compares historical prices.

Reviews analytical results.

System Administrator / Developer

Configures API credentials.

Monitors data pipelines.

Reviews application logs.

Manages system configuration.

Software Tester

Executes automated tests.

Verifies application workflows.

Reviews test results.

Reports detected defects.

### 2.3 Operating Environment

Operating System: Windows / Linux / macOS.

Programming Language: Python.

Database: PostgreSQL.

Message Broker: Apache Kafka.

Orchestration: Apache Airflow.

Transformation: dbt Core.

Application Framework: Streamlit.

Testing: Selenium WebDriver and PyTest.

Deployment: Docker Compose.

Browser: Google Chrome / Chromium.

## 3. Functional Requirements

### 3.1 Market Data Collection

#### FR-001: External Data Integration

The system shall connect to configured external financial data providers through their REST APIs.

#### FR-002: Data Retrieval

The system shall retrieve available observations for supported financial instruments.

#### FR-003: Hourly Collection Scheduling

The system shall initiate scheduled data collection checks every hour through Apache Airflow.

#### FR-004: Incremental Data Collection

The system shall retrieve newly available observations without unnecessarily reprocessing the complete historical dataset.

#### FR-005: Data Validation

The system shall validate incoming observations before publishing them to Kafka.

#### FR-006: Error Handling

The system shall record API failures and support configurable retry mechanisms.

### 3.2 Kafka Streaming

#### FR-007: Message Publishing

The system shall publish validated financial observations to the market_prices Kafka topic.

#### FR-008: Message Consumption

The Kafka Consumer shall retrieve and process messages from the configured topic.

#### FR-009: Message Validation

The Consumer shall validate message structure, required fields, and data types.

#### FR-010: Duplicate Prevention

The system shall prevent duplicate database records when processing repeated messages.

#### FR-011: Invalid Message Handling

The system shall log invalid messages and prevent them from entering analytical datasets.

### 3.3 Database Management

#### FR-012: Data Persistence

The system shall store retrieved financial observations in PostgreSQL.

#### FR-013: Historical Data Management

The system shall maintain historical observations for supported instruments.

#### FR-014: Data Organization

The database shall separate raw, staging, and analytical data.

#### FR-015: Data Retrieval

The application shall retrieve analytical data from PostgreSQL.

### 3.4 Data Transformation

#### FR-016: SQL Transformations

The system shall transform raw observations into standardized datasets using SQL and dbt.

#### FR-017: Data Quality Validation

The system shall execute dbt tests to validate uniqueness, completeness, and data consistency.

#### FR-018: Daily Returns Calculation

The system shall calculate percentage changes between consecutive available observations.

#### FR-019: Data Alignment

The system shall align selected financial instruments by common observation dates before comparative analysis.

### 3.5 Workflow Orchestration

#### FR-020: Pipeline Scheduling

Apache Airflow shall schedule the main market data pipeline hourly.

#### FR-021: Pipeline Execution

The pipeline shall execute the configured ingestion, validation, loading, and transformation tasks in the required order.

#### FR-022: Pipeline Monitoring

The system shall record execution status and relevant timestamps.

#### FR-023: Pipeline Recovery

The system shall support task retries and controlled re-execution after failures.

### 3.6 Market Dashboard

#### FR-024: Dashboard Initialization

The application shall provide a Market Overview page as the primary interface.

#### FR-025: Market Indicator Display

The dashboard shall display the latest available observations for supported financial instruments.

#### FR-026: Data Freshness Display

The dashboard shall display the observation date and collection timestamp.

#### FR-027: Historical Price Visualization

The application shall display historical price movements using interactive charts.

#### FR-028: Instrument Selection

Users shall be able to select supported financial instruments for analysis.

#### FR-029: Date Filtering

Users shall be able to select a historical date range.

### 3.7 Financial Analytics

#### FR-030: Price Comparison

The system shall compare historical price movements of selected financial instruments.

#### FR-031: Correlation Calculation

The system shall calculate Pearson correlation coefficients for selected instrument pairs.

#### FR-032: Correlation Matrix

The system shall display a correlation matrix for supported instruments.

#### FR-033: Rolling Correlation

The system shall calculate rolling correlation over configurable observation windows.

#### FR-034: Analysis Metadata

The system shall display the analysis period and number of paired observations used in calculations.

### 3.8 Pipeline Monitoring Interface

#### FR-035: Pipeline Status

The application shall display the latest pipeline execution status.

#### FR-036: Last Successful Update

The application shall display the last successful pipeline execution timestamp.

#### FR-037: Data Availability

The application shall indicate when market observations are unavailable or outdated.

### 3.9 Automated Testing

#### FR-038: UI Test Execution

The testing framework shall execute automated browser tests using Selenium WebDriver.

#### FR-039: Workflow Verification

The testing framework shall verify the main user workflows.

#### FR-040: API Testing

The testing framework shall validate available application and data service interfaces.

#### FR-041: Integration Testing

The testing framework shall verify communication between the major system components.

#### FR-042: Test Reporting

The testing framework shall record test execution outcomes, including Pass and Fail results.

## 4. Non-Functional Requirements

### 4.1 Performance

NFR-001: The dashboard should load within three seconds under normal local conditions.

NFR-002: Typical analytical queries should execute within two seconds for the MVP dataset.

NFR-003: The system shall avoid unnecessary repeated requests to external APIs.

### 4.2 Reliability

NFR-004: Failed ingestion tasks shall be logged.

NFR-005: The system shall prevent unintended duplicate observations.

NFR-006: Existing historical data shall remain available during pipeline failures.

### 4.3 Security

NFR-007: API credentials shall be stored in environment variables.

NFR-008: Database credentials shall not be exposed in source code.

NFR-009: Database access shall follow least-privilege principles.

### 4.4 Maintainability

NFR-010: The application shall use modular Python components.

NFR-011: Database schema changes shall be documented.

NFR-012: Technical dependencies shall be documented.

### 4.5 Usability

NFR-013: The dashboard shall provide clear navigation between its main pages.

NFR-014: The application shall display understandable error messages.

NFR-015: Charts shall provide readable labels, units, and time periods.

### 4.6 Portability

NFR-016: The application and its primary infrastructure services shall be deployable through Docker Compose.

## 5. External Interface Requirements

### 5.1 External API Interfaces

The system shall communicate with:

FRED REST API.

EIA Open Data API.

API authentication and request formats shall follow the respective provider documentation.

### 5.2 Database Interface

The application shall connect to PostgreSQL using an appropriate Python database driver or SQLAlchemy.

### 5.3 Message Broker Interface

Python Producer and Consumer components shall communicate through Apache Kafka.

### 5.4 User Interface

Streamlit shall provide the main user interface.

Plotly shall provide interactive financial charts.

### 5.5 Testing Interface

Selenium WebDriver shall interact with the application through a supported web browser.

## 6. Use Cases

#### UC-001: View Market Overview

Primary Actor: General User

Preconditions:

The application is running.

PostgreSQL is accessible.

Analytical market data is available.

Main Flow:

User opens the application.

System loads the Market Overview page.

System retrieves the latest available observations.

System displays financial indicators.

System displays data timestamps.

Alternative Flow:

If data is unavailable, the system displays an appropriate availability message.

Postcondition:

The user can view the available market indicators.

#### UC-002: Compare Oil and Stock Prices

Primary Actor: General User

Preconditions:

Historical market observations exist.

Main Flow:

User opens Price Comparison.

User selects Brent.

User selects S&P 500.

User selects a date range.

User initiates comparison.

System retrieves aligned observations.

System generates a comparative chart.

Alternative Flow:

If insufficient observations exist, the system displays a warning.

Postcondition:

The user can view the comparative price movements.

#### UC-003: Perform Correlation Analysis

Primary Actor: General User

Preconditions:

Sufficient aligned observations are available.

Main Flow:

User opens Correlation Analysis.

User selects financial instruments.

User specifies an analysis period.

System retrieves aligned observations.

System calculates Pearson correlation.

System displays the result and sample size.

Alternative Flow:

If insufficient observations exist, the system displays an appropriate message.

Postcondition:

Correlation results are available for review.

#### UC-004: Monitor Data Pipeline

Primary Actor: System Administrator

Preconditions:

Airflow is configured.

Pipeline execution metadata is available.

Main Flow:

Administrator opens Pipeline Monitoring.

System retrieves pipeline execution metadata.

System displays the latest execution status.

System displays the last successful update.

Administrator reviews any available errors.

Postcondition:

Pipeline execution information is visible.

#### UC-005: Execute Automated UI Tests

Primary Actor: Software Tester

Preconditions:

Streamlit application is running.

Selenium WebDriver is configured.

Test environment is available.

Main Flow:

Tester starts the PyTest suite.

Selenium opens the application.

Selenium navigates through the main pages.

Selenium performs defined user interactions.

Selenium validates displayed results.

PyTest records execution results.

The test report is generated.

Postcondition:

The automated test execution results are available.

## 7. Main User Workflow

The primary application workflow is:

Application Startup → Market Overview → Price Comparison → Instrument Selection → Date Range Selection → Chart Generation → Correlation Analysis → Results Display.

The corresponding Selenium automation shall verify each critical transition.

## 8. Business and Technical Requirement Traceability

| BRD ID | SRS ID | Implementation |
|---|---|---|
| BR-001 | FR-001, FR-002 | Python collectors |
| BR-002 | FR-004, FR-005 | Incremental ingestion |
| BR-003 | FR-003 | Airflow scheduling |
| BR-004 | FR-012, FR-013 | PostgreSQL |
| BR-005 | FR-007–FR-011 | Kafka |
| BR-006 | FR-024–FR-029 | Streamlit |
| BR-007 | FR-030 | Price comparison |
| BR-008 | FR-031–FR-034 | Analytics |
| BR-009 | FR-017 | dbt |
| BR-010 | FR-038–FR-042 | Selenium and PyTest |
| BR-013 | FR-035–FR-037 | Pipeline monitoring |

## 9. System Acceptance Requirements

The MVP shall be accepted when:

The system successfully retrieves observations from configured providers.

The hourly Airflow DAG executes.

Kafka Producer and Consumer process market data messages.

PostgreSQL stores validated observations.

dbt models and quality tests execute successfully.

The Streamlit dashboard displays available market data.

Users can perform price comparison.

Correlation analysis returns valid results.

Pipeline monitoring displays execution information.

Selenium executes the defined critical workflows.

PyTest produces an execution report.

## 10. Limitations

External data providers determine actual observation availability.

Hourly collection scheduling does not guarantee hourly market data updates.

Correlation does not establish causation.

The MVP does not provide investment recommendations.

Financial data coverage depends on provider access and licensing.

Advanced forecasting and real-time trading are excluded.

## 11. Future Enhancements

Potential future improvements include:

Additional crude oil benchmarks.

More international stock market indices.

Advanced econometric models.

Machine learning-based market analysis.

Historical event studies.

Expanded monitoring and alerting.

Cloud deployment.

Additional automated regression tests.

## 12. Conclusion

This SRS establishes the functional behavior and technical quality requirements of the Oil & Stock Market Intelligence Platform.

It provides a foundation for implementation, integration, validation, and automated software testing.

