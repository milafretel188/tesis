# Guía de búsqueda bibliográfica (antecedentes)

Objetivo: obtener los registros de cada base para que yo haga la depuración (duplicados, título/resumen, criterios IC/EC) y te diga qué textos completos descargar.

Tema: plataforma de orientación **alimentaria** enfocada en la adopción de hábitos para **reducir el exceso de peso** en adultos (sin actividad física).

## Qué debes hacer

1. Ejecuta cada consulta (Q1 a Q5 y QN) en cada base, con los filtros indicados.
2. Anota en la tabla de registro: fecha, base, consulta, resultados **brutos** (sin filtros), resultados **tras filtros** y registros **exportados**.
3. Exporta los registros con estos campos como mínimo: **título, autores, año, revista/fuente, DOI, resumen, palabras clave, tipo de documento**.
4. Envíame los archivos exportados (uno por base y consulta) y la tabla de registro.
5. Si una consulta da **más de ~800 registros tras filtros** en una base, no la exportes todavía: anota el número y avísame; la reformulamos (y dejamos constancia, como en la tesis de ejemplo).

Filtros comunes: años **2021–2026**; idioma **inglés o español**; tipo **artículo, artículo de conferencia o revisión**.

### Cómo exportar

| Base | Formato | Detalle |
|---|---|---|
| Scopus | CSV | Marca "Citation information" + "Abstract & keywords". Máx. 2 000 por exportación. |
| Web of Science | Excel o "Tab delimited file" | Record content: "Full Record". Máx. 1 000 por lote. |
| PubMed | CSV (o "PubMed" format) | Botón *Save* → *All results* → Format *CSV*. El CSV no trae resumen; si puedes, guarda también en formato *PubMed* (sí lo trae). |
| IEEE Xplore | CSV | *Export* → *Download* → CSV (incluye abstract). |
| SciELO | RIS o CSV | Selecciona todos → *Export*. |
| LILACS (BVS) | CSV o RIS | *Exportar* → todos los resultados. |
| ALICIA / RENATI | Manual | Copia en una hoja de cálculo: título, autor, año, universidad, enlace y resumen. |

### Tabla de registro (llénala y envíamela)

| Fecha | Base | Consulta | Brutos | Tras filtros | Exportados | Observación |
|---|---|---|---|---|---|---|
| | Scopus | Q1 | | | | |
| | ... | ... | | | | |

---

## Cadenas por base de datos

### Scopus (campo: búsqueda avanzada)

Añade al final de cada una: `AND PUBYEAR > 2020 AND PUBYEAR < 2027`

**Q1 – Intervenciones digitales de alimentación para reducir el exceso de peso en adultos**
```
TITLE-ABS-KEY ( ( "mobile app*" OR "smartphone app*" OR mhealth OR "mobile health" OR "digital intervention*" OR "digital platform*" OR "web-based" OR ehealth ) AND ( overweight OR obes* OR "weight loss" OR "body mass index" OR "waist circumference" OR "body fat" ) AND ( diet* OR nutrition* OR eating OR meal* ) AND ( adult* ) AND ( trial OR effectiveness OR efficacy ) )
```

**Q2 – Recomendación y planificación de menús**
```
TITLE-ABS-KEY ( ( "food recommend*" OR "meal recommend*" OR "recipe recommend*" OR "diet recommend*" OR "meal plan*" OR "menu planning" OR "diet optimi*" ) AND ( personali* OR "recommender system*" OR "linear programming" OR optimi* ) AND ( health* OR nutrition* ) )
```

**Q3 – Adopción de hábitos alimentarios y adherencia**
```
TITLE-ABS-KEY ( ( adherence OR engagement OR retention OR attrition OR "behavio* change technique*" OR gamif* OR "habit formation" OR automaticity OR "just-in-time" ) AND ( app OR apps OR mhealth OR "mobile health" OR "digital intervention*" ) AND ( "eating habit*" OR "dietary habit*" OR "healthy eating" OR "weight loss" OR obes* OR overweight ) )
```

