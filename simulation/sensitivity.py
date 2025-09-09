from __future__ import annotations
from typing import Dict, Tuple, List
from copy import deepcopy

from .scenario import Scenario
from .engine import run_simulation


def one_at_a_time_sensitivity(base: Scenario, params: Dict[str, Tuple[float, float]], metric: str = "total_profit") -> List[Dict[str, float]]:
	results = []
	base_out = run_simulation(base)
	base_metric = float(base_out["kpis"][metric])
	for param, (low, high) in params.items():
		low_s = deepcopy(base)
		setattr(low_s, param, low)
		low_out = run_simulation(low_s)
		low_metric = float(low_out["kpis"][metric])

		high_s = deepcopy(base)
		setattr(high_s, param, high)
		high_out = run_simulation(high_s)
		high_metric = float(high_out["kpis"][metric])

		results.append({
			"parameter": param,
			"base": base_metric,
			"low": low_metric,
			"high": high_metric,
			"delta_low": low_metric - base_metric,
			"delta_high": high_metric - base_metric,
		})
	return results


