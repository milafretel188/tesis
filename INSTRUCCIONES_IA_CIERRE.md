# Instrucciones para la IA que cierra la tesis

Lee este archivo completo antes de tocar nada. La autora te entregará dos CSV: las respuestas del post-test
(Google Forms) y la exportación del panel de investigadora de la plataforma. Con ellos completas todo lo que falta.
Repositorio: la raíz es la carpeta que contiene este archivo. Sistema: Windows (Git Bash y PowerShell), Python de
Anaconda, pandoc en `C:\Users\dahsa\AppData\Local\Pandoc`, Microsoft Word, Excel y PowerPoint instalados.

## Reglas que no se rompen

1. **No inventar datos.** Toda cifra sale de la salida del script de análisis. Si algo no se puede calcular, se
   dice en el texto, no se rellena.
2. **Privacidad (Ley N.° 29733).** Los CSV con respuestas van solo en `datos/estudio/privado/`, que está en
   `.gitignore`. Nunca se suben a GitHub ni se copian a otra carpeta del repositorio. En la tesis solo van
   resultados agrupados y códigos (P0002…), nunca nombres ni correos.
3. **No editar el Word a mano.** Las fuentes de la tesis son `docs/tesis_final/*.md`. El Word y el PDF se generan
   con `docs/tesis_final/construir.py`.
4. **Formulación del asesor, idéntica en todo el documento.** No cambiar la redacción de problemas, objetivos ni
   hipótesis. Variable independiente: «la plataforma web de planificación de menús con optimización de costos».
   Dimensiones de Y: Y1 consumo de alimentos recomendados, Y2 moderación de alimentos no recomendados,
   Y3 prácticas de alimentación.
5. **Estilo:** español formal y claro, APA 7, coma decimal («39,2»), espacio como separador de miles («1 949»),
   *t*, *p* y *d*~z~ en cursiva como ya están en los capítulos, «p < 0,001» cuando corresponda. Sin texto tipo
   plantilla dentro de la tesis.
6. Las marcas `[texto]{custom-style="Pendiente"}` son lo que falta. Al completarlas se reemplaza **toda** la marca
   (corchetes y `{custom-style="Pendiente"}` incluidos) por el texto final. `[ ]{custom-style="Pendiente"}` es una
   celda vacía de tabla.

## Paso 1. Guardar los dos CSV (nombres exactos)

| Archivo que entrega la autora | Guardarlo como |
|---|---|
| Respuestas del post-test (Google Forms) | `datos/estudio/privado/postest.csv` |
| Exportación del panel (`datos_estudio_AAAA-MM-DD.csv`) | `datos/estudio/privado/exportacion.csv` |

`datos/estudio/privado/pretest.csv` ya existe (pre-test, 40 participantes). `codigos.csv` está vacío a propósito:
los códigos del formulario ya son los de la plataforma (P0002 a P0041), no hay que llenarlo.

## Paso 2. Calcular los resultados

```bash
python datos/analisis/habitos_pre_post.py
```

Guarda la salida completa. Contiene: participantes emparejados; puntajes de Y1, Y2, Y3 y total en el pre-test y
el post-test; alfa de Cronbach; por dimensión, diferencia media (DE), Shapiro-Wilk, *t* para muestras
relacionadas, Wilcoxon y *d*~z~; edad, sexo y gasto; SUS; indicadores X1.1, X2.1, X3.1 y costo; y Spearman entre
X3.1 y el cambio de cada dimensión (F(x)). También guarda `datos/estudio/privado/matriz_habitos.csv`.

**Para la Tabla 14 hacen falta las medias del pre-test solo de los emparejados.** El script imprime las del
pre-test completo (n = 40); si hay menos emparejados, calcúlalas desde `matriz_habitos.csv` (columnas `Y1_pre`,
`Y1_post`, etc.).

**Reglas de decisión** (son las del Capítulo III; no cambiarlas):
- Si Shapiro-Wilk de la diferencia da *p* ≥ 0,05, se informa la *t* para muestras relacionadas; si *p* < 0,05,
  la prueba de Wilcoxon.
- Se rechaza H~0~ si *p* < 0,05 **y** la diferencia media (post − pre) es positiva.
- La hipótesis general se acepta solo si se rechaza H~0~ en las tres dimensiones.
- F(x): informar *rho* y *p* de Spearman para cada dimensión, sin convertirlo en hipótesis.

## Paso 3. Completar las fuentes de la tesis (`docs/tesis_final/`)

