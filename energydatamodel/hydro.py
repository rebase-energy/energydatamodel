"""Hydro assets."""

from dataclasses import dataclass

import pandas as pd

from energydatamodel.bases import NodeAsset
from energydatamodel.units import POWER_CAPACITY, WATER_VOLUME, measured

__all__ = ["Reservoir", "HydroTurbine", "HydroPowerPlant"]


@dataclass(repr=False, kw_only=True)
class Reservoir(NodeAsset):
    """Reservoir used in a hydroelectric power plant for storing water."""

    capacity: float | None = measured("m**3", quantity=WATER_VOLUME)  #: Water capacity in cubic meters.
    surface_area: float | None = measured("km**2")  #: Surface area in square kilometers.
    average_depth: float | None = measured("m")  #: Average depth in meters.


@dataclass(repr=False, kw_only=True)
class HydroTurbine(NodeAsset):
    """Individual hydro turbine in a hydroelectric plant."""

    turbine_type: str | None = None  #: e.g. Francis, Kaplan.
    capacity: float | None = measured("MW", quantity=POWER_CAPACITY)  #: Max power output in MW.
    efficiency: float | None = measured("percent")  #: Efficiency percentage.


@dataclass(repr=False, kw_only=True)
class HydroPowerPlant(NodeAsset):
    """Hydro power plant."""

    capacity: float | None = measured("MW", quantity=POWER_CAPACITY)  #: in MW.
    river: str | None = None
    annual_output: float | None = measured("MWh")  #: annual energy output in MWh.
    turbine_type: str | None = None
    reservoir_capacity: float | None = None
    environmental_impact: str | None = None
    maintenance_schedule: pd.DataFrame | dict | None = None
