""" Input configuration for dispatch optimization model"""

from dataclasses import dataclass


@dataclass(frozen=True)
class DispatchConfig:
    """All model constants and file paths"""

    input_file: str = "Second Round Technical Question - Data Attachment.xlsx"
    input_sheet: str = "Hourly Data"
    output_file: str = "Optimized_Dispatch_Schedule.csv"

    solar_capacity_mw: float = 2000.0
    wind_capacity_mw: float = 2000.0

    ccgt_capacity_mw: float = 1500.0
    ccgt_efficiency: float = 0.50
    ccgt_ramp_up_limit_mw: float = 500.0
    ccgt_ramp_up_cost_per_mw: float = 50.0

    ge_capacity_mw: float = 500.0
    ge_efficiency: float = 0.35
    gas_price_per_mwh_th: float = 30.0

    battery_power_mw: float = 300.0
    battery_energy_mwh: float = 1200.0
    battery_initial_soe_mwh: float = 600.0
    battery_final_min_soe_mwh: float = 600.0

    ccgt_initial_output_mw: float = 0.0

    @property
    def ccgt_variable_cost(self) -> float:
        """CCGT variable generation cost in $/MWh"""
        return self.gas_price_per_mwh_th / self.ccgt_efficiency

    @property
    def ge_variable_cost(self) -> float:
        """Gas engine variable generation cost in $/MWh"""
        return self.gas_price_per_mwh_th / self.ge_efficiency

