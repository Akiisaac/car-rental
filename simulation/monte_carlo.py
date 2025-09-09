"""
Monte Carlo Simulation for Stochastic Analysis
Academic-level uncertainty quantification for car rental operations
"""
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from .scenario import Scenario
from .engine import run_simulation


def monte_carlo_simulation(
    base_scenario: Scenario, 
    n_runs: int = 1000,
    uncertainty_params: Dict[str, Tuple[float, float]] = None
) -> Dict[str, object]:
    """
    Run Monte Carlo simulation with parameter uncertainty
    
    Args:
        base_scenario: Base scenario configuration
        n_runs: Number of simulation runs
        uncertainty_params: Dict of parameter_name -> (std_dev, distribution_type)
                          where distribution_type is 'normal' or 'uniform'
    """
    if uncertainty_params is None:
        uncertainty_params = {
            "base_daily_demand": (0.15, "normal"),  # 15% std dev
            "price_elasticity": (0.1, "normal"),    # 10% std dev
            "competitor_index": (0.1, "normal"),    # 10% std dev
            "economic_index": (0.1, "normal"),      # 10% std dev
            "cancellation_rate": (0.02, "normal"),  # 2% std dev
            "no_show_rate": (0.01, "normal"),       # 1% std dev
        }
    
    results = []
    
    for run in range(n_runs):
        # Create scenario with random parameter variations
        scenario = base_scenario.model_copy(deep=True)
        
        for param, (std_dev, dist_type) in uncertainty_params.items():
            base_value = getattr(scenario, param)
            
            if dist_type == "normal":
                # Normal distribution with mean=base_value, std=std_dev*base_value
                new_value = np.random.normal(base_value, std_dev * abs(base_value))
            elif dist_type == "uniform":
                # Uniform distribution around base_value
                new_value = np.random.uniform(
                    base_value * (1 - std_dev), 
                    base_value * (1 + std_dev)
                )
            else:
                new_value = base_value
            
            # Ensure reasonable bounds
            if param == "price_elasticity":
                new_value = max(-2.0, min(0.0, new_value))
            elif param in ["competitor_index", "economic_index"]:
                new_value = max(0.5, min(1.5, new_value))
            elif param in ["cancellation_rate", "no_show_rate"]:
                new_value = max(0.0, min(0.2, new_value))
            elif param == "base_daily_demand":
                new_value = max(1.0, new_value)
            
            setattr(scenario, param, new_value)
        
        # Run simulation
        run_results = run_simulation(scenario)
        results.append(run_results)
    
    # Aggregate results
    all_profits = [r["kpis"]["total_profit"] for r in results]
    all_revenues = [r["kpis"]["total_revenue"] for r in results]
    all_utilizations = [r["kpis"]["avg_utilization"] for r in results]
    all_fulfillments = [r["kpis"]["fulfillment_rate"] for r in results]
    
    # Statistical analysis
    mc_stats = {
        "n_runs": n_runs,
        "profit": {
            "mean": np.mean(all_profits),
            "std": np.std(all_profits),
            "min": np.min(all_profits),
            "max": np.max(all_profits),
            "percentile_5": np.percentile(all_profits, 5),
            "percentile_95": np.percentile(all_profits, 95),
        },
        "revenue": {
            "mean": np.mean(all_revenues),
            "std": np.std(all_revenues),
            "min": np.min(all_revenues),
            "max": np.max(all_revenues),
            "percentile_5": np.percentile(all_revenues, 5),
            "percentile_95": np.percentile(all_revenues, 95),
        },
        "utilization": {
            "mean": np.mean(all_utilizations),
            "std": np.std(all_utilizations),
            "min": np.min(all_utilizations),
            "max": np.max(all_utilizations),
        },
        "fulfillment": {
            "mean": np.mean(all_fulfillments),
            "std": np.std(all_fulfillments),
            "min": np.min(all_fulfillments),
            "max": np.max(all_fulfillments),
        },
    }
    
    # Risk metrics
    var_95 = np.percentile(all_profits, 5)  # Value at Risk (5th percentile)
    cvar_95 = np.mean([p for p in all_profits if p <= var_95])  # Conditional VaR
    
    mc_stats["risk"] = {
        "var_95": var_95,
        "cvar_95": cvar_95,
        "probability_negative_profit": np.mean([p < 0 for p in all_profits]),
    }
    
    return {
        "statistics": mc_stats,
        "individual_runs": results,
        "profit_distribution": all_profits,
        "revenue_distribution": all_revenues,
    }


def monte_carlo_comparison(
    scenarios: List[Tuple[str, Scenario]], 
    n_runs: int = 500
) -> pd.DataFrame:
    """
    Compare multiple scenarios using Monte Carlo analysis
    """
    comparison_data = []
    
    for name, scenario in scenarios:
        mc_results = monte_carlo_simulation(scenario, n_runs)
        stats = mc_results["statistics"]
        
        comparison_data.append({
            "Scenario": name,
            "Expected Profit": stats["profit"]["mean"],
            "Profit Std Dev": stats["profit"]["std"],
            "Profit CVaR (95%)": stats["risk"]["cvar_95"],
            "P(Negative Profit)": stats["risk"]["probability_negative_profit"],
            "Expected Revenue": stats["revenue"]["mean"],
            "Expected Utilization": stats["utilization"]["mean"],
        })
    
    return pd.DataFrame(comparison_data)
