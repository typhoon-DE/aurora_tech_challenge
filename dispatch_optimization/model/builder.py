"""Build the dispatch optimization model"""

from dataclasses import dataclass

from ortools.linear_solver import pywraplp

from dispatch_optimization.config import DispatchConfig
from dispatch_optimization.input.loader import HourlyInputData


@dataclass
class DispatchDecisionVariables:
    """Decision variables"""

    p_pv: list
    p_wind: list
    p_ccgt: list
    p_ge: list
    p_battery_net: list
    soe: list
    ramp_up: list


@dataclass
class DispatchModel:
    """model objects"""

    solver: pywraplp.Solver
    objective: pywraplp.Objective
    power_balance_constraints: list
    variables: DispatchDecisionVariables


def build_dispatch_model(hourly_inputs: HourlyInputData, config: DispatchConfig) -> DispatchModel:
    """Create the LP model, objective, and constraints"""
    solver = pywraplp.Solver.CreateSolver("GLOP")
    if solver is None:
        raise RuntimeError("GLOP solver is not available in your OR-Tools installation.")

    p_pv = []
    p_wind = []
    p_ccgt = []
    p_ge = []
    p_battery_net = []
    soe = []
    ramp_up = []

    for t in range(hourly_inputs.num_hours):
        p_pv.append(solver.NumVar(0.0, config.solar_capacity_mw * hourly_inputs.solar_cf.iloc[t], f"p_pv_{t}"))
        p_wind.append(solver.NumVar(0.0, config.wind_capacity_mw * hourly_inputs.wind_cf.iloc[t], f"p_wind_{t}"))
        p_ccgt.append(solver.NumVar(0.0, config.ccgt_capacity_mw, f"p_ccgt_{t}"))
        p_ge.append(solver.NumVar(0.0, config.ge_capacity_mw, f"p_ge_{t}"))
        p_battery_net.append(solver.NumVar(-config.battery_power_mw, config.battery_power_mw, f"p_battery_net_{t}"))
        soe.append(solver.NumVar(0.0, config.battery_energy_mwh, f"soe_{t}"))
        ramp_up.append(solver.NumVar(0.0, config.ccgt_ramp_up_limit_mw, f"ramp_up_{t}"))

    objective = solver.Objective()
    for t in range(hourly_inputs.num_hours):
        objective.SetCoefficient(p_ccgt[t], config.ccgt_variable_cost)
        objective.SetCoefficient(p_ge[t], config.ge_variable_cost)
        objective.SetCoefficient(ramp_up[t], config.ccgt_ramp_up_cost_per_mw)
    objective.SetMinimization()

    power_balance_constraints = []
    for t in range(hourly_inputs.num_hours):
        balance = p_pv[t] + p_wind[t] + p_ccgt[t] + p_ge[t] + p_battery_net[t]
        power_balance_constraints.append(solver.Add(balance == hourly_inputs.demand.iloc[t], name=f"power_balance_{t}"))

        previous_ccgt = config.ccgt_initial_output_mw if t == 0 else p_ccgt[t - 1]
        solver.Add(p_ccgt[t] - previous_ccgt <= ramp_up[t], name=f"ccgt_ramp_up_{t}")

        if t == 0:
            solver.Add(soe[t] == config.battery_initial_soe_mwh - p_battery_net[t], name=f"soe_balance_{t}")
        else:
            solver.Add(soe[t] == soe[t - 1] - p_battery_net[t], name=f"soe_balance_{t}")

    solver.Add(
        soe[hourly_inputs.num_hours - 1] >= config.battery_final_min_soe_mwh,
        name="final_soe_minimum",
    )

    variables = DispatchDecisionVariables(
        p_pv=p_pv,
        p_wind=p_wind,
        p_ccgt=p_ccgt,
        p_ge=p_ge,
        p_battery_net=p_battery_net,
        soe=soe,
        ramp_up=ramp_up,
    )
    return DispatchModel(
        solver=solver,
        objective=objective,
        power_balance_constraints=power_balance_constraints,
        variables=variables,
    )
