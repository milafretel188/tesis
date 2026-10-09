# Diccionario de la base de datos de la plataforma

Generado por `app/backend/scripts/exportar_datos.py` desde `app/models.py`. Las columnas marcadas como **cifrada** se guardan con Fernet (RNF04).

## Diagrama entidad-relación

```mermaid
erDiagram
    usuarios ||--o{ alertas : "usuario_id"
    usuarios ||--o{ consentimientos : "usuario_id"
    usuarios ||--o{ cribados : "usuario_id"
    alimentos ||--o{ equivalencias : "alimento_id"
    alimentos ||--o{ ingredientes : "alimento_id"
    preparaciones ||--o{ ingredientes : "preparacion_id"
    usuarios ||--o{ logros : "usuario_id"
    usuarios ||--o{ metas_energeticas : "usuario_id"
    usuarios ||--o{ momentos_comida : "usuario_id"
    usuarios ||--o{ notificaciones : "usuario_id"
    usuarios ||--o{ perfiles : "usuario_id"
    usuarios ||--o{ planes : "usuario_id"
    preparaciones ||--o{ platos_rechazados : "preparacion_id"
    usuarios ||--o{ platos_rechazados : "usuario_id"
    usuarios ||--o{ recalibraciones : "usuario_id"
    preparaciones ||--o{ registros_comida : "preparacion_id"
    usuarios ||--o{ registros_comida : "usuario_id"
    usuarios ||--o{ registros_peso : "usuario_id"
    usuarios ||--o{ suscripciones_push : "usuario_id"
    planes ||--o{ comidas_planificadas : "plan_id"
    preparaciones ||--o{ comidas_planificadas : "preparacion_id"
```

## `alimentos`

Alimento de las Tablas peruanas de composición (INS, 2017). Nutrientes por 100 g de parte comestible.

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `codigo` | varchar(20) | no |  |
| `nombre` | varchar(160) | no |  |
| `grupo` | varchar(60) | no |  |
| `energia_kcal` | float | no |  |
| `proteinas_g` | float | no |  |
| `grasas_g` | float | no |  |
| `carbohidratos_g` | float | no |  |
| `fibra_g` | float | sí |  |
| `fraccion_comestible` | float | no |  |
| `fruta_o_verdura` | boolean | no |  |

## `corridas_extraccion`

Bitácora de cada extracción de precios (HU05, HU07).

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `inicio` | timestamp with time zone | no |  |
| `fin` | timestamp with time zone | sí |  |
| `estado` | varchar(15) | no | ok | parcial | error |
| `registros_nuevos` | integer | no |  |
| `registros_actualizados` | integer | no |  |
| `errores` | text | sí |  |

## `precios`

Precio diario de un producto del SISAP (RF06). mercado = '' en los registros por ciudad.

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `fecha` | date | no |  |
| `fuente` | varchar(30) | no |  |
| `tipo` | varchar(15) | no |  |
| `mercado` | varchar(80) | no |  |
| `ciudad` | varchar(60) | no |  |
| `ubigeo` | varchar(6) | no |  |
| `producto` | varchar(120) | no |  |
| `unidad` | varchar(30) | sí |  |
| `precio` | float | no |  |

Única: (fecha, fuente, ubigeo, mercado, producto)

## `preparaciones`

Preparación peruana del catálogo (HU08), revisada por el nutricionista colaborador.

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `nombre` | varchar(160) | no |  |
| `tipo_comida` | varchar(15) | no |  |
| `porciones` | integer | no |  |
| `pasos` | text | no |  |
| `revisada` | boolean | no |  |
| `activa` | boolean | no |  |
| `tiempo_min` | integer | sí |  |

Única: (nombre)

## `usuarios`



| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `email` | varchar(254) | no |  |
| `hash_clave` | varchar(255) | no |  |
| `rol` | varchar(20) | no |  |
| `creado_en` | timestamp with time zone | no |  |

## `alertas`

