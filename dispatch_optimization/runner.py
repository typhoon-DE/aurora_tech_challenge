"""Load inputs, solve the model and export results"""

import pandas as pd
from ortools.linear_solver import pywraplp

from dispatch_optimization.config import DispatchConfig
from dispatch_optimization.input.loader import load_hourly_input_data
from dispatch_optimization.model.builder import build_dispatch_model
from dispatch_optimization.output.report import create_results_dataframe, write_results_csv


def run_dispatch_optimization(config: DispatchConfig | None = None) -> pd.DataFrame:
    """Execute the dispatch optimization model"""
    config = config or DispatchConfig()

    hourly_inputs = load_hourly_input_data(config.input_file, config.input_sheet)
    model = build_dispatch_model(hourly_inputs, config)

    print("Solving the optimization model")
    status = model.solver.Solve()
    if status != pywraplp.Solver.OPTIMAL:
        raise RuntimeError("No optimal solution found")

    print(f"Optimal solution found. Total system cost: ${model.objective.Value():,.2f}")

    results_df = create_results_dataframe(hourly_inputs, model, config)
    write_results_csv(results_df, config.output_file)

    print(f"Dispatch schedule and prices saved to '{config.output_file}'.")
    print("\nFirst 10 hours of the dispatch schedule:")
    print(results_df.head(10).to_string(index=False))

    return results_df
