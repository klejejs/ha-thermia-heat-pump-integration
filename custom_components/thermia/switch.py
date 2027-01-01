"""Thermia switch integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import ThermiaDataUpdateCoordinator
from .discovery import async_add_supported_entities
from .switches.cooling_switch import ThermiaCoolingSwitch
from .switches.hot_water_switch import ThermiaHotWaterSwitch
from .switches.hot_water_boost_switch import ThermiaHotWaterBoostSwitch
from .switches.passive_cooling_switch import ThermiaPassiveCoolingSwitch


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Thermia switches."""

    coordinator: ThermiaDataUpdateCoordinator = hass.data[DOMAIN][config_entry.entry_id]

    async_add_supported_entities(
        config_entry, coordinator, async_add_entities, create_switches
    )


def create_switches(coordinator: ThermiaDataUpdateCoordinator):
    """Create the switches the heat pumps support."""

    hass_thermia_switches = []

    for idx, heat_pump in enumerate(coordinator.data.heat_pumps):
        if heat_pump.hot_water_switch_state is not None:
            hass_thermia_switches.append(ThermiaHotWaterSwitch(coordinator, idx))

        if heat_pump.hot_water_boost_switch_state is not None:
            hass_thermia_switches.append(ThermiaHotWaterBoostSwitch(coordinator, idx))

        if heat_pump.passive_cooling_switch_state is not None:
            hass_thermia_switches.append(ThermiaPassiveCoolingSwitch(coordinator, idx))

        if (
            getattr(heat_pump, "cooling_switch_state", None) is not None
            and not getattr(heat_pump, "is_cooling_switch_read_only", True)
        ):
            hass_thermia_switches.append(ThermiaCoolingSwitch(coordinator, idx))

    return hass_thermia_switches