Alerta de seguridad por pérdida de peso rápida (HU18).

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `usuario_id` | integer | no | → `usuarios.id` |
| `fecha` | date | no |  |
| `tipo` | varchar(30) | no |  |
| `mensaje` | texto (**cifrada**, JSON) | no | incluye cambios de peso (RNF04) |
| `meta_kcal_antes` | float | no |  |
| `meta_kcal_despues` | float | no |  |
| `leida` | boolean | no |  |

Única: (usuario_id, fecha, tipo)

## `consentimientos`

Aceptación del consentimiento informado (RF02).

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `usuario_id` | integer | no | → `usuarios.id` |
| `version` | varchar(30) | no |  |
| `aceptado_en` | timestamp with time zone | no |  |

## `cribados`

Resultado del cribado inicial (RF03): SCOFF y condiciones clínicas excluyentes.

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `usuario_id` | integer | no | → `usuarios.id` |
| `scoff_puntaje` | integer | no |  |
| `respuestas` | texto (**cifrada**, JSON) | no | RNF04 |
| `apto` | boolean | no |  |
| `realizado_en` | timestamp with time zone | no |  |

## `equivalencias`

Diccionario revisado: producto del SISAP -> alimento de las Tablas (HU06).

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `producto_sisap` | varchar(120) | no |  |
| `alimento_id` | integer | no | → `alimentos.id` |
| `kg_por_unidad` | float | no |  |
| `revisado` | boolean | no |  |
| `nota` | text | sí |  |

## `ingredientes`

Cantidad comestible (g) de un alimento para toda la receta.

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `preparacion_id` | integer | no | → `preparaciones.id` |
| `alimento_id` | integer | no | → `alimentos.id` |
| `cantidad_g` | float | no |  |

Única: (preparacion_id, alimento_id)

## `logros`

Logro obtenido al alcanzar un hito (HU15). Se conserva aunque la racha se corte después.

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `usuario_id` | integer | no | → `usuarios.id` |
| `codigo` | varchar(30) | no |  |
| `obtenido_en` | date | no |  |

Única: (usuario_id, codigo)

## `metas_energeticas`

Meta energética vigente desde una fecha. Se recalcula cada 2 semanas con el último peso (HU16), al cambiar el perfil o tras una alerta por pérdida rápida (HU18).

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `usuario_id` | integer | no | → `usuarios.id` |
| `fecha` | date | no |  |
| `peso_kg` | texto (**cifrada**, número) | no | peso con que se calculó (RNF04) |
| `tmr_kcal` | float | no |  |
| `get_kcal` | float | no |  |
| `meta_kcal` | float | no |  |
| `ajuste_kcal` | float | no | aumento acumulado por alertas |
| `motivo` | varchar(20) | no | inicial | recalculo | perfil | alerta |
| `creado_en` | timestamp with time zone | no |  |

## `momentos_comida`

Plan «si [momento], entonces [comida]» de cada tipo de comida (HU12) y su recordatorio (HU14).

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `usuario_id` | integer | no | → `usuarios.id` |
| `tipo_comida` | varchar(15) | no |  |
| `momento` | varchar(120) | no |  |
| `hora` | varchar(5) | no | HH:MM, hora de Lima |
| `recordatorio` | boolean | no |  |

Única: (usuario_id, tipo_comida)

## `notificaciones`

Bitácora de recordatorios y mensajes de reenganche enviados; evita duplicados (HU14).

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `usuario_id` | integer | no | → `usuarios.id` |
| `fecha` | date | no |  |
| `clave` | varchar(30) | no | tipo de comida o «reenganche» |
| `titulo` | varchar(120) | no |  |
| `cuerpo` | text | no |  |
| `dispositivos` | integer | no | suscripciones a las que llegó |
| `enviado_en` | timestamp with time zone | no |  |

Única: (usuario_id, fecha, clave)

## `perfiles`

