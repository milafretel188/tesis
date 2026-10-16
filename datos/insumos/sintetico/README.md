# Catálogo sintético (provisional)

Datos para probar y mostrar la plataforma mientras no estén disponibles las **Tablas peruanas de
composición de alimentos (INS, 2017)** ni el **catálogo de preparaciones revisado por el nutricionista**.

- `alimentos.csv`: 43 alimentos con energía y nutrientes por 100 g **aproximados** (no son los de las Tablas).
- `equivalencias.csv`: vínculo con los nombres **reales** de los productos del SISAP, de modo que los costos
  se calculan con precios reales.
- `preparaciones.csv` e `ingredientes.csv`: 48 preparaciones peruanas ilustrativas, con pasos y tiempo,
  marcadas como no revisadas.

Los genera `generar_catalogo.py`. Se cargan desde `app/backend`:

```bash
.venv/Scripts/python -m app.cli importar-alimentos ../../datos/insumos/sintetico/alimentos.csv
.venv/Scripts/python -m app.cli importar-equivalencias ../../datos/insumos/sintetico/equivalencias.csv
.venv/Scripts/python -m app.cli importar-preparaciones ../../datos/insumos/sintetico/preparaciones.csv ../../datos/insumos/sintetico/ingredientes.csv
```

**Para reemplazarlo** por los datos reales, se cargan los archivos reales con los mismos comandos y el mismo
formato (`docs/proyecto/FORMATOS_DATOS.md`). En una base nueva basta con no cargar estos archivos; en una
base que ya los tiene, conviene empezar desde una base limpia, porque los alimentos sintéticos (códigos
`S01`–`S43`) y sus preparaciones seguirían disponibles para el optimizador.

No usar estos datos para reportar resultados de la tesis.
