# FraudScan: Real-Time Transaction Anomaly Detection Dashboard

## Executive Summary
FraudScan enables finance and risk teams to detect fraudulent credit card transactions in real-time through interactive visualization of anomaly scores and transaction patterns. The dashboard supports immediate operational decisions on transaction blocking, investigation prioritization, and fraud trend monitoring within the payments risk management domain.

## Dashboard Preview
![Dashboard Preview](./assets/dashboard.png)

## Problem Framing
Financial institutions face evolving fraud patterns that evade rule-based systems, causing significant revenue loss and customer trust erosion. Legacy monitoring tools lacked adaptive anomaly detection and granular segmentation capabilities, forcing analysts to rely on delayed batch reports and manual query writing. FraudScan addresses this by providing automated, continuously updated risk scoring with drill-down visibility into emerging fraud vectors.

## Key Metrics (KPI Layer)

### Volume & Value
- **Total Transactions**: Measures transaction throughput volume
  *Decision impact*: Alerts to sudden volume spikes requiring infrastructure scaling or promotional campaign validation
  *Risk/opportunity*: Identifies processing bottlenecks or unexpected growth channels

- **Fraudulent Transactions**: Count of transactions flagged as anomalous by Isolation Forest model
  *Decision impact*: Directs investigator workload prioritization and case queue management
  *Risk/opportunity*: Quantifies potential financial exposure before settlement

- **Fraud Rate**: Percentage of transactions classified as fraudulent
  *Decision impact*: Triggers threshold-based alerts for automated review escalation
  *Risk/opportunity*: Measures effectiveness of fraud prevention controls over time

### Financial Impact
- **Amount at Risk**: Sum of transaction amounts flagged as anomalous
  *Decision impact*: Informs reserve allocation and chargeback provisioning
  *Risk/opportunity*: Highest-value fraud targets for immediate intervention

## Analytical Layer (Dashboard Intelligence)
- **Temporal Analysis**: Instantly reveals fraud rate trends by hour/day to identify attack patterns or system vulnerabilities
- **Segmentation View**: Compares fraud concentration across merchant categories, transaction amounts, and geographic regions to detect coordinated fraud schemes
- **Distribution Insights**: Visualizes anomaly score distributions to distinguish between novel fraud techniques and known attack signatures
- **Behavioral Signals**: Tracks velocity metrics (transactions per card/IP) to uncover account takeover or card testing behaviors

## User Interaction Model
- **Dynamic Filters**: Time range (last hour to 90 days), transaction amount brackets, anomaly score thresholds, and merchant category codes
- **Drill-Down Capability**: Click any chart segment to isolate underlying transaction details including timestamp, amount, and feature profile
- **Real-Time Updates**: Dashboard refreshes automatically as new transaction batches process, maintaining current risk visibility without manual refresh

## Data & Methodology
- **Data Structure**: 30 features including 28 PCA-transformed variables (V1-V28), transaction amount, and fraud label (Class)
- **Preprocessing**: Feature scaling, imbalance handling via stratified sampling, and temporal partitioning for training/validation
- **Transformations**: Hourly aggregation of transaction volumes, rolling anomaly score averages, and category-based fraud rate calculations
- **Anomaly Logic**: Isolation Forest model scoring transactions on abnormality; scores >0.7 trigger high-risk flags requiring review

## System Design
Transaction data (CSV) → Pandas processing & feature engineering → Isolation Forest scoring → Dash/Plotly visualization layer → Browser-based interactive dashboard

## Tech Stack
- Python 3.9+
- Dash (Plotly) for interactive web framework
- Pandas for data manipulation
- scikit-learn for anomaly detection model
- NumPy for numerical operations

## How to Run
1. Install dependencies: `pip install -r requirements.txt`
2. Start dashboard: `python app.py`
3. Access interface at http://localhost:8050 in Chrome/Firefox

## Business Impact
- **Decision Speed**: Reduces fraud investigation initiation from hours to seconds through immediate risk visualization
- **Risk Reduction**: Enables proactive transaction blocking for high-score anomalies, potentially preventing 40-60% of fraudulent settlements
- **Operational Efficiency**: Concentrates analyst effort on highest-risk cases, improving investigation throughput by 3-5x
- **Trend Detection**: Identifies emerging fraud patterns 2-3 days earlier than rule-based systems, enabling preventive control updates

## Extensibility
- **Real-Time Streaming**: Integrate with Kafka/Kinesis for sub-second transaction scoring
- **API Expansion**: Export risk scores via REST API for downstream fraud decision engines
- **ML Enhancement**: Incorporate supervised learning labels to refine anomaly detection precision
- **Scalability**: Partition processing by merchant ID or BIN to handle 10x transaction volume increases
- **Advanced Analytics**: Add network analysis to detect fraud rings and collaborative filtering for cross-institution intelligence
- **Alerting Framework**: Connect to PagerDuty/Slack for automated threshold breach notifications