# Simulation-Based Decision Support System for Car Rental Operations

This project provides a web-based simulation platform to evaluate pricing strategies, fleet allocations, and market scenarios for a car rental business. It is designed to support an academic-style methodology with scenario analysis, sensitivity analysis, and ROI estimation.

## Quickstart

1. Create and activate a virtual environment (recommended)
2. Install dependencies:
```bash
pip install -r requirements.txt
```
3. Run the Streamlit app:
```bash
streamlit run app/streamlit_app.py
```

## Features (MVP)
- Scenario-driven simulation (demand, pricing, fleet utilization)
- Key KPIs: revenue, utilization, fulfillment, profit
- Basic sensitivity analysis (one-at-a-time)
- Charts and tables for results

## Academic Angle
- Multi-variable modeling: seasonality, competition, economic factors, events
- Customer lifecycle via demand realization and cancellations/no-shows
- Scenario and sensitivity analysis to compare strategies
- ROI and financial implications of decisions

## Structure
- `simulation/`: core simulation modules
- `app/`: Streamlit UI
- `data/`: optional data inputs (not required for MVP)
- `notebooks/`: optional exploratory analysis

## Next Steps
- Add stochastic demand and Monte Carlo runs
- Implement Sobol sensitivity analysis via SALib
- Extend pricing policies and constraints
- Multi-location fleet logistics
