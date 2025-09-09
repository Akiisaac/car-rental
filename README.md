# 🚗 Car Rental Decision Support System

**Academic-Level Simulation Platform for Strategic Decision Making**

This project provides a comprehensive web-based simulation platform to evaluate pricing strategies, fleet allocations, and market scenarios for car rental operations. It combines discrete-event simulation, Monte Carlo analysis, and Sobol sensitivity analysis to deliver quantitative insights for strategic decision-making.

## 🚀 Quickstart

1. **Setup Environment**
```bash
git clone <repository>
cd car_rental
python -m venv .venv
source .venv/bin/activate.fish  # or .venv/bin/activate for bash
pip install -r requirements.txt
```

2. **Run the Application**
```bash
streamlit run app/streamlit_app.py
```

3. **Open in Browser**
Navigate to `http://localhost:8501`

## ✨ Features

### 🎯 Core Simulation
- **Discrete-event simulation** of daily car rental operations
- **Multi-variable modeling**: seasonality, competition, economic factors, events
- **Customer behavior modeling**: cancellations, no-shows, demand elasticity
- **Fleet utilization tracking** and optimization

### 📊 Financial Analysis
- **ROI, NPV, and IRR** calculations
- **Payback period** analysis
- **Risk metrics**: Value at Risk (VaR), Conditional VaR
- **Profit margin** and cost analysis

### 🔬 Advanced Analytics
- **Monte Carlo simulation** for uncertainty quantification
- **Sobol sensitivity analysis** for parameter importance ranking
- **One-at-a-time sensitivity** for quick insights
- **Scenario comparison** and benchmarking

### 📈 Visualization & Reporting
- **Interactive dashboards** with Plotly charts
- **Academic-quality reports** with methodology documentation
- **Export capabilities**: JSON, CSV, Markdown reports
- **Real-time KPI monitoring**

## 🏗️ Architecture

```
car_rental/
├── simulation/           # Core simulation modules
│   ├── engine.py        # Main simulation logic
│   ├── scenario.py      # Scenario configuration
│   ├── roi.py          # Financial metrics
│   ├── monte_carlo.py  # Monte Carlo analysis
│   ├── sobol_analysis.py # Sobol sensitivity
│   ├── sensitivity.py  # One-at-a-time analysis
│   └── export.py       # Report generation
├── app/
│   └── streamlit_app.py # Web interface
├── docs/
│   ├── METHODOLOGY.md   # Academic methodology
│   └── ACADEMIC_PAPER_TEMPLATE.md
└── requirements.txt
```

## 🎓 Academic Rigor

### Methodology
- **Reproducible simulation framework** with documented assumptions
- **Statistical significance testing** and uncertainty quantification
- **Global sensitivity analysis** using Sobol indices
- **Comprehensive financial modeling** with risk assessment

### Research Applications
- **Strategic planning** for car rental companies
- **Risk assessment** and mitigation strategies
- **Performance benchmarking** and optimization
- **Academic research** in operations management

## 📚 Documentation

- **[Methodology Guide](docs/METHODOLOGY.md)**: Detailed academic methodology
- **[Academic Paper Template](docs/ACADEMIC_PAPER_TEMPLATE.md)**: Template for research papers
- **Inline Documentation**: Comprehensive code documentation

## 🔧 Technical Details

### Dependencies
- **Python 3.13+** with scientific computing stack
- **Streamlit** for web interface
- **SALib** for sensitivity analysis
- **Plotly** for interactive visualizations
- **Pydantic** for data validation

### Performance
- **Optimized simulation engine** for fast execution
- **Parallel processing** support for Monte Carlo analysis
- **Efficient memory usage** for large-scale simulations

## 🎯 Use Cases

### For Researchers
- **Operations research** methodology development
- **Sensitivity analysis** technique comparison
- **Simulation validation** and verification studies
- **Academic paper** development and publication

### For Industry
- **Strategic planning** and scenario analysis
- **Risk assessment** and financial planning
- **Performance optimization** and benchmarking
- **Decision support** for management teams

## 🚀 Getting Started

1. **Basic Simulation**: Configure scenario parameters and run basic analysis
2. **Monte Carlo Analysis**: Assess uncertainty and risk with stochastic simulation
3. **Sobol Sensitivity**: Identify key performance drivers with global sensitivity analysis
4. **Export Results**: Generate academic-quality reports and data exports

## 📄 License

[Add your license information here]

## 🤝 Contributing

[Add contribution guidelines here]

## 📞 Support

[Add support information here]
