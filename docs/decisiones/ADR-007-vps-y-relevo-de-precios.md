# ADR-007. Servidor virtual propio y relevo de precios del SISAP

- **Estado:** aceptada (5 de noviembre de 2026). Reemplaza la elección de proveedor de ADR-006.
- **Relacionada con:** HU05 (extracción diaria), HU20 (despliegue), RNF03 (tolerancia a fallas del portal),
  RNF04 (seguridad); ADR-002 (sin contenedores); Capítulo IV y Anexo 3 de la tesis.

## Contexto

Se alquiló un VPS de Contabo (Cloud VPS 4: 4 núcleos, 8 GB, Ubuntu 24.04, centro de datos de Alemania). Al
probarlo, el portal del SISAP **no respondió desde el servidor**: la conexión TCP a los puertos 80 y 443 no
se establece, mientras que desde una computadora en Lima responde en 1 s. El portal filtra el tráfico que
no viene del Perú o de redes de centros de datos.

## Decisiones

| Tema | Decisión |
|---|---|
| Servidor | VPS de Contabo en Alemania, sin contenedores: nginx (HTTPS de Let's Encrypt), un solo proceso de uvicorn como servicio systemd y PostgreSQL 16 local con autenticación por usuario del sistema. |
| Seguridad | SSH solo con llave, contraseñas desactivadas, `ufw` (22, 80 y 443), `fail2ban`, actualizaciones automáticas; claves (`.env`) generadas en el servidor y nunca subidas al repositorio. |
| Precios | **Relevo**: una computadora en Lima ejecuta la extracción con el mismo módulo `sisap` y envía el CSV por SSH; el servidor lo registra con `app.cli importar-precios` como una corrida más. En el servidor, `PROGRAMAR_EXTRACCION=false`. |
| Consentimiento | Versión `1.0`, resumen del Anexo 4.7: servidor en Alemania (flujo transfronterizo, Ley N.º 29733). |

## Alternativas descartadas

- **Proxy o servidor en el Perú:** costo adicional y otro servidor que mantener solo para una consulta diaria.
- **Mantener Render (EE. UU.):** el bloqueo del portal probablemente también afecta a esos centros de datos, y
  el VPS ya está contratado.

## Consecuencias

- Si la computadora de Lima está apagada, ese día no se actualizan los precios; la plataforma sigue usando
  los últimos válidos (RNF03) y la tarea se ejecuta apenas se enciende. La ventana de 10 días de cada corrida
  recupera los días perdidos.
- El código de extracción no cambia: el servidor y el relevo usan la misma interfaz `sisap.api` y las
  mismas reglas de carga (`guardar_precios`).
