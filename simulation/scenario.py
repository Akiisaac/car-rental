from typing import Dict, List
from pydantic import BaseModel, Field


class PricingStrategy(BaseModel):
	type: str = "demand_based"  # 'fixed' | 'cost_plus' | 'demand_based'
	base_price: float = 60.0
	min_price: float = 30.0
	max_price: float = 150.0
	margin_pct: float = 0.2


class Scenario(BaseModel):
	name: str = "Baseline"
	days: int = 90
	locations: int = 1
	fleet_size: int = 100
	avg_rental_length_days: float = 3.0
	utilization_target: float = 0.75
	base_daily_demand: float = 80.0
	price_elasticity: float = -0.6
	competitor_index: float = 1.0
	economic_index: float = 1.0
	event_days: Dict[int, float] = Field(default_factory=dict)
	seasonality: List[float] = Field(default_factory=lambda: [1.0] * 12)
	pricing: PricingStrategy = PricingStrategy()
	variable_cost_per_day: float = 15.0
	fixed_cost_per_car_per_day: float = 10.0
	cancellation_rate: float = 0.05
	no_show_rate: float = 0.02


