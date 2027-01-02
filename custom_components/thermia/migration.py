"""Updates entities that were created by older versions."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .const import DOMAIN
from .coordinator import ThermiaDataUpdateCoordinator


@callback
def async_migrate_unique_ids(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    coordinator: ThermiaDataUpdateCoordinator,
) -> None:
    """Replace the heat pump's name in unique IDs with its ID.

    The name can change, and is missing when Thermia fails to return it.
    """
    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)

    for heat_pump in coordinator.data.heat_pumps:
        device = device_registry.async_get_device_by_identifier(
            (DOMAIN, heat_pump.id), config_entry.entry_id
        )
        if device is None:
            continue

        # The device still has the name from the last start, which the entities in
        # use have too. Entities created without a name start with "None".
        for name in filter(None, (device.name, heat_pump.name, "None")):
            for entity in er.async_entries_for_device(
                entity_registry, device.id, include_disabled_entities=True
            ):
                if entity.platform != DOMAIN or not entity.unique_id.startswith(
                    f"{name}_"
                ):
                    continue

                unique_id = (
                    f"{heat_pump.id}_{entity.unique_id.removeprefix(f'{name}_')}"
                )
                if not entity_registry.async_get_entity_id(
                    entity.domain, DOMAIN, unique_id
                ):
                    entity_registry.async_update_entity(
                        entity.entity_id, new_unique_id=unique_id
                    )
