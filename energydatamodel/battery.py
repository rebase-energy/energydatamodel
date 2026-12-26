"""Battery asset."""

from dataclasses import dataclass

from energydatamodel.bases import NodeAsset
from energydatamodel.units import CHARGE_POWER, DISCHARGE_POWER, ENERGY_CAPACITY, measured

__all__ = ["Battery"]


@dataclass(repr=False, kw_only=True)
class Battery(NodeAsset):
    storage_capacity: float | None = measured("kWh", quantity=ENERGY_CAPACITY)  #: Usable energy in kWh.
    min_soc: float | None = None
    max_charge: float | None = measured("kW", quantity=CHARGE_POWER)  #: Highest charging power in kW.
    max_discharge: float | None = measured("kW", quantity=DISCHARGE_POWER)  #: Highest discharging power in kW.
    charge_efficiency: float | None = None
    discharge_efficiency: float | None = None
