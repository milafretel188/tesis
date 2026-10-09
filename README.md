# Tesis: plataforma digital de orientación alimentaria personalizada

Repositorio de la tesis de bachiller *Plataforma digital integral de orientación alimentaria
personalizada enfocada en la adopción de hábitos saludables para reducir el exceso de peso en adultos de
Lima Metropolitana, 2026* (UNI, Lima).

La plataforma genera planes de alimentación personalizados con los precios reales de los mercados de
Lima, que se obtienen del portal SISAP del MIDAGRI. Además sugiere dónde comprar según la ubicación del
usuario e incluye componentes para que sostenga el plan hasta formar hábitos. La tesis mide su efecto
sobre el exceso de peso (IMC, circunferencia de cintura y porcentaje de grasa corporal) con un diseño
pre-experimental de pre-test y post-test.

## Estructura

```
SISAP/   Extractor de precios y abastecimiento del portal SISAP (Python). Módulo independiente:
         el backend lo consume como dependencia. Ver SISAP/README.md.
app/     MVP de la plataforma: backend (FastAPI) y frontend (PWA). Ver app/README.md.
latex/   La tesis en un solo archivo (tesis.tex) y su vista previa en PDF.
datos/   La base de datos de la tesis: estructura del estudio (sin datos de participantes), precios del
         SISAP, esquema de la plataforma y scripts de análisis. Ver datos/README.md.
docs/
  contexto/      CONTEXTO.md (decisiones y su porqué), PENDIENTES.md, MVP_ESPECIFICACION.md
  antecedentes/  Guía y registro de la búsqueda, cribado y extracciones JSON de los 33 estudios incluidos
  referencia/    Índice oficial del asesor y tesis de ejemplo (solo como referencia de estilo)
```

## Uso rápido

Extraer precios del SISAP (los CSV quedan en `SISAP/data/` y el log en `SISAP/logs/`):

```bash
cd SISAP
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt   # en Mac/Linux: .venv/bin/python
.venv/Scripts/python main.py
```

Compilar la tesis (pdfLaTeX, también funciona en Overleaf):

```bash
cd latex
latexmk -pdf tesis.tex
```

## Cómo se trabaja

- La metodología de desarrollo es Scrum Solo, con sprints de una semana. Cada cambio del software se
  traza a una historia de usuario (HU01–HU20) del Anexo 3 de la tesis.
- Software y tesis se mantienen sincronizados: si cambian el stack, la arquitectura, los requisitos o los
  parámetros, se actualizan también el Capítulo IV y el Anexo 3 de `latex/tesis.tex`.
- Los datos de salud de los participantes son sensibles (Ley N.º 29733) y no se suben al repositorio;
  van en `datos/estudio/privado/`, que git ignora.
  Las pruebas usan datos sintéticos.

Las reglas detalladas para trabajar con Claude Code están en [`CLAUDE.md`](CLAUDE.md).
