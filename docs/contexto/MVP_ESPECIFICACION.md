# Especificación del MVP

Resumen operativo del Anexo 3 de la tesis (`latex/tesis.tex`, sección «Anexo 3: Desarrollo del trabajo de investigación»). Si algo se decide distinto al construir, actualizar **este archivo y el Anexo 3**.

## 1. Objetivo del MVP

Que un adulto con exceso de peso de Lima Metropolitana, desde su celular:
1. Se registre, acepte el consentimiento y pase un cribado (SCOFF y condiciones clínicas).
2. Reciba su meta energética y un **plan semanal de comidas peruanas** que cumpla energía, macronutrientes y **su presupuesto diario**, calculado con **precios vigentes del SISAP**.
3. Obtenga la **lista de compras agrupada en el mercado más conveniente** según su distrito.
4. Registre con un toque lo que cumplió y su peso semanal, reciba recordatorios, vea rachas y progreso, y que el plan **se recalibre cada semana**.
5. El investigador pueda exportar datos anonimizados para calcular los indicadores X1.1–X2.2.

## 2. Usuarios

- Usuario final (adulto con exceso de peso).
- Nutricionista colaborador (valida reglas, catálogo y planes).
- Administrador/investigador (estado de extracción, catálogo, exportación).

## 3. Requisitos funcionales (RF01–RF18)

| ID | Requisito |
|---|---|
| RF01 | Registro e inicio de sesión seguros |
| RF02 | Consentimiento informado y registro de aceptación |
| RF03 | Cribado (SCOFF, condiciones clínicas) que bloquea el plan y deriva a un profesional |
| RF04 | Perfil: edad, sexo, peso, talla, nivel de actividad habitual, distrito, presupuesto diario, preferencias, alergias |
| RF05 | Requerimiento energético, meta energética y rangos de macronutrientes |
| RF06 | Extracción programada de precios del SISAP (módulo `SISAP/`) |
| RF07 | Normalización de precios y vínculo con las Tablas peruanas de composición (INS 2017) |
| RF08 | Plan semanal que cumple meta, macros, presupuesto y preferencias |
| RF09 | Detalle de cada preparación: ingredientes, porciones, nutrientes, costo |
| RF10 | Lista de compras e indicación de si conviene comprar en el mercado de la zona o en un mayorista, según costo y distancia (ADR-003) |
| RF11 | Sustitución de preparación o ingrediente por equivalentes en energía y costo |
| RF12 | Planificación «si–entonces»: momento de la rutina para cada comida |
| RF13 | Autorregistro de un toque de comidas y peso semanal |
| RF14 | Recordatorios configurables |
| RF15 | Progreso, rachas y logros |
| RF16 | Recalibración semanal según adherencia y peso |
| RF17 | Alerta ante pérdida de peso excesivamente rápida |
| RF18 | Panel de administración y exportación anonimizada (CSV) |

Requisitos no funcionales (ISO/IEC 25010): registro en ≤ 2 toques y SUS ≥ 68; plan semanal en < 10 s y operaciones en < 2 s; si falla la extracción, usar últimos precios válidos y notificar; hash de contraseñas, HTTPS, cifrado de datos de salud, roles (Ley 29733); módulos desacoplados; PWA en Android/iOS; exportación CSV.

## 4. Cálculos y modelos

- **TMR (Mifflin-St Jeor):** hombres 10P + 6,25T − 5E + 5; mujeres 10P + 6,25T − 5E − 161.
- **GET = TMR × NAF**, NAF = 1,40 (sedentario/ligero), 1,70 (activo), 2,00 (vigoroso).
- **Meta:** E = max(GET − 500, Emin), Emin = 1 500 kcal hombres / 1 200 kcal mujeres. Recalcular cada 2 semanas con el peso registrado.
- **Macros:** proteínas 15–25 %, grasas 20–30 %, carbohidratos 45–60 % de la energía.
- **Costo de preparación:** c_r = Σ q_ri · p_i / f_i (cantidad, precio por kg, fracción comestible).
- **Plan semanal (programación lineal entera):** y_dmr ∈ {0,1}; minimizar Σ (c_r − λ·g_r)·y_dmr sujeto a: una preparación por comida y tipo compatible; energía diaria entre 0,9E y 1,1E; macros en rango; costo diario ≤ presupuesto B; ≥ 5 porciones de frutas y verduras al día; cada preparación ≤ 2 veces por semana; excluir alérgenos y rechazos. Si es infactible: relajar variedad y, si sigue infactible, informar el presupuesto mínimo (nunca entregar un plan inadecuado).
- **Mercado sugerido:** S_k = Σ_i Q_i·p_ik + μ·dist(u,k); k* = argmin S_k entre mercados candidatos del distrito.
- **Imputación de precios:** mediana de otros mercados en la misma fecha; si no, último precio válido del mismo mercado.
- **Adherencia semanal:** A_s = comidas cumplidas / comidas planificadas.

