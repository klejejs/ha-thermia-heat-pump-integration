"""Thermia number integration."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import ThermiaDataUpdateCoordinator
from .numbers.cooling_supply_line_temperature_number import (
    ThermiaCoolingSupplyLineTemperatureNumber,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Thermia numbers."""

    coordinator: ThermiaDataUpdateCoordinator = hass.data[DOMAIN][config_entry.entry_id]

    checked: set[int] = set()

    async def async_add_missing_numbers() -> None:
        for idx, heat_pump in enumerate(coordinator.data.heat_pumps):
            if (
                idx in checked
                or heat_pump.cooling_supply_line_temperature_setpoint is None
            ):
                continue

            # Set before the request, so an update in the meantime doesn't repeat it
            checked.add(idx)

            # The allowed range is only available through a separate web request
            try:
                register_data = await hass.async_add_executor_job(
                    heat_pump.get_register_data_by_register_group_and_name,
                    "REG_GROUP_PASSIVE_COOLING",
                    "REG_DESIRED_COOLING_SUPPLY",
                )
            except Exception as error:
                _LOGGER.debug("Failed to get the cooling temperature range: %s", error)
                register_data = None

            if register_data is None:
                # Try again after the next update
                checked.discard(idx)
                continue

            if register_data["isReadOnly"]:
                continue

            async_add_entities(
                [
                    ThermiaCoolingSupplyLineTemperatureNumber(
                        coordinator,
                        idx,
                        register_data["minValue"],
                        register_data["maxValue"],
                        register_data["step"],
                    )
                ]
            )

    @callback
    def add_missing_numbers() -> None:
        if coordinator.last_update_success:
            config_entry.async_create_task(hass, async_add_missing_numbers())

    await async_add_missing_numbers()
    config_entry.async_on_unload(coordinator.async_add_listener(add_missing_numbers))
