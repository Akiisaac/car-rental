import streamlit as st
import pandas as pd
import numpy as np
import sys
import os
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Add the parent directory to the Python path so we can import simulation modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulation.engine import run_simulation
from simulation.scenario import Scenario, PricingStrategy
from simulation.sensitivity import one_at_a_time_sensitivity
from simulation.roi import calculate_roi_metrics, calculate_npv_irr, scenario_financial_comparison
from simulation.monte_carlo import monte_carlo_simulation, monte_carlo_comparison
from simulation.sobol_analysis import sobol_sensitivity_analysis, format_sobol_results, parameter_importance_ranking
from simulation.export import export_simulation_results, generate_academic_report, create_comparison_table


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

st.title("🚗 Car Rental Decision Support System")
st.markdown("*Academic-Level Simulation Platform for Strategic Decision Making*")

# Sidebar configuration
st.sidebar.header("📊 Analysis Configuration")
analysis_type = st.sidebar.selectbox(
    "Analysis Type",
    ["Basic Simulation", "Monte Carlo Analysis", "Sobol Sensitivity", "Scenario Comparison"]
)

base = default_scenario()
scenario = sidebar_scenario_inputs(base)

# Advanced options
st.sidebar.header("🔬 Advanced Options")
if analysis_type == "Monte Carlo Analysis":
    n_runs = st.sidebar.slider("Number of Monte Carlo runs", 100, 2000, 500)
elif analysis_type == "Sobol Sensitivity":
    n_samples = st.sidebar.slider("Sobol samples", 500, 2000, 1000)

run = st.sidebar.button("🚀 Run Analysis", type="primary")

