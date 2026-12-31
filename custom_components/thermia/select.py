"""Thermia select integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import ThermiaDataUpdateCoordinator
from .selects.hot_water_mode_select import ThermiaHotWaterModeSelect


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Thermia selects."""

    coordinator: ThermiaDataUpdateCoordinator = hass.data[DOMAIN][config_entry.entry_id]

    async_add_entities(
        ThermiaHotWaterModeSelect(coordinator, idx)
        for idx, heat_pump in enumerate(coordinator.data.heat_pumps)
        if heat_pump.available_hot_water_modes
    )
