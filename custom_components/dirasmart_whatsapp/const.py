"""Constantes de DiraSmart WhatsApp."""

DOMAIN = "dirasmart_whatsapp"

CONF_URL = "url"
CONF_TOKEN = "token"

URL_POR_DEFECTO = "https://ventas.dirasmart.com"
RUTA_API = "/api/casas/mensajes"

# Servicio compatible con el de la plataforma "whatspie": notify.send_wa
# con "message" y "target". Así las automatizaciones existentes no cambian.
SERVICIO_NOTIFY = "send_wa"
SERVICIO_PROPIO = "enviar"
