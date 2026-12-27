"""Configuración desde la interfaz: dirección del CRM y token de la casa."""
from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .api import DiraSmartAuthError, DiraSmartError, validar_token
from .const import CONF_TOKEN, CONF_URL, DOMAIN, URL_POR_DEFECTO


class DiraSmartWhatsappConfigFlow(ConfigFlow, domain=DOMAIN):
    """Un solo paso: URL del CRM + token."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        errores: dict[str, str] = {}
        if user_input is not None:
            url = user_input[CONF_URL].strip()
            token = user_input[CONF_TOKEN].strip()
            try:
                await validar_token(self.hass, url, token)
            except DiraSmartAuthError:
                errores["base"] = "invalid_auth"
            except DiraSmartError as err:
                errores["base"] = "not_configured" if err.estado == 503 else "cannot_connect"
            else:
                return self.async_create_entry(
                    title="DiraSmart WhatsApp",
                    data={CONF_URL: url, CONF_TOKEN: token},
                )

        esquema = vol.Schema(
            {
                vol.Required(CONF_URL, default=(user_input or {}).get(CONF_URL, URL_POR_DEFECTO)): str,
                vol.Required(CONF_TOKEN): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=esquema, errors=errores)
