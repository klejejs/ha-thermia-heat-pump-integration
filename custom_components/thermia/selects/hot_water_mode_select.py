"""Thermia hot water mode select integration."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from ..const import DOMAIN
from ..coordinator import ThermiaDataUpdateCoordinator


class ThermiaHotWaterModeSelect(
    CoordinatorEntity[ThermiaDataUpdateCoordinator], SelectEntity
):
    """Representation of a Thermia hot water mode select."""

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
        """Return the name of the select."""
        return f"{self.coordinator.data.heat_pumps[self.idx].name} Hot Water Mode"

    @property
    def unique_id(self):
        """Return the unique ID of the select."""
        return f"{self.coordinator.data.heat_pumps[self.idx].name}_hot_water_mode"

    @property
    def icon(self):
        """Return the icon of the select."""
        return "mdi:water-boiler"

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
    def options(self):
        """Return the hot water modes that can be selected."""
        return self.coordinator.data.heat_pumps[self.idx].available_hot_water_modes

    @property
    def current_option(self):
        """Return the current hot water mode."""
        return self.coordinator.data.heat_pumps[self.idx].hot_water_mode

    async def async_select_option(self, option: str):
        """Change the hot water mode."""
        try:
            await self.hass.async_add_executor_job(
                self.coordinator.data.heat_pumps[self.idx].set_hot_water_mode, option
            )
        except Exception as error:
            raise HomeAssistantError(
                f"Failed to set Thermia hot water mode: {error}"
            ) from error

        # The library has already fetched the new data
        self.coordinator.async_set_updated_data(self.coordinator.data)
