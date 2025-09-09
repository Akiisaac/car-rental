"""
Export and Reporting Utilities
Generate academic-quality reports and data exports
"""
from typing import Dict, List, Any
import pandas as pd
import json
from datetime import datetime
import io


def export_simulation_results(
    scenario: Any,
    results: Dict,
    roi_metrics: Dict = None,
    mc_results: Dict = None,
    sobol_results: Dict = None,
    format_type: str = "json"
) -> str:
    """
    Export comprehensive simulation results
    
    Args:
        scenario: Scenario configuration
        results: Basic simulation results
        roi_metrics: ROI and financial metrics
        mc_results: Monte Carlo results
        sobol_results: Sobol sensitivity results
        format_type: "json", "csv", or "excel"
    """
    export_data = {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "scenario_name": scenario.name,
            "simulation_days": scenario.days,
            "fleet_size": scenario.fleet_size,
        },
        "scenario_config": scenario.model_dump(),
        "basic_results": {
            "kpis": results["kpis"],
            "daily_summary": {
                "avg_price": float(results["daily"]["price"].mean()),
                "avg_demand": float(results["daily"]["demand"].mean()),
                "avg_utilization": float(results["daily"]["utilization"].mean()),
                "total_revenue": float(results["daily"]["revenue"].sum()),
                "total_profit": float(results["daily"]["profit"].sum()),
            }
        }
    }
    
    if roi_metrics:
        export_data["financial_metrics"] = roi_metrics
    
    if mc_results:
        export_data["monte_carlo"] = {
            "n_runs": mc_results["statistics"]["n_runs"],
            "profit_statistics": mc_results["statistics"]["profit"],
            "risk_metrics": mc_results["statistics"]["risk"],
        }
    
    if sobol_results:
        export_data["sensitivity_analysis"] = {
            "parameter_importance": sobol_results["total_order"]["indices"].tolist(),
            "parameter_names": sobol_results["parameter_names"],
        }
    
    if format_type == "json":
        return json.dumps(export_data, indent=2, default=str)
    elif format_type == "csv":
        # Create CSV from daily data
        return results["daily"].to_csv(index=False)
    else:
        return str(export_data)


def generate_academic_report(
    scenario: Any,
    results: Dict,
    roi_metrics: Dict,
    mc_results: Dict = None,
    sobol_results: Dict = None
) -> str:
    """
    Generate a formatted academic report
    """
    report = f"""
# Car Rental Operations Simulation Report

## Executive Summary
**Scenario:** {scenario.name}  
**Simulation Period:** {scenario.days} days  
**Fleet Size:** {scenario.fleet_size} vehicles  
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Key Performance Indicators
- **Total Revenue:** ${results['kpis']['total_revenue']:,.0f}
- **Total Profit:** ${results['kpis']['total_profit']:,.0f}
- **Average Utilization:** {results['kpis']['avg_utilization']*100:.1f}%
- **Fulfillment Rate:** {results['kpis']['fulfillment_rate']*100:.1f}%

## Financial Analysis
- **ROI (Annualized):** {roi_metrics['roi_annualized']*100:.1f}%
- **Payback Period:** {roi_metrics['payback_years']:.1f} years
- **Net Margin:** {roi_metrics['net_margin']*100:.1f}%
- **Revenue per Car:** ${roi_metrics['revenue_per_car']:,.0f}
- **Profit per Car:** ${roi_metrics['profit_per_car']:,.0f}

## Risk Analysis
"""
    
    if mc_results:
        risk_stats = mc_results["statistics"]["risk"]
        profit_stats = mc_results["statistics"]["profit"]
        
        report += f"""
### Monte Carlo Analysis ({mc_results['statistics']['n_runs']} runs)
- **Expected Profit:** ${profit_stats['mean']:,.0f} ± ${profit_stats['std']:,.0f}
- **Value at Risk (95%):** ${risk_stats['var_95']:,.0f}
- **Conditional VaR (95%):** ${risk_stats['cvar_95']:,.0f}
- **Probability of Loss:** {risk_stats['probability_negative_profit']*100:.1f}%
"""
    
    if sobol_results:
        report += "\n## Sensitivity Analysis\n"
        report += "### Parameter Importance (Sobol Total Order Indices)\n"
        
        for i, (param, index) in enumerate(zip(
            sobol_results["parameter_names"],
            sobol_results["total_order"]["indices"]
        )):
            report += f"{i+1}. **{param}**: {index:.3f}\n"
    
    report += f"""
## Methodology
This analysis uses a discrete-event simulation model with the following components:
- **Demand Modeling:** Price-elastic demand with seasonal and event effects
- **Pricing Strategy:** {scenario.pricing.type} pricing with bounds
- **Fleet Management:** Fixed fleet size with utilization tracking
- **Customer Behavior:** Cancellation and no-show modeling

## Recommendations
Based on the simulation results:
1. **Pricing Optimization:** Current pricing strategy shows {roi_metrics['net_margin']*100:.1f}% net margin
2. **Fleet Utilization:** {results['kpis']['avg_utilization']*100:.1f}% utilization suggests {'optimal' if results['kpis']['avg_utilization'] > 0.7 else 'suboptimal'} fleet sizing
3. **Risk Management:** {'Consider hedging strategies' if mc_results and mc_results['statistics']['risk']['probability_negative_profit'] > 0.1 else 'Risk levels are acceptable'}
"""
    
    return report


def create_comparison_table(scenarios_data: List[Dict]) -> pd.DataFrame:
    """
    Create a comparison table for multiple scenarios
    """
    comparison_data = []
    
    for data in scenarios_data:
        scenario = data["scenario"]
        results = data["results"]
        roi = data.get("roi_metrics", {})
        
        comparison_data.append({
            "Scenario": scenario.name,
            "Fleet Size": scenario.fleet_size,
            "Base Demand": scenario.base_daily_demand,
            "Pricing Strategy": scenario.pricing.type,
            "Total Revenue": results["kpis"]["total_revenue"],
            "Total Profit": results["kpis"]["total_profit"],
            "Utilization": results["kpis"]["avg_utilization"],
            "ROI (%)": roi.get("roi_annualized", 0) * 100,
            "Payback (Years)": roi.get("payback_years", 0),
        })
    
    return pd.DataFrame(comparison_data)
