"""Heat pump asset."""

from dataclasses import dataclass

from energydatamodel.bases import NodeAsset
from energydatamodel.units import THERMAL_CAPACITY, measured

__all__ = ["HeatPump"]


@dataclass(repr=False, kw_only=True)
class HeatPump(NodeAsset):
    """A heat pump in an energy system."""

    capacity: float | None = measured("kW", quantity=THERMAL_CAPACITY)  #: heating/cooling capacity in kW.
    cop: float | None = None  #: coefficient of performance.
    energy_source: str | None = None  #: e.g. 'electricity', 'geothermal'.