Datos del usuario para calcular requerimientos y generar el plan (RF04).

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `usuario_id` | integer | no | clave primaria; → `usuarios.id` |
| `edad` | integer | no |  |
| `sexo` | varchar(1) | no |  |
| `talla_cm` | float | no |  |
| `nivel_actividad` | varchar(20) | no |  |
| `distrito` | varchar(60) | no |  |
| `presupuesto_diario` | float | no |  |
| `preferencias` | json | no |  |
| `alergias` | texto (**cifrada**, JSON) | no | RNF04 |
| `actualizado_en` | timestamp with time zone | no |  |

## `planes`



| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `usuario_id` | integer | no | → `usuarios.id` |
| `inicio` | date | no |  |
| `meta_kcal` | float | no |  |
| `presupuesto_diario` | float | no |  |
| `costo_semanal` | float | no |  |
| `variedad_relajada` | boolean | no |  |
| `vigente` | boolean | no |  |
| `simplificado` | boolean | no | HU16 |
| `segundos` | float | no |  |
| `generado_en` | timestamp with time zone | no |  |

## `platos_rechazados`

Preparación que el usuario cambió en su plan; no vuelve a proponerse (HU11).

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `usuario_id` | integer | no | → `usuarios.id` |
| `preparacion_id` | integer | no | → `preparaciones.id` |
| `rechazado_en` | timestamp with time zone | no |  |

Única: (usuario_id, preparacion_id)

## `recalibraciones`

Evaluación de una semana completa con la tabla de reglas del Anexo 3 (HU16) y alzas de precio (HU17).

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `usuario_id` | integer | no | → `usuarios.id` |
| `semana` | integer | no |  |
| `desde` | date | no |  |
| `hasta` | date | no |  |
| `adherencia` | float | sí |  |
| `regla` | varchar(20) | no | avanzar | preguntar | simplificar | sin_datos |
| `simplificado` | boolean | no |  |
| `nivel_meta` | integer | no | meta semanal gradual |
| `mensaje` | text | no |  |
| `meta_kcal_antes` | float | sí |  |
| `meta_kcal_despues` | float | sí |  |
| `alzas` | json | no |  |
| `dificultad` | varchar(20) | sí |  |
| `creado_en` | timestamp with time zone | no |  |

Única: (usuario_id, semana)

## `registros_comida`

Comida marcada como cumplida (HU13). Se registra por fecha y tipo de comida, no por plan, para que regenerar el plan no borre lo ya registrado.

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `usuario_id` | integer | no | → `usuarios.id` |
| `fecha` | date | no |  |
| `tipo_comida` | varchar(15) | no |  |
| `preparacion_id` | integer | sí | → `preparaciones.id` |
| `registrado_en` | timestamp with time zone | no |  |

Única: (usuario_id, fecha, tipo_comida)

## `registros_peso`

Historial de peso: el del perfil y los registros semanales (RF13).

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `usuario_id` | integer | no | → `usuarios.id` |
| `fecha` | date | no |  |
| `peso_kg` | texto (**cifrada**, número) | no | RNF04 |

Única: (usuario_id, fecha)

## `suscripciones_push`

Suscripción Web Push de un dispositivo (HU14).

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `usuario_id` | integer | no | → `usuarios.id` |
| `endpoint` | varchar(500) | no |  |
| `p256dh` | varchar(200) | no |  |
| `auth` | varchar(100) | no |  |
| `creado_en` | timestamp with time zone | no |  |

Única: (endpoint)

## `comidas_planificadas`

Una comida del plan. Energía y costo se guardan tal como se calcularon al generarlo.

| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| `id` | integer | no | clave primaria |
| `plan_id` | integer | no | → `planes.id` |
| `dia` | integer | no | 0 = día de inicio |
| `tipo_comida` | varchar(15) | no |  |
| `preparacion_id` | integer | no | → `preparaciones.id` |
| `tamano` | float | no | fracción de la porción estándar |
| `energia_kcal` | float | no |  |
| `costo` | float | no |  |
| `proteinas_g` | float | sí |  |
| `grasas_g` | float | sí |  |
| `carbohidratos_g` | float | sí |  |
