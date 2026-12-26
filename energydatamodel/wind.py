"""Wind assets."""

from dataclasses import dataclass

import pandas as pd

from energydatamodel.bases import NodeAsset
from energydatamodel.units import POWER_CAPACITY, measured

__all__ = ["WindTurbine", "WindFarm", "WindPowerArea"]


@dataclass(repr=False, kw_only=True)
class WindTurbine(NodeAsset):
    capacity: float | pd.DataFrame | None = measured("MW", quantity=POWER_CAPACITY)  #: Rated power in MW.
    hub_height: float | None = measured("m")  #: Hub height above ground in metres.
    rotor_diameter: float | None = measured("m")  #: Rotor diameter in metres.
    turbine_model: str | None = None
    power_curve: pd.DataFrame | dict | None = None
    power_coefficient_curve: pd.DataFrame | dict | None = None


@dataclass(repr=False, kw_only=True)
class WindFarm(NodeAsset):
    """A wind farm: an Asset that contains :class:`WindTurbine` members.

    Members are stored in the inherited ``members`` list. Real wind farms
    can also contain met masts, transformers and substations, so children
    aren't restricted to ``WindTurbine``; any :class:`Element` is accepted.
    """

    capacity: float | pd.DataFrame | None = measured("MW", quantity=POWER_CAPACITY)  #: Installed power in MW.
    farm_efficiency: pd.DataFrame | None = None


@dataclass(repr=False, kw_only=True)
class WindPowerArea(NodeAsset):
    """A wind-power-potential area (e.g. offshore zone).

    The area's polygon lives in the inherited ``geometry`` field. Constituent
    turbines or farms (if any) live in the inherited ``members`` list.
    """

    capacity: float | pd.DataFrame | None = measured("MW", quantity=POWER_CAPACITY)  #: Installed power in MW.
    area: float | None = None
    farm_efficiency: pd.DataFrame | None = None
