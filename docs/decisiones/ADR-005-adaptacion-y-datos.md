# ADR-005. Adaptación del plan, alertas, datos del estudio y cifrado (HU16–HU19, RNF04)

- **Estado:** propuesta (sprint 5, 8 de octubre de 2026). Los valores marcados como *provisional* se
  validan con el nutricionista colaborador y el orientador.
- **Relacionada con:** Anexo 3 de la tesis (secciones 4.1, 4.4 y 4.5; Tabla «Reglas de recalibración y de
  reenganche»); ADR-004.

## Decisiones

| Tema | Decisión | Dónde |
|---|---|---|
| Meta energética (HU16) | Se guarda con su fecha y el peso usado. Se recalcula cada 14 días con el último peso, al cambiar el perfil o tras una alerta. | `servicios/metas.py` |
| Recalibración (HU16) | Al generar el plan de una semana nueva se evalúa la última semana completa: A_s ≥ 0,80 → meta gradual siguiente; 0,50–0,80 o una sola semana < 0,50 → se pregunta qué dificultó; < 0,50 dos semanas → plan simplificado y meta gradual un nivel menor. Vuelve a la variedad normal con A_s ≥ 0,80. | `servicios/recalibracion.py` |
| Plan simplificado (HU16) | Como máximo 3 preparaciones distintas por tipo de comida (pueden repetirse) y recetas de hasta 30 min si hay al menos 3 por tipo (*provisional*). Si no hay plan así, se genera el normal. | `calculos/plan.py` |
| Metas graduales (BCT 1.1, 1.5) | 6 niveles, desde «registre una comida al día» hasta «las 4 comidas los 7 días» (*provisional*). | `METAS_GRADUALES` |
| Dificultades (HU16) | Tiempo, costo, gusto, horario u otro, cada una con un consejo. «Tiempo» hace que el plan siguiente prefiera recetas rápidas. | `DIFICULTADES` |
| Plan de cada semana (HU16) | Tarea diaria a las 05:00 (`PROGRAMAR_PLANES`) que genera el plan de quien terminó su semana y le avisa; también desde la pantalla. | `servicios/semanal.py` |
| Alzas de precio (HU17) | Precio por kilo comestible actual frente al del inicio del plan; si sube más de 15 %, hasta 2 sustitutos del mismo grupo más baratos, primero los de energía parecida. Se muestra en la recalibración y en la lista de compras. | `servicios/alzas.py` |
| Pérdida rápida (HU18) | Dos intervalos seguidos (registros separados ≥ 6 días) con pérdida > 1 kg por semana → alerta, +250 kcal a la meta (*provisional*) sin superar el gasto total, recomendación de consulta y aviso por Web Push. El ajuste se conserva en los recálculos. | `servicios/alertas.py` |
| Exportación (HU19) | Solo rol investigador. CSV UTF-8 con una fila por participante y semana, código `P0001`, sin correo, peso, edad ni distrito (minimización de datos). El participante ve su código en «Mis datos» para la ficha antropométrica. | `servicios/investigacion.py` |
| Cifrado (RNF04) | Fernet en la aplicación para peso, respuestas del cribado, alergias, peso usado en la meta y mensajes de alerta. Clave en `CLAVE_CIFRADO` (admite rotación con varias claves). El resto, protegido por el cifrado del disco de la base administrada y el control de acceso por rol. | `app/cifrado.py` |
| Despliegue | Un solo servicio web de Python que entrega la aplicación compilada y la API, sin contenedores; PostgreSQL administrado; un solo proceso por las tareas programadas. En producción no arranca sin claves ni con SQLite. | `main.py`, `docs/proyecto/DESPLIEGUE.md` |

## Pendientes

- Validar los valores provisionales y los textos de los mensajes.
- ~~Elegir el proveedor de despliegue y revisar el consentimiento~~: resuelto en ADR-006 (Render, Virginia; consentimiento `borrador-0.2`).
- Cargar `tiempo_min` en el catálogo para que el plan simplificado use recetas rápidas.
