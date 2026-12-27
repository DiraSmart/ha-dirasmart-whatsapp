# DiraSmart WhatsApp para Home Assistant

Manda los avisos de tu Home Assistant por WhatsApp a través del CRM de DiraSmart
(cola con reintentos, y aviso por correo si la cuenta se cae).

Crea el servicio **`notify.send_wa`** con los mismos campos que usaba la plataforma
`whatspie` (`message` y `target`), así las automatizaciones existentes no cambian.
También queda disponible como `dirasmart_whatsapp.enviar`.

## Instalación

1. En **HACS** → menú ⋮ → **Repositorios personalizados** → pega
   `https://github.com/DiraSmart/ha-dirasmart-whatsapp`, tipo **Integración** → Agregar.
2. Busca **DiraSmart WhatsApp** en HACS → **Descargar** → reinicia Home Assistant.
3. **Ajustes → Dispositivos y servicios → Agregar integración → DiraSmart WhatsApp**.
4. Pega la dirección del CRM (`https://ventas.dirasmart.com`) y el **token de la casa**
   (en el CRM: Ajustes → Mensajería → Administrar casas; se ve una sola vez al crearla
   o al regenerarla).

Si ya tienes un bloque `notify:` con `platform: whatspie`, bórralo: esta integración
usa el mismo nombre de servicio.

## Uso

```yaml
- action: notify.send_wa
  data:
    message: "Hola! 👋 Shabat comienza a las 5:37 PM"
    target: "50761234567"   # con código de país, sin +; también acepta una lista
```

Para mandar a varios contactos, repite la acción por cada número (por ejemplo con
`repeat: for_each:`). Cada casa puede mandar hasta 30 mensajes cada 10 minutos; si se
pasa, el CRM responde con error y la automatización lo registra.

## Errores comunes

| Mensaje | Causa |
|---|---|
| Token inválido | El token no corresponde a una casa activa. Regenéralo en el CRM. |
| Límite de 30 mensajes… | Se pasó el máximo por casa en 10 minutos. |
| Ese número no está permitido | La casa tiene lista de números permitidos y este no está. |
