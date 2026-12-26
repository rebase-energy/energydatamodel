"""What a number on an element measures, and in which unit.

A field such as ``HydroTurbine.capacity`` is a plain float. What makes it
usable outside this package is knowing that it is megawatts, and that it is the
same kind of thing as ``HydroPowerPlant.capacity``. A field declares both with
:func:`measured`::

    capacity: float | None = measured("MW", quantity=POWER_CAPACITY)

and :func:`measures` reads them back for a class or an object. A store that
persists these elements can then convert, compare and add the numbers without
knowing energy: the unit is a `pint <https://pint.readthedocs.io>`_ unit string,
and the quantity is a name two fields share when they measure the same thing.

**Unit** says how the number is written. ``"kW"`` and ``"MW"`` convert into
each other; ``"kW"`` and ``"kWh"`` do not.

**Quantity** says what the number is. Units cannot: a turbine's rating and a
transformer's are both a power, and nobody wants them added. Fields that share
a quantity can be totalled across types; a field with a unit and no quantity is
only itself.

Capacity is megawatts for everything that generates (wind, solar, hydro); a
battery's power is kilowatts and its storage kilowatt-hours; lengths are
metres and angles degrees. A field without a declaration (an efficiency, a
state of charge) is a number whose unit is the caller's to know, as before.
"""

from __future__ import annotations

import dataclasses
from typing import Any

__all__ = [
    "APPARENT_POWER_CAPACITY",
    "CHARGE_POWER",
    "DISCHARGE_POWER",
    "ENERGY_CAPACITY",
    "POWER_CAPACITY",
    "THERMAL_CAPACITY",
    "WATER_VOLUME",
    "Measure",
    "measured",
    "measures",
]

# Quantities: what a number is, where two fields can mean the same thing.
POWER_CAPACITY = "power_capacity"  # the most active power an asset delivers
APPARENT_POWER_CAPACITY = "apparent_power_capacity"  # a rating in volt-amperes
THERMAL_CAPACITY = "thermal_capacity"  # the most heat (or cold) an asset delivers
WATER_VOLUME = "water_volume"  # how much water a body holds
ENERGY_CAPACITY = "energy_capacity"  # how much energy a store holds
# A store's two power limits. Not POWER_CAPACITY: a battery's charging rate is
# not generation, and nobody wants it added to a wind farm's megawatts.
CHARGE_POWER = "charge_power"
DISCHARGE_POWER = "discharge_power"


@dataclasses.dataclass(frozen=True)
class Measure:
    """The unit a field's number is in, and the quantity it is, if it names one."""

    unit: str
    quantity: str | None = None


def measured(unit: str, *, quantity: str | None = None, default: Any = None) -> Any:
    """A dataclass field holding a number in ``unit``.

    ``unit`` is a pint unit string (``"MW"``, ``"m**3"``, ``"percent"``).
    ``quantity`` names what the number is when other fields can be the same
    thing; leave it out for a number that is only ever itself.
    """
    if not isinstance(unit, str) or not unit.strip():
        raise ValueError("measured() needs a unit, such as 'MW'")
    return dataclasses.field(default=default, metadata={"unit": unit, "quantity": quantity})


def measures(element: Any) -> dict[str, Measure]:
    """The fields of a class (or of an object's class) that declare a unit, by name."""
    cls = element if isinstance(element, type) else type(element)
    if not dataclasses.is_dataclass(cls):
        return {}
    return {
        f.name: Measure(unit=f.metadata["unit"], quantity=f.metadata.get("quantity"))
        for f in dataclasses.fields(cls)
        if f.metadata.get("unit")
    }