**Q4 – Precio de los alimentos y asequibilidad**
```
TITLE-ABS-KEY ( ( "food price*" OR "diet cost" OR "cost of diet*" OR affordab* OR "food budget" ) AND ( "healthy diet*" OR "nutritious diet*" OR "diet quality" OR "meal plan*" ) AND ( optimi* OR "linear programming" OR "web scraping" OR "price data" OR recommend* OR app ) )
```

**Q5 – Perú y América Latina**
```
TITLE-ABS-KEY ( ( mhealth OR "mobile health" OR app OR apps OR "digital health" OR "text messag*" OR ehealth ) AND ( obes* OR overweight OR "weight loss" OR diet* OR "eating habit*" ) AND ( Peru OR "Latin America" OR Mexico OR Colombia OR Chile OR Brazil OR Argentina OR Ecuador ) )
```

### Web of Science (Advanced search; Core Collection)

Usa las mismas cadenas reemplazando `TITLE-ABS-KEY ( ... )` por `TS=( ... )`. Filtro de años con *Publication Years* 2021–2026 y *Document Types*: Article, Proceedings Paper, Review Article.

### PubMed (Advanced)

Filtros en la barra lateral: *Publication date* 2021–2026, *Humans*, *Adult: 19+ years*, *English/Spanish*.

**Q1**
```
("mobile applications"[MeSH] OR "telemedicine"[MeSH] OR "mobile app*"[tiab] OR "smartphone app*"[tiab] OR mhealth[tiab] OR "mobile health"[tiab] OR "digital intervention*"[tiab] OR ehealth[tiab]) AND ("overweight"[MeSH] OR "obesity"[MeSH] OR "weight loss"[tiab] OR "body mass index"[tiab] OR "waist circumference"[tiab] OR "body fat"[tiab]) AND ("diet"[MeSH] OR diet*[tiab] OR nutrition*[tiab] OR eating[tiab] OR meal*[tiab]) AND (trial[tiab] OR effectiveness[tiab] OR efficacy[tiab])
```

**Q2**
```
("food recommend*"[tiab] OR "meal recommend*"[tiab] OR "recipe recommend*"[tiab] OR "diet recommend*"[tiab] OR "meal plan*"[tiab] OR "menu planning"[tiab] OR "diet optimi*"[tiab]) AND (personali*[tiab] OR "recommender system*"[tiab] OR "linear programming"[tiab] OR optimi*[tiab])
```

**Q3**
```
(adherence[tiab] OR engagement[tiab] OR retention[tiab] OR attrition[tiab] OR "behavior change technique*"[tiab] OR "behaviour change technique*"[tiab] OR gamif*[tiab] OR "habit formation"[tiab] OR automaticity[tiab] OR "just-in-time"[tiab]) AND (app[tiab] OR apps[tiab] OR mhealth[tiab] OR "mobile health"[tiab] OR "digital intervention*"[tiab]) AND ("eating habit*"[tiab] OR "dietary habit*"[tiab] OR "healthy eating"[tiab] OR "weight loss"[tiab] OR obes*[tiab] OR overweight[tiab])
```

**Q4**
```
("food price*"[tiab] OR "diet cost"[tiab] OR "cost of diet*"[tiab] OR affordab*[tiab] OR "food budget"[tiab]) AND ("healthy diet*"[tiab] OR "nutritious diet*"[tiab] OR "diet quality"[tiab] OR "meal plan*"[tiab]) AND (optimi*[tiab] OR "linear programming"[tiab] OR "web scraping"[tiab] OR "price data"[tiab] OR recommend*[tiab] OR app[tiab])
```

**Q5**
```
(mhealth[tiab] OR "mobile health"[tiab] OR app[tiab] OR apps[tiab] OR "digital health"[tiab] OR "text messag*"[tiab] OR ehealth[tiab]) AND (obes*[tiab] OR overweight[tiab] OR "weight loss"[tiab] OR diet*[tiab] OR "eating habit*"[tiab]) AND (Peru[tiab] OR "Latin America"[tiab] OR Mexico[tiab] OR Colombia[tiab] OR Chile[tiab] OR Brazil[tiab] OR Argentina[tiab] OR Ecuador[tiab] OR "Peru"[MeSH] OR "Latin America"[MeSH])
```

