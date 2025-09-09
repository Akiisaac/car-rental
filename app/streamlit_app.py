import streamlit as st
import pandas as pd
from simulation.engine import run_simulation
from simulation.scenario import Scenario, PricingStrategy
from simulation.sensitivity import one_at_a_time_sensitivity


def default_scenario() -> Scenario:
	return Scenario(
		name="Baseline",
		days=90,
		locations=1,
		fleet_size=120,
		avg_rental_length_days=3.0,
		utilization_target=0.75,
		base_daily_demand=90.0,
		price_elasticity=-0.6,
		competitor_index=1.0,
		economic_index=1.0,
		event_days={20: 0.4, 55: 0.25},
		seasonality=[1.0, 0.95, 1.0, 1.05, 1.1, 1.15, 1.2, 1.15, 1.1, 1.05, 1.0, 0.95],
		pricing=PricingStrategy(type="demand_based", base_price=70.0, min_price=35.0, max_price=180.0, margin_pct=0.25),
		variable_cost_per_day=16.0,
		fixed_cost_per_car_per_day=9.0,
		cancellation_rate=0.06,
		no_show_rate=0.02,
	)


def sidebar_scenario_inputs(base: Scenario) -> Scenario:
	st.sidebar.header("Scenario Inputs")
	name = st.sidebar.text_input("Scenario name", value=base.name)
	days = st.sidebar.number_input("Simulation days", min_value=14, max_value=365, value=base.days)
	fleet_size = st.sidebar.number_input("Fleet size", min_value=10, max_value=5000, value=base.fleet_size)
	base_demand = st.sidebar.number_input("Base daily demand", min_value=5.0, max_value=10000.0, value=base.base_daily_demand)
	price_elasticity = st.sidebar.slider("Price elasticity", min_value=-2.0, max_value=0.0, value=base.price_elasticity, step=0.05)
	competitor_index = st.sidebar.slider("Competitor index", min_value=0.5, max_value=1.5, value=float(base.competitor_index), step=0.05)
	economic_index = st.sidebar.slider("Economic index", min_value=0.5, max_value=1.5, value=float(base.economic_index), step=0.05)
	avg_len = st.sidebar.slider("Avg rental length (days)", min_value=1.0, max_value=14.0, value=float(base.avg_rental_length_days), step=0.5)
	util_target = st.sidebar.slider("Utilization target", min_value=0.5, max_value=0.95, value=float(base.utilization_target), step=0.01)
	pricing_type = st.sidebar.selectbox("Pricing strategy", options=["fixed", "cost_plus", "demand_based"], index=["fixed","cost_plus","demand_based"].index(base.pricing.type))
	base_price = st.sidebar.number_input("Base price", min_value=10.0, max_value=500.0, value=base.pricing.base_price)
	min_price = st.sidebar.number_input("Min price", min_value=5.0, max_value=base_price, value=base.pricing.min_price)
	max_price = st.sidebar.number_input("Max price", min_value=base_price, max_value=1000.0, value=base.pricing.max_price)
	margin_pct = st.sidebar.slider("Margin % (cost-plus)", min_value=0.0, max_value=1.0, value=float(base.pricing.margin_pct), step=0.05)
	var_cost = st.sidebar.number_input("Variable cost/day", min_value=0.0, max_value=200.0, value=base.variable_cost_per_day)
	fix_cost = st.sidebar.number_input("Fixed cost/car/day", min_value=0.0, max_value=200.0, value=base.fixed_cost_per_car_per_day)

	seasonality = base.seasonality

	return Scenario(
		name=name,
		days=int(days),
		locations=1,
		fleet_size=int(fleet_size),
		avg_rental_length_days=float(avg_len),
		utilization_target=float(util_target),
		base_daily_demand=float(base_demand),
		price_elasticity=float(price_elasticity),
		competitor_index=float(competitor_index),
		economic_index=float(economic_index),
		event_days=base.event_days,
		seasonality=seasonality,
		pricing=PricingStrategy(
			type=pricing_type,
			base_price=float(base_price),
			min_price=float(min_price),
			max_price=float(max_price),
			margin_pct=float(margin_pct),
		),
		variable_cost_per_day=float(var_cost),
		fixed_cost_per_car_per_day=float(fix_cost),
		cancellation_rate=base.cancellation_rate,
		no_show_rate=base.no_show_rate,
	)


st.set_page_config(page_title="Car Rental Simulation DSS", layout="wide")

st.title("Car Rental Decision Support Simulator")
base = default_scenario()
scenario = sidebar_scenario_inputs(base)

run = st.sidebar.button("Run Simulation")

if run:
	results = run_simulation(scenario)
	kpis = results["kpis"]
	st.subheader("KPIs")
	col1, col2, col3, col4 = st.columns(4)
	col1.metric("Revenue", f"${kpis['total_revenue']:,.0f}")
	col2.metric("Profit", f"${kpis['total_profit']:,.0f}")
	col3.metric("Utilization", f"{kpis['avg_utilization']*100:.1f}%")
	col4.metric("Fulfillment", f"{kpis['fulfillment_rate']*100:.1f}%")

	st.subheader("Daily Metrics")
	df = results["daily"]
	st.line_chart(df.set_index("day")[
		["price","demand","served_demand","available_cars","utilization"]
	])

	st.subheader("Sensitivity (One-at-a-time)")
	params = {
		"base_daily_demand": (scenario.base_daily_demand*0.8, scenario.base_daily_demand*1.2),
		"price_elasticity": (scenario.price_elasticity*1.2, scenario.price_elasticity*0.8),
		"competitor_index": (0.8, 1.2),
		"economic_index": (0.8, 1.2),
	}
	sens = one_at_a_time_sensitivity(scenario, params=params)
	st.dataframe(pd.DataFrame(sens).set_index("parameter"))
else:
	st.info("Set your scenario on the left and click 'Run Simulation'.")

