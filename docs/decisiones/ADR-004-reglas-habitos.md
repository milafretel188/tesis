# ADR-004. Reglas de los componentes para la adopción de hábitos (HU11–HU15)

- **Estado:** propuesta (sprint 4, 8 de octubre de 2026). Los valores marcados como *provisional* se
  validan con el nutricionista colaborador y el orientador.
- **Relacionada con:** Anexo 3 de la tesis, sección 4.4 (Tabla «Funciones para la adopción de hábitos» y
  Tabla «Reglas de recalibración y de reenganche»); ADR-001 (Web Push).

## Decisiones

| Función | Regla | Dónde |
|---|---|---|
| Cambiar un plato (HU11) | Hasta 3 alternativas del mismo tipo de comida, sin alérgenos ni platos rechazados, que en algún tamaño de porción (¾–1½) tengan energía ±10 % de la comida reemplazada, mantengan el día entre 0,9E y 1,1E y su costo ≤ presupuesto. Se ordenan por cercanía de energía. El plato rechazado se excluye de las alternativas y de los planes siguientes. | `servicios/sustituciones.py` |
| «Si-entonces» (HU12) | Un momento por tipo de comida, elegido de una lista o escrito por el usuario, con una hora aproximada (por defecto 07:00, 13:00, 16:30 y 19:30). | `servicios/habitos.py` |
| Registro (HU13) | Por **fecha y tipo de comida**, no por plan: regenerar el plan no borra lo registrado. Se registra lo de hoy y lo de ayer (*provisional*); se deshace solo el mismo día del registro. | `servicios/habitos.py` |
| Peso semanal (HU13) | Un registro cada 7 días; el del mismo día se corrige. Un cambio mayor de 5 kg por semana respecto del registro anterior pide confirmación. | `servicios/habitos.py` |
| Recordatorios (HU14) | Web Push con claves VAPID. Se envían hasta 30 min después de la hora elegida, una vez al día, solo si la comida no está registrada. Las suscripciones vencidas (404/410) se eliminan. | `servicios/recordatorios.py`, `public/push-sw.js` |
| Reenganche (HU14) | Tres días seguidos con plan y sin registros → un mensaje a las 10:00 (*provisional*, `HORA_REENGANCHE`), como máximo uno cada tres días, que propone preparar y registrar la siguiente comida del día. También se muestra en la pantalla «Hoy». | `servicios/habitos.py`, `servicios/recordatorios.py` |
| Racha (HU15) | Días seguidos con al menos un registro. En cada semana calendario (lunes a domingo), un día sin registro no corta la racha, pero no suma (comodín semanal; Lally et al., 2010). Si hoy aún no hay registro, se cuenta hasta ayer. | `habitos.racha` |
| Adherencia semanal (HU15) | A_s = comidas registradas / comidas planificadas (4 por día con plan), por semanas de 7 días desde el primer plan; la semana en curso se cuenta hasta hoy. HU16 la reutiliza. | `habitos.adherencia_semanal` |
| Logros (HU15) | Primer registro; rutina de las 4 comidas; rachas de 3, 7, 14 y 30 días; una semana completa con A_s ≥ 0,80; peso en 4 semanas distintas (*provisional*). Se guardan y no se pierden si la racha se corta. | `habitos.LOGROS` |
| Niveles (HU15) | Por días con registro: Inicio (0), En marcha (7), Constante (21), Hábito en formación (42), Hábito (66, mediana de Lally et al., 2010). | `habitos.NIVELES` |

## Por qué

- Registrar por fecha y tipo de comida mantiene el índice A_s correcto aunque el usuario regenere o cambie
  su plan a mitad de semana.
- Limitar el registro atrasado a un día equilibra el olvido ocasional con la fidelidad del autorregistro,
  que alimenta los indicadores X2.1 y X2.2 de la tesis.
- Los mensajes de reenganche también se muestran dentro de la aplicación porque en iPhone el Web Push solo
  funciona con la aplicación instalada (riesgo registrado en el Capítulo IV).

## Pendientes

- Validar los textos de los mensajes, los hitos de los logros y los valores provisionales.
- Probar la recepción de notificaciones en un teléfono Android y en un iPhone con la aplicación instalada,
  una vez desplegada con HTTPS (sprint 5).
