"""Thermia passive cooling switch integration."""

from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from ..const import DOMAIN
from ..coordinator import ThermiaDataUpdateCoordinator


class ThermiaPassiveCoolingSwitch(
    CoordinatorEntity[ThermiaDataUpdateCoordinator], SwitchEntity
):
    """Representation of a Thermia passive cooling switch."""

    def __init__(self, coordinator, idx: int):
        super().__init__(coordinator)
        self.idx: int = idx

    @property
    def available(self):
        """Return True if entity is available."""
        return (
            super().available and self.coordinator.data.heat_pumps[self.idx].is_online
        )

    @property
    def name(self):
        """Return the name of the switch."""
        return f"{self.coordinator.data.heat_pumps[self.idx].name} Passive Cooling"

    @property
    def unique_id(self):
        """Return the unique ID of the switch."""
        return f"{self.coordinator.data.heat_pumps[self.idx].id}_passive_cooling"

    @property
    def icon(self):
        """Return the icon of the switch."""
        return "mdi:snowflake"

    @property
    def device_info(self):
        """Return device information."""
        return {
            "identifiers": {(DOMAIN, self.coordinator.data.heat_pumps[self.idx].id)},
            "name": self.coordinator.data.heat_pumps[self.idx].name,
            "manufacturer": "Thermia",
            "model": self.coordinator.data.heat_pumps[self.idx].model,
            "model_id": self.coordinator.data.heat_pumps[self.idx].model_id,
        }

    @property
    def device_class(self):
        """Return the device class of the switch."""
        return "switch"

    @property
    def is_on(self):
        """Return true if switch is on."""
        state = self.coordinator.data.heat_pumps[self.idx].passive_cooling_switch_state
        return None if state is None else state == 1

    async def async_turn_on(self, **kwargs):
        """Turn on the switch."""
        await self._async_set_state(1)

    async def async_turn_off(self, **kwargs):
        """Turn off the switch."""
        await self._async_set_state(0)

    async def _async_set_state(self, state: int):
        try:
            await self.hass.async_add_executor_job(
                self.coordinator.data.heat_pumps[
                    self.idx
                ].set_passive_cooling_switch_state,
                state,
            )
        except Exception as error:
            raise HomeAssistantError(
                f"Failed to set Thermia passive cooling: {error}"
            ) from error

        # The library has already fetched the new data
        self.coordinator.async_set_updated_data(self.coordinator.data)
