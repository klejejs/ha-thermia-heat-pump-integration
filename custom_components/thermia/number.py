"""Thermia number integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import ThermiaDataUpdateCoordinator
from .discovery import async_add_supported_entities
from .numbers.cooling_supply_line_temperature_number import (
    ThermiaCoolingSupplyLineTemperatureNumber,
)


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

    return [
        ThermiaCoolingSupplyLineTemperatureNumber(
            coordinator,
            idx,
            heat_pump.cooling_supply_line_min_temperature_value,
            heat_pump.cooling_supply_line_max_temperature_value,
            heat_pump.cooling_supply_line_temperature_step,
        )
        for idx, heat_pump in enumerate(coordinator.data.heat_pumps)
        if heat_pump.cooling_supply_line_temperature_setpoint is not None
        and not heat_pump.is_cooling_supply_line_temperature_read_only
    ]
