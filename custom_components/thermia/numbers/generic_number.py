"""Thermia generic number integration."""

from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from ..const import DOMAIN
from ..coordinator import ThermiaDataUpdateCoordinator


class ThermiaGenericNumber(
    CoordinatorEntity[ThermiaDataUpdateCoordinator], NumberEntity
):
    """Representation of a writable Thermia numeric register."""

    def __init__(
        self,
        coordinator: ThermiaDataUpdateCoordinator,
        idx: int,
        entity_name: str,
        unique_id_suffix: str,
        value_prop: str,
        setter_name: str,
        min_value: float,
        max_value: float,
        step: float,
        icon: str,
        unit_of_measurement: str | None = None,
        device_class: NumberDeviceClass | None = None,
        entity_category: EntityCategory | None = EntityCategory.CONFIG,
    ):
        super().__init__(coordinator)
        self.idx: int = idx
        self._entity_name = entity_name
        self._unique_id_suffix = unique_id_suffix
        self._value_prop = value_prop
        self._setter_name = setter_name
        self._attr_native_min_value = min_value
        self._attr_native_max_value = max_value
        self._attr_native_step = step
        self._attr_icon = icon
        self._attr_native_unit_of_measurement = unit_of_measurement
        self._attr_device_class = device_class
        self._attr_entity_category = entity_category

    @property
    def available(self):
        """Return True if entity is available."""
        return (
            super().available and self.coordinator.data.heat_pumps[self.idx].is_online
        )

    @property
    def name(self):
        """Return the name of the number."""
        return f"{self.coordinator.data.heat_pumps[self.idx].name} {self._entity_name}"

    @property
    def unique_id(self):
        """Return the unique ID of the number."""
        return (
            f"{self.coordinator.data.heat_pumps[self.idx].id}_{self._unique_id_suffix}"
        )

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
        """Return the current register value."""
        return getattr(
            self.coordinator.data.heat_pumps[self.idx], self._value_prop, None
        )

    async def async_set_native_value(self, value: float):
        """Update the register value on the heat pump."""
        heat_pump = self.coordinator.data.heat_pumps[self.idx]
        setter = getattr(heat_pump, self._setter_name)
        try:
            await self.hass.async_add_executor_job(setter, round(value))
        except Exception as error:
            raise HomeAssistantError(
                f"Failed to set Thermia {self._entity_name.lower()}: {error}"
            ) from error

        # The library has already fetched the new data
        self.coordinator.async_set_updated_data(self.coordinator.data)