### IEEE Xplore (Command Search, "All Metadata")

Filtro: años 2021–2026. Q5 casi no tendrá resultados; ejecútala igual y anota el número.

**Q1**
```
("mobile app" OR "smartphone app" OR mhealth OR "mobile health" OR "digital intervention" OR "digital platform") AND (overweight OR obesity OR "weight loss" OR "body mass index") AND (diet OR nutrition OR eating OR meal)
```
**Q2**
```
("food recommendation" OR "meal recommendation" OR "recipe recommendation" OR "diet recommendation" OR "meal planning" OR "menu planning" OR "diet optimization") AND (personalized OR "recommender system" OR "linear programming" OR optimization)
```
**Q3**
```
(adherence OR engagement OR retention OR gamification OR "behavior change" OR "habit formation") AND (app OR mhealth OR "mobile health") AND ("eating habits" OR "healthy eating" OR diet OR "weight loss" OR obesity)
```
**Q4**
```
("food price" OR "diet cost" OR affordability OR "food budget") AND ("healthy diet" OR "diet quality" OR "meal planning") AND (optimization OR "linear programming" OR "web scraping" OR recommendation)
```
**Q5**
```
(mhealth OR "mobile health" OR app OR "digital health") AND (obesity OR overweight OR diet OR nutrition) AND (Peru OR "Latin America")
```

### SciELO (búsqueda avanzada; todos los índices)

Filtro: años 2021–2026. Ejecuta una cadena en inglés y otra en español por consulta, y suma (yo elimino duplicados).

- **Q1-ES:** `("aplicación móvil" OR app OR mhealth OR "salud móvil" OR "intervención digital" OR "plataforma digital") AND (sobrepeso OR obesidad OR "pérdida de peso" OR "índice de masa corporal") AND (alimentación OR dieta OR nutrición)`
- **Q1-EN:** `("mobile app*" OR mhealth OR "mobile health" OR "digital intervention*") AND (overweight OR obes* OR "weight loss") AND (diet* OR nutrition*)`
- **Q2/Q4-ES:** `("plan de alimentación" OR "planificación de menús" OR "recomendación de alimentos" OR "costo de la dieta" OR "dieta saludable") AND (optimización OR "programación lineal" OR precio* OR asequib*)`
- **Q3-ES:** `(adherencia OR "cambio de conducta" OR gamificación OR hábito*) AND ("aplicación móvil" OR app OR "salud móvil") AND (obesidad OR sobrepeso OR alimentación OR "hábitos alimentarios")`
- **Q5-ES:** `("salud digital" OR "aplicación móvil" OR mhealth OR "mensajes de texto") AND (obesidad OR sobrepeso OR alimentación) AND (Perú OR "América Latina")`

### LILACS (portal BVS, búsqueda avanzada)

Filtro: base LILACS, años 2021–2026. Usa las mismas cadenas en español de SciELO; si el portal lo permite, añade `tw:` antes de cada bloque, por ejemplo:
```
tw:("aplicación móvil" OR "salud móvil" OR mhealth OR app) AND tw:(sobrepeso OR obesidad) AND tw:(alimentación OR dieta OR nutrición)
```

### ALICIA (CONCYTEC) y RENATI (SUNEDU) – antecedentes nacionales

Filtro: tipo *tesis*; años 2021–2026. Prueba estas combinaciones (los buscadores son simples; si no aceptan booleanos, busca cada frase por separado y anota los resultados):

1. `"aplicación móvil" nutrición`
2. `"aplicación móvil" obesidad`
3. `"aplicativo" "hábitos alimentarios"`
4. `"plataforma web" alimentación saludable`
5. `aplicación sobrepeso "plan de alimentación"`

---

## Después

Con tus archivos haré: (1) unificación y eliminación de duplicados; (2) revisión de título y resumen con los códigos de exclusión EC1–EC6; (3) una lista corta (20–25 estudios) para que descargues los **PDF completos** (los de pago, por el acceso institucional de la UNI); (4) con los PDF, completo la matriz de comparación, la síntesis por líneas y la brecha.
