"""
ROI and Financial Metrics Calculations
Academic-level financial analysis for car rental operations
"""
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from .scenario import Scenario


def calculate_roi_metrics(scenario: Scenario, results: Dict) -> Dict[str, float]:
    """
    Calculate comprehensive ROI and financial metrics
    """
    kpis = results["kpis"]
    daily_df = results["daily"]
    
    # Basic financial metrics
    total_revenue = kpis["total_revenue"]
    total_profit = kpis["total_profit"]
    total_costs = total_revenue - total_profit
    
    # Investment metrics (fleet as primary investment)
    fleet_investment = scenario.fleet_size * 25000  # Assume $25k per car
    working_capital = scenario.fleet_size * 2000    # Assume $2k working capital per car
    total_investment = fleet_investment + working_capital
    
    # ROI calculations
    roi_period = total_profit / total_investment if total_investment > 0 else 0
    roi_annualized = roi_period * (365 / scenario.days)
    
    # Payback period
    daily_profit = total_profit / scenario.days
    payback_days = total_investment / daily_profit if daily_profit > 0 else float('inf')
    payback_years = payback_days / 365
    
    # Profit margins
    gross_margin = (total_revenue - daily_df["variable_cost"].sum()) / total_revenue if total_revenue > 0 else 0
    net_margin = total_profit / total_revenue if total_revenue > 0 else 0
    
    # Asset utilization metrics
    revenue_per_car = total_revenue / scenario.fleet_size
    profit_per_car = total_profit / scenario.fleet_size
    
    # Break-even analysis
    fixed_costs_daily = scenario.fleet_size * scenario.fixed_cost_per_car_per_day
    variable_cost_per_rental = scenario.variable_cost_per_day * scenario.avg_rental_length_days
    avg_price = daily_df["price"].mean()
    contribution_margin = avg_price - variable_cost_per_rental
    break_even_rentals = fixed_costs_daily / contribution_margin if contribution_margin > 0 else 0
    
    # Risk metrics
    profit_volatility = daily_df["profit"].std()
    revenue_volatility = daily_df["revenue"].std()
    
    return {
        "total_investment": total_investment,
        "roi_period": roi_period,
        "roi_annualized": roi_annualized,
        "payback_days": payback_days,
        "payback_years": payback_years,
        "gross_margin": gross_margin,
        "net_margin": net_margin,
        "revenue_per_car": revenue_per_car,
        "profit_per_car": profit_per_car,
        "break_even_rentals": break_even_rentals,
        "profit_volatility": profit_volatility,
        "revenue_volatility": revenue_volatility,
        "contribution_margin": contribution_margin,
    }


def calculate_npv_irr(scenario: Scenario, results: Dict, discount_rate: float = 0.10) -> Dict[str, float]:
    """
    Calculate Net Present Value and Internal Rate of Return
    """
    daily_df = results["daily"]
    
    # Cash flows (profit as proxy for cash flow)
    cash_flows = daily_df["profit"].values
    
    # NPV calculation (manual implementation since np.npv was deprecated)
    npv = 0.0
    for i, cash_flow in enumerate(cash_flows):
        npv += cash_flow / ((1 + discount_rate) ** i)
    
    # IRR calculation (approximate using scipy.optimize)
    try:
        from scipy.optimize import fsolve
        def npv_function(rate):
            return sum(cf / ((1 + rate) ** i) for i, cf in enumerate(cash_flows))
        
        # Find rate where NPV = 0
        irr_solution = fsolve(npv_function, 0.1)[0]
        irr = irr_solution if irr_solution > 0 else 0.0
    except:
        irr = 0.0
    
    # Annualized metrics
    npv_annualized = npv * (365 / scenario.days)
    
    return {
        "npv": npv,
        "npv_annualized": npv_annualized,
        "irr": irr,
        "discount_rate": discount_rate,
    }


def scenario_financial_comparison(scenarios: List[Tuple[str, Scenario, Dict]]) -> pd.DataFrame:
    """
    Compare financial metrics across multiple scenarios
    """
    comparison_data = []
    
    for name, scenario, results in scenarios:
        roi_metrics = calculate_roi_metrics(scenario, results)
        npv_irr = calculate_npv_irr(scenario, results)
        
        comparison_data.append({
            "Scenario": name,
            "Total Revenue": results["kpis"]["total_revenue"],
            "Total Profit": results["kpis"]["total_profit"],
            "ROI (%)": roi_metrics["roi_annualized"] * 100,
            "Payback (Years)": roi_metrics["payback_years"],
            "NPV": npv_irr["npv"],
            "IRR (%)": npv_irr["irr"] * 100,
            "Net Margin (%)": roi_metrics["net_margin"] * 100,
            "Revenue per Car": roi_metrics["revenue_per_car"],
            "Profit per Car": roi_metrics["profit_per_car"],
        })
    
    return pd.DataFrame(comparison_data)
