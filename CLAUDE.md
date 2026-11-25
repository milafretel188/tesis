# Proyecto: tesis + plataforma MVP

Este repositorio reúne la tesis de bachiller (UNI, Lima, 2026) y el software que la tesis evalúa.

**Título:** *Plataforma digital integral de orientación alimentaria personalizada enfocada en la adopción de hábitos saludables para reducir el exceso de peso en adultos de Lima Metropolitana, 2026.*

La plataforma genera planes de alimentación personalizados con los **precios reales de los mercados de Lima** (SISAP del MIDAGRI), sugiere **dónde comprar** según la ubicación del usuario e incluye componentes para que el usuario **sostenga el plan hasta formar hábitos**. La tesis mide su efecto sobre el exceso de peso con un diseño pre-experimental.

Lee primero `docs/contexto/CONTEXTO.md` (decisiones y su porqué), luego `docs/contexto/PENDIENTES.md`. Para el software, `docs/contexto/MVP_ESPECIFICACION.md`.

## Estructura del repositorio

```
SISAP/        Módulo de extracción de precios del SISAP (código previo del autor). Es una dependencia del backend: no romper su interfaz.
app/          MVP de la plataforma (backend + frontend). Se crea en esta etapa.
latex/        Tesis en LaTeX (tesis.tex, un solo archivo) y vista previa en PDF.
datos/        Base de datos de la tesis (ver datos/README.md): estudio (estructura, plantillas, diccionario; los datos reales van en datos/estudio/privado/, ignorado), insumos (precios SISAP), plataforma (esquema) y analisis/ (scripts del Cap. V)
docs/
  contexto/     CONTEXTO.md, PENDIENTES.md, MVP_ESPECIFICACION.md
  antecedentes/ Guía y registro de búsqueda, cribado (5 841 registros) y extracciones JSON de los 33 estudios incluidos
  referencia/   Índice oficial del asesor y tesis de ejemplo (solo referencia de estilo)
```

## Reglas para la tesis (`latex/tesis.tex`)

- Idioma: español formal, claro, sin tecnicismos innecesarios. Citas y referencias **APA 7** escritas a mano en el entorno `referenciasapa` (no hay BibTeX).
- Compila con pdfLaTeX (Overleaf). Localmente: `latexmk -pdf latex/tesis.tex`. Usa `babel` en español, `pgfplots`/TikZ para gráficas y figuras, `longtable` para tablas largas.
- `\pendiente{...}` marca en gris lo que falta completar; `[n]` y `[ ]` son datos de campo por llenar. No borrar un `\pendiente` sin resolverlo.
- **Respetar el índice oficial del asesor** (`docs/referencia/indice_oficial_asesor.pdf`) por encima de la tesis de ejemplo.
- **Estructura de la formulación (regla del asesor), mantenerla idéntica en todo el documento** (Cap. I, Cap. III, Cap. V, Anexo 1 y Anexo 2):
  - Título = VI + *para reducir el* + VD + unidad de análisis + lugar + año.
  - Problema general = «¿De qué manera [VI] reduce el exceso de peso en adultos de Lima Metropolitana, 2026?»
  - Problemas específicos = VI + *reduce* + cada indicador de la VD (IMC, circunferencia de cintura, porcentaje de grasa corporal).
  - Objetivos = «Determinar» + problema. Hipótesis = VI + «reduce significativamente» + VD o indicador.
  - Si cambias una formulación, cámbiala en todos los lugares donde aparece (búscala con grep).
- **Datos y cifras:** nunca inventar. Las cifras de los antecedentes salen de `docs/antecedentes/extracciones/*.json` (extraídas del texto completo, con página). Las estadísticas de contexto deben ser las más recientes disponibles y citarse con su fuente.
- No escribir texto «tipo prompt» ni plantillas dentro de la tesis (el asesor lo objetó).
- La tesis es **solo de alimentación**: la actividad física no forma parte de la intervención (solo aparece como limitante, NAF del gasto energético y recomendación futura).
- Metodología de software: **Scrum Solo** (Pagotto et al., 2016), no Scrum de equipo ni comparación con XP/Kanban/RUP.
- Al terminar una edición, compilar y revisar que no haya errores ni tablas desbordadas.

## Reglas para el software (`app/` y `SISAP/`)

- El desarrollo se documenta como **Scrum Solo**: sprints de una semana, historias HU01–HU20 del Anexo 3 de la tesis (Tabla «Product Backlog»). Cada cambio relevante debe poder trazarse a una HU.
- **Mantener sincronizados software y tesis:** si cambia el stack, la arquitectura, los requisitos o los parámetros (déficit, mínimos de ingesta, reglas de recalibración), actualizar el Capítulo IV y el Anexo 3 de `latex/tesis.tex`.
- `SISAP/` es un módulo independiente: el backend lo consume por una interfaz clara (función o servicio que devuelve precios normalizados con fecha y mercado). No mezclar su código con el de `app/`.
- Datos de salud = datos sensibles (Ley N.º 29733): no subir datos reales de participantes al repositorio; usar datos sintéticos en pruebas.
- Pruebas automatizadas para los cálculos (TMR Mifflin, GET, meta energética, costo de preparaciones, índice de adherencia). Caso de control: mujer, 35 años, 80 kg, 160 cm, sedentaria → TMR 1 464 kcal; GET ≈ 2 050 kcal; meta = GET ≈ 2 050 kcal (desde el 24/11/2026 la tesis trata de hábitos alimentarios, no de bajar de peso: sin déficit).
