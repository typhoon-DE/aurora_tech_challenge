"""Format solved model variables into dispatch report"""

import pandas as pd

from dispatch_optimization.config import DispatchConfig
from dispatch_optimization.input.loader import HourlyInputData
from dispatch_optimization.model.builder import DispatchModel


def create_results_dataframe(
    hourly_inputs: HourlyInputData,
    model: DispatchModel,
    config: DispatchConfig,
) -> pd.DataFrame:
    """Convert solved model outputs to a dataframe"""
    variables = model.variables
    results = []

    for t in range(hourly_inputs.num_hours):
        net_battery = variables.p_battery_net[t].solution_value()
        if abs(net_battery) < 1e-9:
            net_battery = 0.0
        battery_charge = max(0.0, -net_battery)
        battery_discharge = max(0.0, net_battery)

        available_solar = config.solar_capacity_mw * hourly_inputs.solar_cf.iloc[t]
        available_wind = config.wind_capacity_mw * hourly_inputs.wind_cf.iloc[t]
        solar_curtailment = max(0.0, available_solar - variables.p_pv[t].solution_value())
        wind_curtailment = max(0.0, available_wind - variables.p_wind[t].solution_value())
        available_renewable = available_solar + available_wind
        renewable_curtailment = solar_curtailment + wind_curtailment

        results.append(
            {
                "Hour": t,
                "Demand (MW)": hourly_inputs.demand.iloc[t],
                "Solar PV (MW)": variables.p_pv[t].solution_value(),
                "Onshore Wind (MW)": variables.p_wind[t].solution_value(),
                "CCGT (MW)": variables.p_ccgt[t].solution_value(),
                "Gas Engine (MW)": variables.p_ge[t].solution_value(),
                "Battery Charge (MW)": battery_charge,
                "Battery Discharge (MW)": battery_discharge,
                "Battery SOE (MWh)": variables.soe[t].solution_value(),
                "Renewable Available (MWh)": available_renewable,
                "Renewable Curtailment (MWh)": renewable_curtailment,
                "Price ($/MWh)": model.power_balance_constraints[t].dual_value(),
            }
        )

    return pd.DataFrame(results)


def write_results_csv(results_df: pd.DataFrame, output_file: str) -> None:
    """Persist dispatch results to CSV"""
    results_df.to_csv(output_file, index=False)
