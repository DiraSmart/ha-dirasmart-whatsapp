"""DiraSmart WhatsApp: manda los avisos de Home Assistant por WhatsApp a través del CRM."""
from __future__ import annotations

import logging

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv

from .api import DiraSmartError, enviar
from .const import CONF_TOKEN, CONF_URL, DOMAIN, SERVICIO_NOTIFY, SERVICIO_PROPIO

_LOGGER = logging.getLogger(__name__)

# Mismos campos que usaba notify.send_wa (whatspie): message, target (uno o
# varios números), y title/data que se aceptan y se ignoran.
ESQUEMA_SERVICIO = vol.Schema(
    {
        vol.Required("message"): cv.string,
        vol.Optional("target"): vol.Any(cv.string, cv.positive_int, [vol.Any(cv.string, cv.positive_int)]),
        vol.Optional("title"): cv.string,
        vol.Optional("data"): dict,
    }
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Registra notify.send_wa y dirasmart_whatsapp.enviar."""
    url = entry.data[CONF_URL]
    token = entry.data[CONF_TOKEN]

    async def _enviar(llamada: ServiceCall) -> None:
        destinos = llamada.data.get("target")
        if destinos is None:
            raise HomeAssistantError("Falta 'target': el número de WhatsApp con código de país.")
        if not isinstance(destinos, list):
            destinos = [destinos]
        fallas: list[str] = []
        for destino in destinos:
            try:
                await enviar(hass, url, token, destino, llamada.data["message"])
            except DiraSmartError as err:
                _LOGGER.error("No se pudo enviar a %s: %s", destino, err)
                fallas.append(f"{destino}: {err}")
        if fallas:
            raise HomeAssistantError("No se envió a: " + "; ".join(fallas))

    hass.services.async_register(DOMAIN, SERVICIO_PROPIO, _enviar, schema=ESQUEMA_SERVICIO)
    hass.services.async_register("notify", SERVICIO_NOTIFY, _enviar, schema=ESQUEMA_SERVICIO)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.services.async_remove(DOMAIN, SERVICIO_PROPIO)
    hass.services.async_remove("notify", SERVICIO_NOTIFY)
    return True
