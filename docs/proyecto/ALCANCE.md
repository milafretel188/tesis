# Documento de alcance del MVP

Artefacto de la actividad de requisitos de Scrum Solo (sprint 0). Fuente: Anexo 3 de `latex/tesis.tex`
y `docs/contexto/MVP_ESPECIFICACION.md`.

## Objetivo del producto

Que un adulto con exceso de peso de Lima Metropolitana, desde su celular, reciba un plan semanal de
comidas peruanas que cumpla su meta energética y su presupuesto con precios vigentes del SISAP, sepa
dónde le conviene comprar y sostenga el plan con registro de un toque, recordatorios y recalibración
semanal; y que la investigación obtenga los datos para los indicadores F1.1 a F3.2.

## Usuarios

| Usuario | Qué hace |
|---|---|
| Usuario final (adulto con exceso de peso) | Se registra, pasa el cribado, recibe y sigue su plan |
| Nutricionista colaborador | Valida reglas de cálculo, catálogo de preparaciones y una muestra de planes |
| Administrador e investigador | Supervisa la extracción, mantiene el catálogo y exporta datos anonimizados |

## Módulos (dentro del alcance)

1. **Perfil, cribado y requerimientos:** registro, consentimiento, SCOFF y condiciones clínicas,
   perfil, TMR (Mifflin), GET, meta y rangos de macronutrientes (RF01–RF05).
2. **Precios:** extracción diaria del SISAP con `sisap.api`, normalización, vínculo con las Tablas
   peruanas de composición (INS, 2017), imputación y panel de estado (RF06, RF07).
3. **Planes:** catálogo de preparaciones con costo, plan semanal por programación lineal entera, lista
   de compras con mercado sugerido (ADR-003) y sustituciones (RF08–RF11).
4. **Adopción de hábitos:** planificación «si–entonces», registro de un toque y peso semanal,
   recordatorios, progreso, rachas y logros, recalibración semanal y alertas (RF12–RF17).
5. **Administración:** estado de la extracción, catálogo y exportación CSV anonimizada (RF18).

## Fuera del alcance

- Actividad física (solo se registra el nivel habitual para el GET).
- Dietas terapéuticas: las personas con condiciones clínicas excluyentes se derivan a un profesional.
- Supermercados, bodegas y precios minoristas por mercado (el SISAP no los publica).
- Aplicaciones nativas en tiendas (se usa PWA).
- Pagos, compras en línea o entrega a domicilio.

## Restricciones

- Seis sprints de una semana (sprint 0 + 5) y una semana de implantación.
- Sin contenedores (ADR-002). Datos de salud cifrados y con roles (Ley N.º 29733); en el repositorio solo
  datos sintéticos.
- Parámetros nutricionales y umbrales de recalibración sujetos a validación del nutricionista.

## Criterio de éxito del MVP

Pasa el plan de casos de prueba (CP01–CP09), genera planes válidos para al menos 100 perfiles
sintéticos (F1.1–F1.3), cumple los RNF01–RNF07 y el grupo de validación lo usa una semana sin
errores bloqueantes.
