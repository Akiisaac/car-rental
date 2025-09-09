# Academic Methodology: Car Rental Operations Simulation

## Abstract

This document outlines the methodology for a simulation-based decision support system for car rental operations. The system employs discrete-event simulation, Monte Carlo analysis, and Sobol sensitivity analysis to provide quantitative insights for strategic decision-making in the car rental industry.

## 1. Introduction

### 1.1 Problem Statement
Car rental companies face complex operational challenges including:
- Dynamic pricing optimization under demand uncertainty
- Fleet sizing and utilization management
- Competitive positioning and market response
- Risk assessment and financial planning

### 1.2 Research Objectives
- Develop a comprehensive simulation framework for car rental operations
- Quantify the impact of key operational parameters on business performance
- Provide decision support tools for strategic planning
- Establish academic rigor in operational research methodology

## 2. Literature Review

### 2.1 Simulation in Operations Research
- Discrete-event simulation for service operations (Banks et al., 2010)
- Revenue management in car rental industry (Geraghty & Johnson, 1997)
- Fleet management optimization (Powell & Topaloglu, 2003)

### 2.2 Sensitivity Analysis Methods
- Sobol indices for global sensitivity analysis (Sobol, 2001)
- Monte Carlo methods for uncertainty quantification (Kroese et al., 2011)
- One-at-a-time sensitivity analysis (Saltelli et al., 2008)

## 3. Methodology

### 3.1 System Architecture

The simulation system consists of four main components:

1. **Core Simulation Engine**: Discrete-event simulation of daily operations
2. **Financial Analysis Module**: ROI, NPV, IRR calculations
3. **Uncertainty Quantification**: Monte Carlo and Sobol analysis
4. **Decision Support Interface**: Web-based dashboard for scenario analysis

### 3.2 Mathematical Models

#### 3.2.1 Demand Model
The daily demand is modeled as:
```
D(t) = D₀ × S(t) × E(t) × C(t) × M(t) × (P(t)/P₀)^ε
```

Where:
- D₀: Base daily demand
- S(t): Seasonal multiplier
- E(t): Event multiplier
- C(t): Competitive index
- M(t): Economic index
- P(t): Current price
- P₀: Base price
- ε: Price elasticity

#### 3.2.2 Pricing Strategy
Three pricing strategies are implemented:

1. **Fixed Pricing**: P(t) = P_base
2. **Cost-Plus Pricing**: P(t) = C_variable × (1 + margin)
3. **Demand-Based Pricing**: P(t) = f(D(t), utilization_target)

#### 3.2.3 Fleet Utilization
```
U(t) = (Fleet_Size - Available_Cars(t)) / Fleet_Size
```

#### 3.2.4 Financial Metrics
- **Revenue**: R(t) = Served_Demand(t) × P(t) × Avg_Rental_Length
- **Costs**: C(t) = Variable_Cost + Fixed_Cost
- **Profit**: π(t) = R(t) - C(t)

### 3.3 Uncertainty Quantification

#### 3.3.1 Monte Carlo Simulation
Parameters with uncertainty are modeled as random variables:
- Demand: Normal(μ, σ²)
- Price elasticity: Normal(μ, σ²)
- Competitive index: Normal(μ, σ²)
- Economic index: Normal(μ, σ²)

#### 3.3.2 Sobol Sensitivity Analysis
Global sensitivity analysis using Sobol indices:
- First-order indices: S₁ᵢ = Var[E(Y|Xᵢ)] / Var(Y)
- Total-order indices: Sₜᵢ = E[Var(Y|X₋ᵢ)] / Var(Y)

Where X₋ᵢ represents all parameters except Xᵢ.

### 3.4 Risk Metrics

#### 3.4.1 Value at Risk (VaR)
VaR₉₅ = 5th percentile of profit distribution

#### 3.4.2 Conditional Value at Risk (CVaR)
CVaR₉₅ = E[Profit | Profit ≤ VaR₉₅]

## 4. Implementation

### 4.1 Technology Stack
- **Backend**: Python 3.13 with NumPy, SciPy, SALib
- **Frontend**: Streamlit for web interface
- **Visualization**: Plotly for interactive charts
- **Data Management**: Pandas for data manipulation

### 4.2 Software Architecture
```
simulation/
├── engine.py          # Core simulation logic
├── scenario.py        # Scenario configuration models
├── roi.py            # Financial metrics calculations
├── monte_carlo.py    # Monte Carlo simulation
├── sobol_analysis.py # Sobol sensitivity analysis
├── sensitivity.py    # One-at-a-time sensitivity
└── export.py         # Report generation

app/
└── streamlit_app.py  # Web interface
```

### 4.3 Validation and Verification
- **Unit Testing**: Individual component testing
- **Integration Testing**: End-to-end simulation testing
- **Sensitivity Testing**: Parameter boundary testing
- **Benchmarking**: Comparison with analytical solutions

## 5. Results and Analysis

### 5.1 Key Performance Indicators
- Revenue and profit metrics
- Fleet utilization rates
- Customer fulfillment rates
- Financial returns (ROI, NPV, IRR)

### 5.2 Sensitivity Analysis Results
- Parameter importance rankings
- Interaction effects identification
- Risk factor quantification

### 5.3 Scenario Analysis
- Baseline scenario performance
- Alternative strategy comparison
- Market condition impact assessment

## 6. Academic Contributions

### 6.1 Methodological Contributions
- Integration of multiple sensitivity analysis techniques
- Comprehensive financial modeling framework
- Web-based decision support system architecture

### 6.2 Practical Applications
- Strategic planning support for car rental companies
- Risk assessment and mitigation strategies
- Performance benchmarking and optimization

## 7. Limitations and Future Work

### 7.1 Current Limitations
- Single-location model (multi-location extension needed)
- Simplified customer segmentation
- Static fleet composition

### 7.2 Future Research Directions
- Multi-location fleet optimization
- Dynamic pricing with machine learning
- Integration with real-time data feeds
- Advanced customer behavior modeling

## 8. Conclusion

This simulation-based decision support system provides a comprehensive framework for analyzing car rental operations. The combination of discrete-event simulation, uncertainty quantification, and sensitivity analysis offers valuable insights for strategic decision-making in the car rental industry.

The academic rigor of the methodology, combined with practical applicability, makes this system suitable for both research and industry applications.

## References

1. Banks, J., Carson, J. S., Nelson, B. L., & Nicol, D. M. (2010). Discrete-event system simulation (5th ed.). Prentice Hall.

2. Geraghty, M. K., & Johnson, E. (1997). Revenue management saves National Car Rental. Interfaces, 27(1), 107-127.

3. Kroese, D. P., Taimre, T., & Botev, Z. I. (2011). Handbook of Monte Carlo methods. John Wiley & Sons.

4. Powell, W. B., & Topaloglu, H. (2003). Fleet management. Handbooks in operations research and management science, 11, 1-64.

5. Saltelli, A., Ratto, M., Andres, T., Campolongo, F., Cariboni, J., Gatelli, D., ... & Tarantola, S. (2008). Global sensitivity analysis: the primer. John Wiley & Sons.

6. Sobol, I. M. (2001). Global sensitivity indices for nonlinear mathematical models and their Monte Carlo estimates. Mathematics and computers in simulation, 55(1-3), 271-280.
