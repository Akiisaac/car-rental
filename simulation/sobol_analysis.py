"""
Sobol Sensitivity Analysis using SALib
Advanced parameter importance analysis for academic rigor
"""
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from SALib.sample import saltelli
from SALib.analyze import sobol
from SALib.test_functions import Ishigami
from .scenario import Scenario
from .engine import run_simulation


def sobol_sensitivity_analysis(
    base_scenario: Scenario,
    problem_definition: Dict = None,
    n_samples: int = 1000
) -> Dict[str, object]:
    """
    Perform Sobol sensitivity analysis on key parameters
    
    Args:
        base_scenario: Base scenario configuration
        problem_definition: SALib problem definition for parameters
        n_samples: Number of samples for Saltelli sampling
    """
    if problem_definition is None:
        problem_definition = {
            'num_vars': 6,
            'names': [
                'base_daily_demand',
                'price_elasticity', 
                'competitor_index',
                'economic_index',
                'cancellation_rate',
                'no_show_rate'
            ],
            'bounds': [
                [base_scenario.base_daily_demand * 0.7, base_scenario.base_daily_demand * 1.3],  # demand
                [base_scenario.price_elasticity * 1.2, base_scenario.price_elasticity * 0.8],    # elasticity
                [0.8, 1.2],  # competitor
                [0.8, 1.2],  # economic
                [0.02, 0.08],  # cancellation
                [0.01, 0.03],  # no_show
            ]
        }
    
    # Generate samples using Saltelli sequence
    param_values = saltelli.sample(problem_definition, n_samples)
    
    # Run simulations for each parameter set
    outputs = []
    for params in param_values:
        scenario = base_scenario.model_copy(deep=True)
        
        # Set parameters
        scenario.base_daily_demand = params[0]
        scenario.price_elasticity = params[1]
        scenario.competitor_index = params[2]
        scenario.economic_index = params[3]
        scenario.cancellation_rate = params[4]
        scenario.no_show_rate = params[5]
        
        # Run simulation
        results = run_simulation(scenario)
        outputs.append(results["kpis"]["total_profit"])
    
    # Perform Sobol analysis
    sobol_indices = sobol.analyze(problem_definition, np.array(outputs))
    
    # Format results
    sensitivity_results = {
        "first_order": {
            "indices": sobol_indices["S1"],
            "conf": sobol_indices["S1_conf"]
        },
        "total_order": {
            "indices": sobol_indices["ST"],
            "conf": sobol_indices["ST_conf"]
        },
        "second_order": sobol_indices.get("S2", None),
        "parameter_names": problem_definition["names"],
        "n_samples": n_samples,
    }
    
    return sensitivity_results


def format_sobol_results(sobol_results: Dict) -> pd.DataFrame:
    """
    Format Sobol results into a readable DataFrame
    """
    names = sobol_results["parameter_names"]
    first_order = sobol_results["first_order"]["indices"]
    first_conf = sobol_results["first_order"]["conf"]
    total_order = sobol_results["total_order"]["indices"]
    total_conf = sobol_results["total_order"]["conf"]
    
    results_df = pd.DataFrame({
        "Parameter": names,
        "First_Order_Index": first_order,
        "First_Order_Conf": first_conf,
        "Total_Order_Index": total_order,
        "Total_Order_Conf": total_conf,
        "Interaction_Effect": total_order - first_order,
    })
    
    # Sort by total order index (most important first)
    results_df = results_df.sort_values("Total_Order_Index", ascending=False)
    
    return results_df


def parameter_importance_ranking(sobol_results: Dict) -> List[Tuple[str, float, str]]:
    """
    Rank parameters by importance with interpretation
    """
    df = format_sobol_results(sobol_results)
    
    rankings = []
    for _, row in df.iterrows():
        param = row["Parameter"]
        total_index = row["Total_Order_Index"]
        
        # Interpret importance level
        if total_index > 0.3:
            importance = "Very High"
        elif total_index > 0.15:
            importance = "High"
        elif total_index > 0.05:
            importance = "Medium"
        else:
            importance = "Low"
        
        rankings.append((param, total_index, importance))
    
    return rankings
