"""Build the optional "Pylontech" dashboard as a YAML file to paste in.

One view: the bundled battery card (see frontend.py), then the energy and
balance figures and two history graphs from built-in cards.

Entities are found by unique_id, never by entity_id, so renamed entities keep
working. Anything missing or disabled is simply left out.

Home Assistant has no public API for an integration to create a dashboard,
so the config is saved to a file and a notification says how to add it.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from homeassistant.components import persistent_notification
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .const import DOMAIN, LOGGER
from .frontend import CARD_TYPE

PENDING_KEY = f"{DOMAIN}_pending_dashboard"
DASHBOARD_ICON = "mdi:home-battery"
DASHBOARD_TITLE = "Pylontech"


def request_dashboard(hass: HomeAssistant, host: str) -> None:
    """Called by the config flow: build the dashboard once the entry is set up."""
    hass.data.setdefault(PENDING_KEY, set()).add(host)


def take_dashboard_request(hass: HomeAssistant, host: str) -> bool:
    pending = hass.data.get(PENDING_KEY, set())
    if host in pending:
        pending.discard(host)
        return True
    return False


def dashboard_url(entry: ConfigEntry) -> str:
    """Dashboard URL path. Home Assistant requires a hyphen in it."""
    return f"pylontech-{entry.entry_id[-6:].lower()}"


class _Resolver:
    """Look the stack's entities up by the key at the end of their unique_id."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self._registry = er.async_get(hass)
        self._entry_id = entry.entry_id

    def __call__(self, domain: str, key: str) -> str | None:
        entity_id = self._registry.async_get_entity_id(
            domain, DOMAIN, f"{self._entry_id}_{key}"
        )
        if entity_id is None:
            return None
        entity = self._registry.async_get(entity_id)
        if entity is None or entity.disabled_by is not None:
            return None
        return entity_id

    def rows(self, items: list[tuple[str, str]]) -> list[str]:
        return [e for domain, key in items if (e := self(domain, key))]


def _entities_card(title: str, rows: list[str]) -> dict | None:
    return {"type": "entities", "title": title, "entities": rows} if rows else None


def _history_card(title: str, rows: list[str]) -> dict | None:
    if not rows:
        return None
    return {"type": "history-graph", "title": title, "hours_to_show": 24, "entities": rows}


def build_dashboard_config(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    """Return the dashboard config for one stack."""
    e = _Resolver(hass, entry)
    stack = dr.async_get(hass).async_get_device_by_identifier(
        (DOMAIN, entry.entry_id), entry.entry_id
    )

    battery_card: dict[str, Any] = {"type": CARD_TYPE}
    if stack is not None:
        battery_card["device_id"] = stack.id

    cards = [
        battery_card,
        _entities_card(
            "Energy",
            e.rows(
                [
                    ("sensor", "energy_charged"),
                    ("sensor", "energy_discharged"),
                    ("sensor", "stored_energy"),
                    ("sensor", "time_to_full"),
                    ("sensor", "time_to_empty"),
                ]
            ),
        ),
        _entities_card(
            "Balance and health",
            e.rows(
                [
                    ("sensor", "balance_status"),
                    ("sensor", "balance_score"),
                    ("sensor", "last_full_charge"),
                    ("sensor", "force_balance"),
                    ("sensor", "health"),
                    ("sensor", "cell_voltage_delta"),
                    ("sensor", "soh"),
                    ("sensor", "cycle_count"),
                    ("binary_sensor", "problem"),
                ]
            ),
        ),
        _history_card("State of charge (24 h)", e.rows([("sensor", "soc")])),
        _history_card("Power (24 h)", e.rows([("sensor", "power")])),
        _history_card(
            "Cell voltage delta (24 h)", e.rows([("sensor", "cell_voltage_delta")])
        ),
    ]
    return {
        "views": [
            {
                "title": "Battery",
                "path": "battery",
                "icon": DASHBOARD_ICON,
                # one centred column: the card, then the detail under it
                "type": "sections",
                "max_columns": 1,
                "sections": [
                    {
                        "type": "grid",
                        "cards": [
                            {**card, "grid_options": {"columns": "full"}}
                            for card in cards
                            if card
                        ],
                    }
                ],
            }
        ]
    }


async def _async_save_yaml_copy(
    hass: HomeAssistant, url_path: str, config: dict
) -> str:
    from homeassistant.util.yaml import dump

    path = Path(hass.config.path(f"{url_path.replace('-', '_')}_dashboard.yaml"))
    text = dump(config)
    await hass.async_add_executor_job(path.write_text, text, "utf-8")
    return str(path)


async def async_create_dashboard(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Save the Pylontech dashboard YAML and tell the user how to add it. Never raises."""
    config = build_dashboard_config(hass, entry)
    notification_id = f"{DOMAIN}_dashboard_{entry.entry_id}"
    try:
        path = await _async_save_yaml_copy(hass, dashboard_url(entry), config)
    except Exception as err:  # noqa: BLE001
        LOGGER.warning("Could not save the dashboard YAML: %s", err)
        return
    LOGGER.info("Pylontech dashboard YAML saved to %s", path)
    persistent_notification.async_create(
        hass,
        f"A ready-made Pylontech dashboard has been saved to `{path}`.\n\n"
        "To add it: Settings → Dashboards → Add dashboard → New dashboard "
        "from scratch, open it, ⋮ → Edit → ⋮ → Raw configuration editor, "
        "and paste the file's contents. Or just add the **Pylontech Battery** "
        "card to any dashboard from the card picker.",
        title="Pylontech dashboard",
        notification_id=notification_id,
    )