if run:
    with st.spinner("Running simulation..."):
        results = run_simulation(scenario)
        roi_metrics = calculate_roi_metrics(scenario, results)
        npv_irr = calculate_npv_irr(scenario, results)
    
    # Main KPIs
    st.subheader("📈 Key Performance Indicators")
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Revenue", f"${results['kpis']['total_revenue']:,.0f}")
    col2.metric("Profit", f"${results['kpis']['total_profit']:,.0f}")
    col3.metric("Utilization", f"{results['kpis']['avg_utilization']*100:.1f}%")
    col4.metric("Fulfillment", f"{results['kpis']['fulfillment_rate']*100:.1f}%")
    col5.metric("ROI", f"{roi_metrics['roi_annualized']*100:.1f}%")
    
    # Financial Analysis
    st.subheader("💰 Financial Analysis")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Payback Period", f"{roi_metrics['payback_years']:.1f} years")
    col2.metric("Net Margin", f"{roi_metrics['net_margin']*100:.1f}%")
    col3.metric("NPV", f"${npv_irr['npv']:,.0f}")
    col4.metric("IRR", f"{npv_irr['irr']*100:.1f}%")
    
    # Daily metrics visualization
    st.subheader("📊 Daily Operations")
    df = results["daily"]
    
    # Create interactive plotly charts
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=("Price & Demand", "Utilization", "Revenue & Profit", "Fleet Status"),
        specs=[[{"secondary_y": True}, {"secondary_y": False}],
               [{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    # Price and demand
    fig.add_trace(go.Scatter(x=df["day"], y=df["price"], name="Price", line=dict(color="blue")), row=1, col=1)
    fig.add_trace(go.Scatter(x=df["day"], y=df["demand"], name="Demand", line=dict(color="red")), row=1, col=1, secondary_y=True)
    
    # Utilization
    fig.add_trace(go.Scatter(x=df["day"], y=df["utilization"], name="Utilization", line=dict(color="green")), row=1, col=2)
    
    # Revenue and profit
    fig.add_trace(go.Scatter(x=df["day"], y=df["revenue"], name="Revenue", line=dict(color="purple")), row=2, col=1)
    fig.add_trace(go.Scatter(x=df["day"], y=df["profit"], name="Profit", line=dict(color="orange")), row=2, col=1)
    
    # Available cars
    fig.add_trace(go.Scatter(x=df["day"], y=df["available_cars"], name="Available Cars", line=dict(color="brown")), row=2, col=2)
    
    fig.update_layout(height=600, showlegend=True, title_text="Daily Operations Dashboard")
    st.plotly_chart(fig, use_container_width=True)
    
    # Analysis-specific sections
    if analysis_type == "Monte Carlo Analysis":
        st.subheader("🎲 Monte Carlo Analysis")
        with st.spinner("Running Monte Carlo simulation..."):
            mc_results = monte_carlo_simulation(scenario, n_runs=n_runs)
        
        mc_stats = mc_results["statistics"]
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Expected Profit", f"${mc_stats['profit']['mean']:,.0f}", f"±${mc_stats['profit']['std']:,.0f}")
        col2.metric("Value at Risk (95%)", f"${mc_stats['risk']['var_95']:,.0f}")
        col3.metric("P(Loss)", f"{mc_stats['risk']['probability_negative_profit']*100:.1f}%")
        
        # Profit distribution
        fig_hist = px.histogram(
            x=mc_results["profit_distribution"],
            nbins=50,
            title="Profit Distribution",
            labels={"x": "Profit ($)", "y": "Frequency"}
        )
        fig_hist.add_vline(x=mc_stats['profit']['mean'], line_dash="dash", line_color="red", annotation_text="Mean")
        st.plotly_chart(fig_hist, use_container_width=True)
    
    elif analysis_type == "Sobol Sensitivity":
        st.subheader("🔍 Sobol Sensitivity Analysis")
        with st.spinner("Running Sobol analysis..."):
            sobol_results = sobol_sensitivity_analysis(scenario, n_samples=n_samples)
        
        sobol_df = format_sobol_results(sobol_results)
        
        # Parameter importance chart
        fig_sobol = px.bar(
            sobol_df,
            x="Parameter",
            y="Total_Order_Index",
            title="Parameter Importance (Sobol Total Order Indices)",
            labels={"Total_Order_Index": "Importance Index", "Parameter": "Parameter"}
        )
        fig_sobol.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_sobol, use_container_width=True)
        
        st.subheader("Parameter Rankings")
        rankings = parameter_importance_ranking(sobol_results)
        for i, (param, index, importance) in enumerate(rankings):
            st.write(f"{i+1}. **{param}**: {index:.3f} ({importance})")
    
    # Basic sensitivity analysis
    st.subheader("📊 One-at-a-time Sensitivity")
    params = {
        "base_daily_demand": (scenario.base_daily_demand*0.8, scenario.base_daily_demand*1.2),
        "price_elasticity": (scenario.price_elasticity*1.2, scenario.price_elasticity*0.8),
        "competitor_index": (0.8, 1.2),
        "economic_index": (0.8, 1.2),
    }
    sens = one_at_a_time_sensitivity(scenario, params=params)
    sens_df = pd.DataFrame(sens).set_index("parameter")
    st.dataframe(sens_df)
    
    # Export section
    st.subheader("📄 Export Results")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📊 Export JSON"):
            export_json = export_simulation_results(scenario, results, roi_metrics)
            st.download_button(
                label="Download JSON",
                data=export_json,
                file_name=f"simulation_results_{scenario.name}.json",
                mime="application/json"
            )
    
    with col2:
        if st.button("📋 Generate Report"):
            report = generate_academic_report(scenario, results, roi_metrics)
            st.download_button(
                label="Download Report",
                data=report,
                file_name=f"academic_report_{scenario.name}.md",
                mime="text/markdown"
            )
    
    with col3:
        if st.button("📈 Export CSV"):
            csv_data = results["daily"].to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv_data,
                file_name=f"daily_data_{scenario.name}.csv",
                mime="text/csv"
            )

else:
    st.info("👈 Configure your scenario in the sidebar and click 'Run Analysis' to begin.")
    
    # Show methodology
    with st.expander("📚 Methodology Overview"):
        st.markdown("""
        ### Academic-Level Simulation Framework
        
        This decision support system employs a comprehensive simulation approach:
        
        **1. Multi-Variable Modeling**
        - Price-elastic demand with seasonal and event effects
        - Competitive and economic environment factors
        - Customer behavior (cancellations, no-shows)
        
        **2. Financial Analysis**
        - ROI, NPV, and IRR calculations
        - Payback period analysis
        - Risk metrics (VaR, CVaR)
        
        **3. Uncertainty Quantification**
        - Monte Carlo simulation for stochastic analysis
        - Sobol sensitivity analysis for parameter importance
        - One-at-a-time sensitivity for quick insights
        
        **4. Academic Rigor**
        - Reproducible methodology
        - Statistical significance testing
        - Comprehensive documentation
        """)


