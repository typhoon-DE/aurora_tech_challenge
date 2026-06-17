# Electricity Market Dispatch Optimization

## Overview

This optimisation model determines the cost-minimizing dispatch schedule (hourly) for a mixed generation technologies over a 2-week horizon (336 hours for two weeks).

## System Components

### Generation Technologies

1. **Solar PV** (2,000 MW capacity)
   - Zero marginal cost
   - Curtailment allowed

2. **Onshore Wind** (2,000 MW capacity)
   - Zero marginal cost
   - Curtailment allowed

3. **Combined Cycle Gas Turbine (CCGT)** (1,500 MW capacity)
   - 50% efficiency
   - \$60/MWh fuel cost ($30/MWh_th gas price / 0.50 efficiency)
   - 500 MW/h maximum ramp-up rate
   - $50/MW ramping cost (only for ramp-up)

4. **Gas Reciprocating Engine (GRE)** (500 MW capacity)
   - 35% efficiency
   - \$85.71/MWh fuel cost ($30/MWh_th gas price / 0.35 efficiency)

5. **Battery Energy Storage System**
   - 300 MW power capacity (charge and discharge)
   - 1,200 MWh energy capacity
   - 100% round-trip efficiency
   - Initial SOE: 600 MWh (50%)
   - Final SOE: ≥ 600 MWh


## Mathematical Formulation

### Decision Variables

- $P^{\text{solar}}_t$: Solar generation in hour $t$ (MW)
- $P^{\text{wind}}_t$: Wind generation in hour $t$ (MW)
- $P^{\text{CCGT}}_t$: CCGT generation in hour $t$ (MW)
- $P^{\text{GE}}_t$: Gas Reciprocating Engine generation in hour $t$ (MW)
- $P^{\text{BatteryNet}}_t$: Net power scheduled in hour $t$ (MW)
- $E_t$: Battery state of energy at end of hour $t$ (MWh)
- $R^{\text{up}}_t$: CCGT ramp-up in hour $t$ (MW)

### Objective Function

Minimize total operating cost:

$$
\min \sum_{t} \left[ 60 \cdot P^{\text{CCGT}}_t + 85.71 \cdot P^{\text{GRE}}_t + 50 \cdot R^{\text{up}}_t \right]
$$

### Key Constraints

1. **Demand Balance**: Supply must equal demand
   $$P^{\text{solar}}_t + P^{\text{wind}}_t + P^{\text{CCGT}}_t + P^{\text{GRE}}_t + P^{\text{BatteryNet}}_t = D_t$$

2. **Renewable Limits**: Generation bounded by availability
   $$0 \leq P^{\text{solar}}_t \leq \text{CF}^{\text{solar}}_t \times 2000$$
   $$0 \leq P^{\text{wind}}_t \leq \text{CF}^{\text{wind}}_t \times 2000$$

3. **CCGT Ramping**: Limited ramp-up rate
   $$P^{\text{CCGT}}_t - P^{\text{CCGT}}_{t-1} \leq 500$$

4. **Battery Energy Balance**: State of charge evolution
   $$E_t = E_{t-1} - P^{\text{BatteryNet}}_t$$

5. **Battery Constraints**: Power and energy limits
   $$-300 \leq P^{\text{BatteryNet}}_t \leq 300$$
   $$0 \leq E_t \leq 1200$$
   $$E_{336} \geq 600$$

## Output

### Console Output

The optimization produces a comprehensive summary including:
- Total system cost breakdown (fuel costs + ramping costs)
- Generation mix by technology
- Renewable curtailment statistics
- Battery utilization metrics
- Electricity price statistics (min, max, average, std dev)

### CSV Export

The `Optimized_Dispatch_Schedule.csv` file contains hourly data:
- `hour`: Hour index (0 to 335)
- `demand_mw`: Demand (MW)
- `solar_mw`: Solar PV (MW)
- `wind_mw`: Onshore Wind (MW)
- `ccgt_mw`: CCGT (MW)
- `gre_mw`: Gas Engine (MW)
- `battery_charge_mw`: Battery charge (MW)
- `battery_discharge_mw`: Battery discharge (MW)
- `battery_soe_mwh`: Battery SOE
- `electricity_price_$/mwh`: Marginal electricity Price

## Electricity Price Derivation

The **marginal electricity price** for each hour is obtained from the dual variable of the demand balance constraint.

## Results Insights

- **Horizon and cost:** 336 hours solved with total system cost of **\$10.31M**.
- **Generation mix:** Total demand is **365.42 GWh**. Renewables supply **196.31 GWh (53.72%)**:
  - Solar: **80.42 GWh**
  - Wind: **115.89 GWh**
  - CCGT: **169.06 GWh (46.27%)**
  - Gas Engine: **46.64 MWh (0.013%)** (used only in scarcity hours)
- **Battery behavior:** Charge and discharge are both **18.21 GWh**, with net energy shift ~0 over the full horizon (as expected with terminal SOE constraint).
  - SOE range: **0 to 1200 MWh**
  - Final SOE: **600 MWh** (meets end condition)
- **Curtailment:** Renewable curtailment is moderate:
  - Solar curtailment: **4.82 GWh (5.66%)**
  - Wind curtailment: **3.46 GWh (2.90%)**
- **Price outcomes:** Prices range from **\$0/MWh** to **\$85.71/MWh** (mean **\$56.37/MWh**, median **\$60/MWh**).
  - Most frequent prices are around thermal marginal-cost levels (notably \$60/MWh), with a few high-price scarcity intervals.
- **Cost decomposition:** Most cost comes from CCGT fuel:
  - CCGT fuel cost: **\$10.14M**
  - CCGT ramp-up cost: **\$0.163M**
  - Gas Engine fuel cost: **\$0.004M**

## Code Structure

Current project structure:

```
.
├── main.py                                # Entry point
├── dispatch_optimization/
│   ├── __init__.py
│   ├── config.py                          # Model constants and file settings
│   ├── runner.py                          # Orchestrates full optimization flow
│   ├── input/
│   │   └── loader.py                      # Reads and validates Excel input
│   ├── model/
│   │   └── builder.py                     # Builds variables, objective, constraints
│   └── output/
│       └── report.py                      # Creates DataFrame and writes CSV
├── requirement.txt
└── solution_description.md
```

## AI use
Copilot was used in code orchestration.
