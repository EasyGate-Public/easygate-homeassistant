"""Config flow for EasyGate integration (supports Phone + SMS or API Token)."""
from __future__ import annotations

from typing import Any

import aiohttp
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    CONF_API_TOKEN,
    CONF_CODE,
    CONF_HOST,
    CONF_NAME,
    CONF_PHONE,
    CONF_USERNAME,
    DEFAULT_HOST,
    DOMAIN,
)

APP_HEADERS = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "User-Agent": "okhttp/4.12.0",
    "x-egplatform": "android",
    "x-egver": "1.2.20",
}


class EasyGateConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for EasyGate."""

    VERSION = 1

    def __init__(self) -> None:
        self._host: str = DEFAULT_HOST
        self._name: str = ""
        self._phone: str = ""
        self._jar = aiohttp.CookieJar(unsafe=True)

    @staticmethod
    def _clean_host(host: str) -> str:
        return host.strip().removeprefix("https://").removeprefix("http://").rstrip("/")

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Let user pick Phone + SMS login or manual API Token."""
        return self.async_show_menu(
            step_id="user",
            menu_options=["sms_phone", "manual_token"],
        )

    async def async_step_sms_phone(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Step 1 of SMS flow: request 6-digit verification code."""
        errors: dict[str, str] = {}

        if user_input is not None:
            self._host = self._clean_host(user_input[CONF_HOST])
            self._name = user_input[CONF_NAME].strip()
            self._phone = user_input[CONF_PHONE].strip()

            try:
                async with aiohttp.ClientSession(cookie_jar=self._jar) as session:
                    url = f"https://{self._host}/api/verifyphone/send"
                    payload = {"name": self._name, "phone": self._phone}
                    async with session.post(url, json=payload, headers=APP_HEADERS, timeout=15) as resp:
                        data = await resp.json(content_type=None)
                        if resp.status == 200 and data.get("success"):
                            return await self.async_step_sms_code()
                        errors["base"] = "sms_send_failed"
            except Exception:
                errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="sms_phone",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_HOST, default=DEFAULT_HOST): str,
                    vol.Required(CONF_NAME): str,
                    vol.Required(CONF_PHONE): str,
                }
            ),
            errors=errors,
        )

    async def async_step_sms_code(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Step 2 of SMS flow: verify code and generate permanent API token."""
        errors: dict[str, str] = {}

        if user_input is not None:
            code = user_input[CONF_CODE].strip()
            try:
                async with aiohttp.ClientSession(cookie_jar=self._jar) as session:
                    verify_url = f"https://{self._host}/api/verifyphone/verify"
                    verify_payload = {"phone": self._phone, "name": self._name, "code": code}
                    async with session.post(verify_url, json=verify_payload, headers=APP_HEADERS, timeout=15) as resp:
                        verify_data = await resp.json(content_type=None)
                        if resp.status != 200 or not verify_data.get("success"):
                            errors["base"] = "invalid_code"

                    if not errors:
                        token_url = f"https://{self._host}/api/user/api-token"
                        async with session.post(token_url, headers=APP_HEADERS, timeout=15) as tresp:
                            tdata = await tresp.json(content_type=None)
                            username = tdata.get("username")
                            api_token = tdata.get("api_token")
                            if tresp.status == 200 and username and api_token:
                                await self.async_set_unique_id(f"{self._host}_{username}")
                                self._abort_if_unique_id_configured()
                                return self.async_create_entry(
                                    title=f"EasyGate ({username})",
                                    data={
                                        CONF_HOST: self._host,
                                        CONF_USERNAME: username,
                                        CONF_API_TOKEN: api_token,
                                    },
                                )
                            errors["base"] = "token_failed"
            except Exception:
                errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="sms_code",
            data_schema=vol.Schema({vol.Required(CONF_CODE): str}),
            errors=errors,
        )

    async def async_step_manual_token(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Manual setup using existing username and API token."""
        errors: dict[str, str] = {}

        if user_input is not None:
            host = self._clean_host(user_input[CONF_HOST])
            username = user_input[CONF_USERNAME].strip()
            api_token = user_input[CONF_API_TOKEN].strip()

            session = async_get_clientsession(self.hass)
            url = f"https://{host}/api/gates"
            headers = {
                "Accept": "application/json",
                "x-easygate-user": username,
                "x-easygate-api-token": api_token,
            }
            try:
                async with session.get(url, headers=headers, timeout=15) as resp:
                    data = await resp.json(content_type=None)
                    if resp.status == 200 and "gates" in data:
                        await self.async_set_unique_id(f"{host}_{username}")
                        self._abort_if_unique_id_configured()
                        return self.async_create_entry(
                            title=f"EasyGate ({username})",
                            data={
                                CONF_HOST: host,
                                CONF_USERNAME: username,
                                CONF_API_TOKEN: api_token,
                            },
                        )
                    errors["base"] = "invalid_auth"
            except Exception:
                errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="manual_token",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_HOST, default=DEFAULT_HOST): str,
                    vol.Required(CONF_USERNAME): str,
                    vol.Required(CONF_API_TOKEN): str,
                }
            ),
            errors=errors,
        )
