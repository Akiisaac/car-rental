from __future__ import annotations
from typing import Dict, List, Tuple
import math
import pandas as pd

from .scenario import Scenario


def _price_for_day(s: Scenario, demand_factor: float) -> float:
	if s.pricing.type == "fixed":
		price = s.pricing.base_price
	elif s.pricing.type == "cost_plus":
		cost = s.variable_cost_per_day
		price = cost * (1.0 + s.pricing.margin_pct)
	else:  # demand_based
		# Move price within [min,max] based on demand factor relative to target utilization
		anchor = s.pricing.base_price
		range_mid = (s.pricing.max_price + s.pricing.min_price) / 2.0
		alpha = 0.5
		price = anchor * (1 + alpha * (demand_factor - 1.0))
		price = max(s.pricing.min_price, min(s.pricing.max_price, price))
	return price


def _seasonality_multiplier(s: Scenario, day_index: int) -> float:
	# Map day to month index assuming equal months for MVP
	month_idx = (day_index // max(1, s.days // 12)) % 12
	return s.seasonality[month_idx]


def _event_multiplier(s: Scenario, day_index: int) -> float:
	return 1.0 + s.event_days.get(day_index, 0.0)


def _demand_given_price(base_demand: float, price: float, base_price: float, elasticity: float) -> float:
	if base_price <= 0:
		return base_demand
	# Constant elasticity demand: Q = Q0 * (P/P0)^e
	return base_demand * (price / base_price) ** elasticity


def run_simulation(s: Scenario) -> Dict[str, object]:
	available_cars = s.fleet_size
	cars_on_rent: List[int] = []  # remaining days for each rented car

	daily_records: List[Dict[str, float]] = []

	for day in range(s.days):
		# Release cars that have completed rentals
		cars_on_rent = [d - 1 for d in cars_on_rent if d - 1 > 0]
		available_cars = s.fleet_size - len(cars_on_rent)

		season = _seasonality_multiplier(s, day)
		event = _event_multiplier(s, day)
		base_factor = season * event * s.competitor_index * s.economic_index

		# Price decision
		price = _price_for_day(s, demand_factor=base_factor)

		# Realized demand before cancellations/no-shows
		demand = _demand_given_price(
			base_demand=s.base_daily_demand * base_factor,
			price=price,
			base_price=s.pricing.base_price,
			elasticity=s.price_elasticity,
		)

		requested = max(0.0, demand)
		# Cancellations/no-shows reduce served demand
		effective_request = requested * (1.0 - s.cancellation_rate) * (1.0 - s.no_show_rate)

		served = min(available_cars, math.floor(effective_request))
		unserved = max(0.0, effective_request - served)

		# Assign rentals with average length
		for _ in range(int(served)):
			cars_on_rent.append(int(max(1, round(s.avg_rental_length_days))))

		revenue = served * price * s.avg_rental_length_days
		variable_cost = served * s.variable_cost_per_day * s.avg_rental_length_days
		fixed_cost = s.fleet_size * s.fixed_cost_per_car_per_day
		profit = revenue - variable_cost - fixed_cost

		utilization = (s.fleet_size - available_cars) / s.fleet_size if s.fleet_size > 0 else 0.0
		fulfillment = served / effective_request if effective_request > 0 else 1.0

		daily_records.append({
			"day": day + 1,
			"price": price,
			"demand": requested,
			"served_demand": served,
			"unserved_demand": unserved,
			"available_cars": available_cars,
			"utilization": utilization,
			"revenue": revenue,
			"variable_cost": variable_cost,
			"fixed_cost": fixed_cost,
			"profit": profit,
			"fulfillment": fulfillment,
		})

	df = pd.DataFrame(daily_records)
	kpis = {
		"total_revenue": float(df["revenue"].sum()),
		"total_profit": float(df["profit"].sum()),
		"avg_utilization": float(df["utilization"].mean()) if not df.empty else 0.0,
		"fulfillment_rate": float(df["fulfillment"].mean()) if not df.empty else 1.0,
	}
	return {"daily": df, "kpis": kpis}