Reglas de recalibración (validar umbrales con el nutricionista):

| Condición | Acción |
|---|---|
| A_s ≥ 0,80 | Mantener plan y proponer nueva meta gradual |
| 0,50 ≤ A_s < 0,80 | Mantener y preguntar qué dificultó |
| A_s < 0,50 dos semanas | Simplificar plan (menos preparaciones, recetas más rápidas) |
| 3 días sin registros | Mensaje de reenganche con acción pequeña |
| Ingrediente sube > 15 % | Proponer sustituto del mismo grupo más barato |
| Pérdida > 1 kg/semana dos semanas | Subir meta energética y recomendar consulta |

Técnicas de cambio de conducta (taxonomía de Michie et al., 2013) mapeadas a funciones: metas graduales (1.1, 1.5), si–entonces (1.4), autorregistro (2.3, 2.4), resumen semanal (2.2, 1.6), recordatorios (7.1), repetición en mismo contexto (8.3), sustituciones (8.2, 1.2), rachas/logros (10.3), recetas (4.1), lista por mercado (12.1), contenidos (5.1).

## 5. Arquitectura (decidida en el sprint 0)

Cliente-servidor. Cliente: aplicación web progresiva (móvil primero). Servidor: API con módulos **perfil-cribado-requerimientos**, **precios** (consume `SISAP/` como tarea programada ETL), **planes** (catálogo + optimización + lista de compras), **adopción de hábitos** (registro, recordatorios, recalibración) y **administración**. Base de datos relacional.

Stack aprobado (ADR-001, ADR-002 en `docs/decisiones/`): React + Vite + TypeScript PWA · Python 3.12 FastAPI · PuLP (CBC) · SQLAlchemy + Alembic con SQLite en desarrollo y PostgreSQL en el despliegue (sin PostGIS) · APScheduler · Web Push · GitHub Actions. **Sin Docker.** El backend consume `SISAP/` con `sisap.api.obtener_precios`.

Mercado sugerido (ADR-003): los precios del plan son los minoristas promedio de Lima; para la lista de compras se compara el mercado de la zona (minorista, distancia 0) con Santa Anita, el Gran Mercado Mayorista y el Mercado N.° 2 (mayoristas), y se sugiere un mayorista solo si el ahorro supera un umbral U.

Entidades: Usuario, Perfil, Alimento (TPCA), ProductoSISAP, Precio, Mercado, Preparación, Ingrediente, PlanAlimentario, ComidaPlanificada, Registro, Logro, Notificación.

## 6. Product Backlog y sprints (Scrum Solo, 6 sprints de 1 semana: sprint 0 + 5 de desarrollo)

El detalle (roles, ciclo semanal, definición de terminado, puntos por sprint y riesgos) está en el Capítulo IV de `latex/tesis.tex`.

| Sprint | Historias | Incremento |
|---|---|---|
| 0 | — | Alcance, criterios de aceptación de HU01–HU20, decisión de stack y de RF10 (mercado sugerido), repositorio con CI y contenedores, interfaz del módulo `SISAP/`, pruebas de los cálculos base (caso de control) |
| 1 | HU01 registro y consentimiento; HU02 cribado; HU03 perfil y presupuesto; HU04 meta calórica; HU05 precios SISAP automáticos (22 pts) | Registro, perfil, requerimientos y extracción programada |
| 2 | HU06 vínculo SISAP–tablas INS; HU07 estado de extracción; HU08 receta, porciones y costo; HU20 instalar como PWA (14 pts) | Catálogo con costo, panel de estado y PWA instalable |
| 3 | HU09 plan semanal dentro del presupuesto; HU10 lista por mercado (21 pts) | Motor de optimización y lista de compras |
| 4 | HU11 cambiar plato; HU12 si–entonces; HU13 registro de un toque y peso; HU14 recordatorios; HU15 progreso, rachas, logros (23 pts) | Sostener el plan día a día |
| 5 | HU16 recalibración; HU17 sustituto por precio; HU18 alerta; HU19 exportación anonimizada (19 pts) | Listo para intervención |
| Implantación | — | Despliegue y prueba con grupo de validación (nutricionista + 5 usuarios) |

## 7. Casos de prueba clave

CP01 SCOFF ≥ 2 bloquea plan · CP02 mujer 35 a, 80 kg, 160 cm, sedentaria → TMR 1 464, GET ≈ 2 050, meta ≈ 1 550 · CP03 SISAP caído usa últimos precios y notifica · CP04 plan cumple energía ±10 %, macros y presupuesto · CP05 presupuesto infactible informa mínimo · CP06 mercado con menor S_k · CP07 A_s < 0,5 dos semanas simplifica · CP08 ingrediente +20 % propone sustituto · CP09 −1,3 kg/sem dos semanas alerta y ajusta meta. Además: generar planes para ≥ 100 perfiles sintéticos y reportar X1.1–X1.3.
