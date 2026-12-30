# UPI Pulse: Live Payment Failure Monitor

## Problem
Failed UPI payments frustrate customers and cost revenue. This project shows where failures are rising, in near real time.

**Note:** All data is simulated for learning. SBI outages are deliberately generated to test the alerts.

## Flow
Python generator -> MySQL -> SQL / pandas -> Streamlit dashboard

## Features
- Dashboard refreshes every 5 seconds
- KPIs: transactions, success rate, failed value
- Alert when overall failure rate crosses 10% in the last 5 minutes
- Bank alert when a bank crosses 15% (minimum 20 transactions)
- Rule-based root cause analysis button
- AI assistant (Llama 3.2 via Ollama) suggests next steps; Python does the calculations.

## Screenshots
![Dashboard](docs/dashboard.png)
![Alert](docs/alert.png)
![Analysis](docs/analysis.png)

## How to run
1. `pip install -r requirements.txt`
2. Run `sql/schema.sql` in MySQL
3. Create `.env` with `DB_PASSWORD=your_password`
4. `python python/generator.py`
5. In a second terminal: `streamlit run python/dashboard.py`

## Power BI report
Bank-wise failure rate, city-wise failed value and failure trend over time.

![Power BI](docs/powerbi.png)