| Archivo | Qué completar |
|---|---|
| `05_capitulo_V.md` | **5.1.1:** reemplazar el pendiente por cuántos completaron el post-test, cuántos se emparejaron y cuántos abandonaron. **Tabla 12:** n con pre-test (40), n con pre y post, edad media (DE), mujeres n (%), gasto diario mediano (S/). **Tabla 13:** media (DE), mínimo y máximo de X1.1, X2.1, X3.1 y costo diario. **Tabla 14:** pre-test de los emparejados, post-test y diferencia, cada uno como «media (DE)»; corregir la nota de la tabla para que diga el n emparejado. **Pendiente bajo la Tabla 14:** ítems que más cambiaron y media del SUS (68 = promedio de referencia). **Tabla 15:** W, gl (= n emparejados), *p* y decisión («Normal» o «No normal»). **Tabla 16:** prueba usada, estadístico, *p*, *d*~z~ y decisión («Se rechaza H~0~» / «No se rechaza H~0~»). **Hipótesis general** y **F(x)**: reemplazar sus pendientes. **5.3.1, 5.3.2 y 5.3.3:** reemplazar cada pendiente por la interpretación; en 5.3.2 comparar con Atalaya Benites y Mamani-Urrutia (2026), Mar Porras y Valdivia Huarac (2024), Li et al. (2026), Zhou et al. (2026), Vanwinkelen et al. (2026) y Shatwan et al. (2023), usando solo las cifras que ya están en el Capítulo I. Si una dimensión no mejoró, decirlo y discutirlo (duración de dos semanas, autorreporte, alfa de 0,588 en Y3). |
| `06_conclusiones.md` | Conclusiones 1 a 3: una por objetivo específico, con la diferencia media, el estadístico y el *p*. Conclusión 4: el objetivo general. La 5 (optimización de costos) ya está. |
| `00_preliminares.md` | Último pendiente del **Resumen** y del **Abstract**: resultados por dimensión con la prueba y el *p* (en inglés en el Abstract), en dos o tres oraciones. |
| `03_capitulo_III.md` | Si los emparejados son menos de 34, agregar en 3.7 (Limitaciones) que la potencia es menor que la planificada. Si cambia la muestra final, mencionarla en 3.3.2. |
| `08_anexos.md` | **Anexo 4.2:** si la autora entregó la constancia firmada, guardarla como `docs/tesis_final/img/constancia_experta.png` (o `.jpg`) y reemplazar el pendiente por `![](img/constancia_experta.png){width=15cm}` dentro de un bloque `::: {custom-style="Centrado"}`. Si no la entregó, dejar el pendiente y avisar. |
| `completar_tesis.md` (raíz) | Marcar con `[x]` los pasos hechos. |

No tocar los demás capítulos salvo que una cifra nueva lo exija.

## Paso 4. Generar el Word y el PDF

```bash
export PATH="$PATH:/c/Users/dahsa/AppData/Local/Pandoc"
python docs/tesis_final/construir.py
cp entregas/version_final/generado/Fretel_Calderon_Milagros_versionFinal.docx entregas/version_final/
cp entregas/version_final/generado/Fretel_Calderon_Milagros_versionFinal.pdf entregas/version_final/
```

- La salida debe decir `marcas de pendiente: 0` (o 1 si falta la constancia). Si hay más, faltó algo del Paso 3.
- Word se abre en segundo plano para actualizar los índices y exportar el PDF; no lo cierres a la fuerza mientras
  corre.
- Revisar el PDF: Tablas 12 a 16 llenas, sin texto en gris, índices con número de página.

## Paso 5. Completar la presentación

En `docs/tesis_final/generar_ppt.py`:
- `POST = {"Y1": …, "Y2": …, "Y3": …}` con las medias del post-test (números, por ejemplo `46.3`). Si cambiaron
  las medias del pre-test por el emparejamiento, actualizar también `PRE`.
- `PRUEBAS = {"HE1": ("t = …" o "W = …", "p = …", "dz = …", "Se acepta" / "No se acepta"), …}` para HE1, HE2 y HE3.
- En la diapositiva «Conclusiones», reemplazar los tres textos `"[Conclusión sobre Y…: " + PEND + "]"` por
  conclusiones breves y coherentes con `06_conclusiones.md`.

```bash
python docs/tesis_final/generar_ppt.py
```

Revisar el PDF que se genera junto al PPT (`entregas/version_final/Fretel_Calderon_Milagros_exposicion.pdf`).

## Paso 6. Actualizar los Excel

En `docs/tesis_final/generar_excels.py`, hoja «Cronograma»: cambiar `"[Por registrar]"` por `"Terminado"` en las
filas de uso de la plataforma y post-test (la exposición queda pendiente). En la hoja «Pendientes», quitar lo que
ya se hizo. Luego:

```bash
python docs/tesis_final/generar_excels.py
```

## Paso 7. Guion de la exposición

Crear `docs/tesis_final/guion_exposicion.md` con: lo que se dice en cada una de las 18 diapositivas (las notas
del orador del PPT sirven de base), una duración total de unos 15 minutos, y unas 15 preguntas probables del jurado
con respuestas breves basadas solo en la tesis (por ejemplo: por qué un diseño pre-experimental, por qué una sola
experta, por qué Y3 tiene alfa bajo, por qué la plataforma no reemplaza al nutricionista, qué es F(x), por qué el
optimizador no garantiza el costo mínimo exacto, por qué dos semanas).

## Paso 8. Revisar la coherencia y subir

1. Las mismas cifras deben aparecer iguales en: Resumen, Abstract, Capítulo V, Conclusiones, PPT y Excel.
2. Confirmar que ningún CSV de `datos/estudio/privado/` quedó en el commit: `git status` no debe listar nada de
   esa carpeta.
3. Subir:

```bash
git add docs/tesis_final completar_tesis.md entregas/version_final
git commit -m "Resultados del post-test: Capítulo V, conclusiones, resumen, PPT y Excel finales"
git push origin main
```

4. Avisar a la autora que descargue de GitHub `entregas/version_final/` (Word, PDF, PPT y los dos Excel) y le pase
   Turnitin.

## Mapa de archivos

| Qué | Dónde |
|---|---|
| Fuentes de la tesis | `docs/tesis_final/00_preliminares.md` a `08_anexos.md` |
| Referencias nuevas (APA) | `docs/tesis_final/referencias_nuevas.md` (solo se incluyen si se citan) |
| Generadores | `construir.py` (Word y PDF), `generar_ppt.py`, `generar_excels.py`, `figuras.py` (no hace falta) |
| Análisis | `datos/analisis/habitos_pre_post.py` |
| Datos privados | `datos/estudio/privado/` (`pretest.csv`, `postest.csv`, `exportacion.csv`) |
| Salidas | `entregas/version_final/` |
| Guía general de la autora | `completar_tesis.md` |
