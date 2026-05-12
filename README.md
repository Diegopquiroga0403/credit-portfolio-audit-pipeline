# Credit Portfolio Audit Pipeline: Data Quality & Compliance

## 📌 Business Context

In highly regulated financial environments (such as banking and fintech), transmitting inaccurate debt collection data to third-party vendors can result in severe regulatory fines (e.g., consumer protection laws, Habeas Data violations) and reputational damage. 

This repository contains a **Proof of Concept (PoC)** of an automated Data Governance and Quality pipeline. It acts as a safety guardrail, auditing a portfolio snapshot against real-time core banking transactions to detect anomalies before data is exported to external vendors.

## 🎯 The Problem it Solves

Data latency and system bugs often create discrepancies in reporting:

1. **The Race Condition (Latency):** Customers paying their debt in full *after* the portfolio cut-off date but *before* the vendor dispatch.

2. **ETL Integrity Bugs:** Accounts marked as 'OPEN' in collections but with zero or negligible balances due to upstream source system errors.

## 🏗️ Architecture & Technical Implementation

This PoC simulates a cloud-based data engineering workflow (conceptually similar to Databricks/BigQuery) using a local in-memory database to ensure PII data privacy while demonstrating complex SQL transformations.

* **Tech Stack:** Python (Pandas, SQLite, Faker), Advanced SQL.

* **Data Generation:** A synthetic factory creates a portfolio of 2,000 accounts and injects a controlled 5% anomaly rate.

* **The Rules Engine:** A modular SQL pipeline using CTEs, `LEFT JOIN` aggregations, and `COALESCE` handling to evaluate constraints without causing Cartesian fan-outs.

## 🚀 How to Run this PoC Locally

1. **Clone the repository and set up the virtual environment:**

   ```bash

   python -m venv venv

   source venv/bin/activate  # On Windows use: venv\Scripts\activate

   pip install faker pandas