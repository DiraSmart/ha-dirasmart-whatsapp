"""Cliente de la API de mensajería de las casas del CRM de DiraSmart."""
from __future__ import annotations

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import RUTA_API


class DiraSmartError(Exception):
    """El CRM rechazó el mensaje o no se pudo llegar a él."""

    def __init__(self, mensaje: str, estado: int | None = None) -> None:
        super().__init__(mensaje)
        self.estado = estado


class DiraSmartAuthError(DiraSmartError):
    """El token no es válido (401)."""


def url_del_endpoint(url: str) -> str:
    """Acepta la dirección del CRM con o sin la ruta de la API."""
    base = url.strip().rstrip("/")
    if base.endswith(RUTA_API):
        base = base[: -len(RUTA_API)]
    return base + RUTA_API


def limpiar_numero(numero: object) -> str:
    """Deja solo los dígitos: acepta +507 6123-4567, 50761234567, etc.
    Los grupos (…@g.us) y las listas del CRM (lista:…) van tal cual."""
    texto = str(numero).strip()
    if texto.endswith("@g.us") or texto.lower().startswith("lista:"):
        return texto
    return "".join(c for c in texto if c.isdigit())


async def post(hass: HomeAssistant, url: str, token: str, cuerpo: dict) -> int:
    """Hace el POST y devuelve el código HTTP. Solo tira error si no hay red."""
    sesion = async_get_clientsession(hass)
    try:
        async with sesion.post(
            url_del_endpoint(url),
            json=cuerpo,
            headers={"Authorization": f"Bearer {token}"},
            timeout=aiohttp.ClientTimeout(total=20),
        ) as respuesta:
            if respuesta.status in (200, 202):
                return respuesta.status
            try:
                detalle = (await respuesta.json()).get("error", "")
            except Exception:  # noqa: BLE001 - la respuesta puede no ser JSON
                detalle = ""
            if respuesta.status == 401:
                raise DiraSmartAuthError("Token inválido.", 401)
            raise DiraSmartError(detalle or f"El CRM respondió {respuesta.status}.", respuesta.status)
    except TimeoutError as err:
        raise DiraSmartError("El CRM tardó demasiado en responder.") from err
    except aiohttp.ClientError as err:
        raise DiraSmartError(f"No se pudo conectar con el CRM: {err}") from err


async def enviar(hass: HomeAssistant, url: str, token: str, numero: object, mensaje: str) -> None:
    """Pone un mensaje en la cola del CRM (se envía por la cuenta de las casas)."""
    await post(hass, url, token, {"numero": limpiar_numero(numero), "mensaje": mensaje})


async def validar_token(hass: HomeAssistant, url: str, token: str) -> int:
    """Comprueba URL y token SIN enviar nada: un cuerpo vacío da 400 si el token
    es bueno y 401 si no."""
    try:
        return await post(hass, url, token, {})
    except DiraSmartAuthError:
        raise
    except DiraSmartError as err:
        if err.estado == 400:
            return 400
        raise
