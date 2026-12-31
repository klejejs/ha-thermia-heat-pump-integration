"""Thermia cooling supply line temperature number integration."""

from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity
from homeassistant.const import UnitOfTemperature
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from ..const import DOMAIN, MDI_TEMPERATURE_ICON
from ..coordinator import ThermiaDataUpdateCoordinator


class ThermiaCoolingSupplyLineTemperatureNumber(
    CoordinatorEntity[ThermiaDataUpdateCoordinator], NumberEntity
):
    """Representation of a Thermia target cooling supply line temperature."""

    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_icon = MDI_TEMPERATURE_ICON
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    def __init__(
        self,
        coordinator,
        idx: int,
        min_value: float,
        max_value: float,
        step: float,
    ):
        super().__init__(coordinator)
        self.idx: int = idx
        self._attr_native_min_value = min_value
        self._attr_native_max_value = max_value
        self._attr_native_step = step

    @property
    def available(self):
        """Return True if entity is available."""
        return (
            super().available and self.coordinator.data.heat_pumps[self.idx].is_online
        )

    @property
    def name(self):
        """Return the name of the number."""
        return f"{self.coordinator.data.heat_pumps[self.idx].name} Target Cooling Supply Line Temperature"

    @property
    def unique_id(self):
        """Return the unique ID of the number."""
        return f"{self.coordinator.data.heat_pumps[self.idx].id}_target_cooling_supply_line_temperature"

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
    def native_value(self):
        """Return the target cooling supply line temperature."""
        return self.coordinator.data.heat_pumps[
            self.idx
        ].cooling_supply_line_temperature_setpoint

    async def async_set_native_value(self, value: float):
        """Change the target cooling supply line temperature."""
        try:
            await self.hass.async_add_executor_job(
                self.coordinator.data.heat_pumps[
                    self.idx
                ].set_cooling_supply_line_temperature,
                round(value),
            )
        except Exception as error:
            raise HomeAssistantError(
                f"Failed to set Thermia target cooling supply line temperature: {error}"
            ) from error

        # The library has already fetched the new data
        self.coordinator.async_set_updated_data(self.coordinator.data)
