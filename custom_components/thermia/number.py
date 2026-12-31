"""Thermia number integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import PlatformNotReady
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import ThermiaDataUpdateCoordinator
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

    hass_thermia_numbers = []

    for idx, heat_pump in enumerate(coordinator.data.heat_pumps):
        if heat_pump.cooling_supply_line_temperature_setpoint is None:
            continue

        # The allowed range is only available through a separate web request
        try:
            register_data = await hass.async_add_executor_job(
                heat_pump.get_register_data_by_register_group_and_name,
                "REG_GROUP_PASSIVE_COOLING",
                "REG_DESIRED_COOLING_SUPPLY",
            )
        except Exception as error:
            raise PlatformNotReady(
                f"Failed to get the cooling supply line temperature range: {error}"
            ) from error

        if register_data is None:
            raise PlatformNotReady(
                "Thermia did not return the cooling supply line temperature range"
            )

        if register_data["isReadOnly"]:
            continue

        hass_thermia_numbers.append(
            ThermiaCoolingSupplyLineTemperatureNumber(
                coordinator,
                idx,
                register_data["minValue"],
                register_data["maxValue"],
                register_data["step"],
            )
        )

    async_add_entities(hass_thermia_numbers)
