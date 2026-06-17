"""Read and validate hourly demand and renewable availability inputs."""

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class HourlyInputData:
    """Input timeseries required by the dispatch model."""

    demand: pd.Series
    solar_cf: pd.Series
    wind_cf: pd.Series

    @property
    def num_hours(self) -> int:
        return len(self.demand)


def load_hourly_input_data(file_name: str, sheet_name: str) -> HourlyInputData:
    """Load challenge input data from the Excel workbook."""
    df = pd.read_excel(file_name, sheet_name=sheet_name)

    demand = df["Electricity Demand [MW]"]
    solar_cf = df["Solar Capacity Factor"]
    wind_cf = df["Onshore Wind Capacity Factor"]

    if len(demand) == 0:
        raise ValueError("Input file contains no hourly data.")
    if not (len(demand) == len(solar_cf) == len(wind_cf)):
        raise ValueError("Input columns do not have matching lengths.")

    return HourlyInputData(
        demand=demand.reset_index(drop=True),
        solar_cf=solar_cf.reset_index(drop=True),
        wind_cf=wind_cf.reset_index(drop=True),
    )

