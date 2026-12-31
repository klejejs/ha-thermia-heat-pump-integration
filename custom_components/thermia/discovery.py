"""Adds entities when a heat pump starts reporting them."""

from __future__ import annotations

from collections.abc import Callable

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import callback
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import ThermiaDataUpdateCoordinator


@callback
def async_add_supported_entities(
    config_entry: ConfigEntry,
    coordinator: ThermiaDataUpdateCoordinator,
    async_add_entities: AddEntitiesCallback,
    create_entities: Callable[[ThermiaDataUpdateCoordinator], list[Entity]],
) -> None:
    """Add the supported entities now, and any missing ones after later updates.

    Thermia can fail to return part of the data, which looks the same as a
    heat pump that doesn't support it.
    """
    added: set[tuple[int, str]] = set()

    def key(entity) -> tuple[int, str]:
        # Without the heat pump's name, because it can be changed
        heat_pump_name = str(coordinator.data.heat_pumps[entity.idx].name)
        return entity.idx, str(entity.name).removeprefix(heat_pump_name)

    @callback
    def add_missing_entities() -> None:
        if not coordinator.last_update_success:
            return

        missing = {
            key(entity): entity
            for entity in create_entities(coordinator)
            if key(entity) not in added
        }

        if missing:
            added.update(missing)
            async_add_entities(missing.values())

    add_missing_entities()
    config_entry.async_on_unload(coordinator.async_add_listener(add_missing_entities))
