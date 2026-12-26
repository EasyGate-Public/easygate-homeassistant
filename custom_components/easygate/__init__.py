"""The EasyGate integration."""
from __future__ import annotations

from datetime import timedelta
import logging

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_API_TOKEN, CONF_HOST, CONF_USERNAME, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)
PLATFORMS: list[Platform] = [Platform.BUTTON, Platform.BINARY_SENSOR]


class EasyGateClient:
    """Async API client for EasyGate."""

    def __init__(self, session: aiohttp.ClientSession, host: str, username: str, api_token: str) -> None:
        self._session = session
        self.host = host.removeprefix("https://").removeprefix("http://").rstrip("/")
        self.username = username
        self.api_token = api_token

    @property
    def _headers(self) -> dict[str, str]:
        return {
            "Accept": "application/json",
            "x-easygate-user": self.username,
            "x-easygate-api-token": self.api_token,
        }

    async def async_get_gates(self) -> list[dict]:
        """Fetch authorized gates from EasyGate."""
        url = f"https://{self.host}/api/gates"
        async with self._session.get(url, headers=self._headers, timeout=15) as resp:
            data = await resp.json(content_type=None)
            if resp.status in (401, 403) or data.get("reason") == "SESSION_EXPIRED":
                raise ConfigEntryAuthFailed("Invalid EasyGate credentials")
            if resp.status != 200 or "gates" not in data:
                raise UpdateFailed(f"Failed to fetch gates: {data}")
            return data["gates"]

    async def async_open_gate(self, device_id: str, relay: int = 1) -> dict:
        """Send open command to a gate."""
        url = f"https://{self.host}/api/device/{device_id}/open"
        params = {"relay": str(relay)} if relay > 1 else None
        async with self._session.get(url, headers=self._headers, params=params, timeout=15) as resp:
            data = await resp.json(content_type=None)
            if not data.get("success"):
                raise UpdateFailed(data.get("error", "Failed to open gate"))
            return data


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up EasyGate from a config entry."""
    session = async_get_clientsession(hass)
    client = EasyGateClient(
        session=session,
        host=entry.data[CONF_HOST],
        username=entry.data[CONF_USERNAME],
        api_token=entry.data[CONF_API_TOKEN],
    )

    async def _async_update_data() -> dict[str, dict]:
        gates = await client.async_get_gates()
        return {g["device_id"]: g for g in gates if g.get("device_id")}

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=f"{DOMAIN}_{entry.data[CONF_USERNAME]}",
        update_method=_async_update_data,
        update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
    )

    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "client": client,
        "coordinator": coordinator,
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok
