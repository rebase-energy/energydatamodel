"""Fields that say what they measure: a unit, and a quantity where fields share one."""

from __future__ import annotations

import dataclasses

import energydatamodel as edm
import pytest
from energydatamodel import units as m
from energydatamodel.json_io import get_registry


def test_a_field_declares_its_unit_and_quantity():
    declared = edm.measures(edm.hydro.HydroTurbine)
    assert declared["capacity"] == edm.Measure(unit="MW", quantity=m.POWER_CAPACITY)
    assert declared["efficiency"] == edm.Measure(unit="percent")
    # A field that declares nothing is not listed.
    assert "turbine_type" not in declared


def test_it_reads_from_an_object_as_from_its_class():
    turbine = edm.hydro.HydroTurbine(name="T", capacity=12.5)
    assert edm.measures(turbine) == edm.measures(edm.hydro.HydroTurbine)
    # The value is still the plain number it always was.
    assert turbine.capacity == 12.5


def test_fields_that_measure_the_same_thing_share_a_quantity():
    turbine = edm.measures(edm.hydro.HydroTurbine)["capacity"]
    plant = edm.measures(edm.hydro.HydroPowerPlant)["capacity"]
    assert turbine.quantity == plant.quantity == m.POWER_CAPACITY
    # A reservoir's capacity is water, a transformer's is volt-amperes: other things.
    assert edm.measures(edm.hydro.Reservoir)["capacity"] == edm.Measure("m**3", m.WATER_VOLUME)
    assert edm.measures(edm.grid.Transformer)["capacity"] == edm.Measure("MVA", m.APPARENT_POWER_CAPACITY)
    assert edm.measures(edm.heatpump.HeatPump)["capacity"] == edm.Measure("kW", m.THERMAL_CAPACITY)


def test_a_declared_default_is_kept():
    assert edm.SynchronousArea(name="NSA").nominal_frequency == 50.0
    assert edm.measures(edm.SynchronousArea)["nominal_frequency"] == edm.Measure("Hz")


def test_a_field_without_a_declaration_is_as_before():
    """Wind, solar and battery fields state no unit in this package, so they declare none."""
    assert edm.measures(edm.wind.WindTurbine) == {}
    assert edm.measures(edm.battery.Battery) == {}
    assert edm.measures(int) == {}


def test_a_subclass_inherits_and_adds():
    @dataclasses.dataclass(repr=False, kw_only=True)
    class PumpedTurbine(edm.hydro.HydroTurbine):
        pumping_power: float | None = edm.measured("MW")

    declared = edm.measures(PumpedTurbine)
    assert declared["capacity"].unit == "MW"
    assert declared["pumping_power"] == edm.Measure("MW")


def test_declared_values_round_trip_through_json():
    turbine = edm.hydro.HydroTurbine(name="T", capacity=12.5, efficiency=91.0)
    rebuilt = edm.element_from_json(edm.element_to_json(turbine))
    assert (rebuilt.capacity, rebuilt.efficiency) == (12.5, 91.0)


def test_measured_needs_a_unit():
    with pytest.raises(ValueError, match="needs a unit"):
        edm.measured("")


def test_every_declared_unit_is_one_pint_reads():
    pint = pytest.importorskip("pint")
    registry = pint.UnitRegistry()
    for name, cls in get_registry().items():
        for field, measure in edm.measures(cls).items():
            registry.Unit(measure.unit)  # raises on a unit pint does not know
            assert measure.quantity is None or measure.quantity == measure.quantity.lower(), (name, field)


def test_fields_sharing_a_quantity_convert_into_each_other():
    """Two fields that claim to be the same thing must at least be the same kind of unit."""
    pint = pytest.importorskip("pint")
    registry = pint.UnitRegistry()
    by_quantity: dict[str, set[str]] = {}
    for cls in get_registry().values():
        for measure in edm.measures(cls).values():
            if measure.quantity:
                by_quantity.setdefault(measure.quantity, set()).add(measure.unit)
    assert by_quantity  # there are some
    for quantity, units in by_quantity.items():
        first, *rest = sorted(units)
        for other in rest:
            assert registry.Unit(first).is_compatible_with(registry.Unit(other)), (quantity, first, other)
