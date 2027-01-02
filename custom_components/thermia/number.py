"""Thermia number integration."""

from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, MDI_TEMPERATURE_ICON
from .coordinator import ThermiaDataUpdateCoordinator
from .discovery import async_add_supported_entities
from .numbers.cooling_supply_line_temperature_number import (
    ThermiaCoolingSupplyLineTemperatureNumber,
)
from .numbers.generic_number import ThermiaGenericNumber

GENERIC_NUMBERS = [
    (
        "Hot Water Start Temperature",
        "hot_water_start_temperature",
        "hot_water_start_temperature",
        "set_hot_water_start_temperature",
        "hot_water_start_min_temperature_value",
        "hot_water_start_max_temperature_value",
        "hot_water_start_temperature_step",
        "is_hot_water_start_temperature_read_only",
        MDI_TEMPERATURE_ICON,
        UnitOfTemperature.CELSIUS,
        NumberDeviceClass.TEMPERATURE,
    ),
    (
        "Hot Water Stop Temperature",
        "hot_water_stop_temperature",
        "hot_water_stop_temperature",
        "set_hot_water_stop_temperature",
        "hot_water_stop_min_temperature_value",
        "hot_water_stop_max_temperature_value",
        "hot_water_stop_temperature_step",
        "is_hot_water_stop_temperature_read_only",
        MDI_TEMPERATURE_ICON,
        UnitOfTemperature.CELSIUS,
        NumberDeviceClass.TEMPERATURE,
    ),
    (
        "Hot Water Top-Up Interval",
        "hot_water_top_up_interval",
        "hot_water_top_up_interval",
        "set_hot_water_top_up_interval",
        "hot_water_top_up_interval_min_value",
        "hot_water_top_up_interval_max_value",
        "hot_water_top_up_interval_step",
        "is_hot_water_top_up_interval_read_only",
        "mdi:calendar-refresh",
        UnitOfTime.DAYS,
        None,
    ),
    (
        "Heating Curve",
        "heating_curve",
        "heating_curve",
        "set_heating_curve",
        "heating_curve_min_value",
        "heating_curve_max_value",
        "heating_curve_step",
        "is_heating_curve_read_only",
        "mdi:chart-bell-curve-cumulative",
        UnitOfTemperature.CELSIUS,
        NumberDeviceClass.TEMPERATURE,
    ),
    (
        "Heating Curve Min",
        "heating_curve_min",
        "heating_curve_lower_limit",
        "set_heating_curve_lower_limit",
        "heating_curve_lower_limit_min_value",
        "heating_curve_lower_limit_max_value",
        "heating_curve_lower_limit_step",
        "is_heating_curve_lower_limit_read_only",
        MDI_TEMPERATURE_ICON,
        UnitOfTemperature.CELSIUS,
        NumberDeviceClass.TEMPERATURE,
    ),
    (
        "Heating Curve Max",
        "heating_curve_max",
        "heating_curve_upper_limit",
        "set_heating_curve_upper_limit",
        "heating_curve_upper_limit_min_value",
        "heating_curve_upper_limit_max_value",
        "heating_curve_upper_limit_step",
        "is_heating_curve_upper_limit_read_only",
        MDI_TEMPERATURE_ICON,
        UnitOfTemperature.CELSIUS,
        NumberDeviceClass.TEMPERATURE,
    ),
    (
        "Heat Stop Temperature",
        "heat_stop_temperature",
        "heat_stop",
        "set_heat_stop",
        "heat_stop_min_value",
        "heat_stop_max_value",
        "heat_stop_step",
        "is_heat_stop_read_only",
        "mdi:radiator-off",
        UnitOfTemperature.CELSIUS,
        NumberDeviceClass.TEMPERATURE,
    ),
]


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Thermia numbers."""

    coordinator: ThermiaDataUpdateCoordinator = hass.data[DOMAIN][config_entry.entry_id]

    async_add_supported_entities(
        config_entry, coordinator, async_add_entities, create_numbers
    )


def create_numbers(coordinator: ThermiaDataUpdateCoordinator):
    """Create the numbers the heat pumps support."""

    numbers = []

    for idx, heat_pump in enumerate(coordinator.data.heat_pumps):
        if (
            heat_pump.cooling_supply_line_temperature_setpoint is not None
            and not heat_pump.is_cooling_supply_line_temperature_read_only
        ):
            numbers.append(
                ThermiaCoolingSupplyLineTemperatureNumber(
                    coordinator,
                    idx,
                    heat_pump.cooling_supply_line_min_temperature_value,
                    heat_pump.cooling_supply_line_max_temperature_value,
                    heat_pump.cooling_supply_line_temperature_step,
                )
            )

        for (
            entity_name,
            unique_id_suffix,
            value_prop,
            setter_name,
            min_prop,
            max_prop,
            step_prop,
            read_only_prop,
            icon,
            unit,
            device_class,
        ) in GENERIC_NUMBERS:
            value = getattr(heat_pump, value_prop, None)
            min_value = getattr(heat_pump, min_prop, None)
            max_value = getattr(heat_pump, max_prop, None)
            step = getattr(heat_pump, step_prop, None) or 1.0
            is_read_only = getattr(heat_pump, read_only_prop, True)

            if (
                value is not None
                and min_value is not None
                and max_value is not None
                and not is_read_only
            ):
                numbers.append(
                    ThermiaGenericNumber(
                        coordinator,
                        idx,
                        entity_name,
                        unique_id_suffix,
                        value_prop,
                        setter_name,
                        min_value,
                        max_value,
                        step,
                        icon,
                        unit,
                        device_class,
                    )
                )

    return numbers
