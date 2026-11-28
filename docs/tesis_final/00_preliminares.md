---
lang: es-PE
---

::: {custom-style="Portada"}
**UNIVERSIDAD NACIONAL DE INGENIERÍA**

**FACULTAD DE INGENIERÍA INDUSTRIAL Y DE SISTEMAS**

![](img/logo_uni.png){width=4.2cm}

TESIS

**Plataforma web de planificación de menús con optimización de costos para mejorar los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026**

Para obtener el grado de bachiller en Ingeniería de Sistemas

Elaborado por

Milagros Valeria Fretel Calderon

ORCID: https://orcid.org/0009-0005-9181-1312

Asesor

Juan Carlos Sotelo Villena

ORCID: https://orcid.org/0000-0003-1449-6505

LIMA – PERÚ

2026
:::

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

| **Citar/How to cite** | Fretel Calderon [1] |
|:------------------------------|:--------------------------------------------------------------------|
| **Referencia/Reference** | [1] M. V. Fretel Calderon, «Plataforma web de planificación de menús con optimización de costos para mejorar los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026» [Tesis de pregrado]. Lima (Perú): Universidad Nacional de Ingeniería, 2026. |
| **Estilo/Style:** | IEEE (2020) |

| **Citar/How to cite** | (Fretel Calderon, 2026) |
|:------------------------------|:--------------------------------------------------------------------|
| **Referencia/Reference** | Fretel Calderon, M. V. (2026). *Plataforma web de planificación de menús con optimización de costos para mejorar los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026* [Tesis de pregrado, Universidad Nacional de Ingeniería]. Repositorio institucional Cybertesis UNI. |
| **Estilo/Style:** | APA (7.ª ed.) |

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

::: {custom-style="Derecha"}
***Dedicatoria***

A mis padres, Eva y Alcides, por su amor incondicional, por enseñarme a nunca rendirme y por ser mi mayor ejemplo de esfuerzo y perseverancia, y a quienes estuvieron a mi lado, creyeron en mí y me brindaron su cariño y compañía durante este proceso.
:::

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

::: {custom-style="Derecha"}
***Agradecimientos***

En primer lugar, agradezco a Dios por brindarme la fortaleza, la sabiduría y la oportunidad de alcanzar esta importante etapa de mi vida.

A mis padres, por su esfuerzo, sacrificio y constante respaldo a lo largo de mi formación académica.

A la Universidad Nacional de Ingeniería, especialmente a la Facultad de Ingeniería Industrial y de Sistemas, por brindarme los conocimientos, las herramientas y las oportunidades necesarias para mi desarrollo personal y profesional.

A mis docentes, por compartir sus conocimientos y experiencias, y por contribuir significativamente a mi formación como profesional.

Finalmente, a todas aquellas personas que, de manera directa o indirecta, contribuyeron a la realización de este trabajo de investigación.
:::

# Resumen

La alimentación de los estudiantes universitarios suele apartarse de las recomendaciones nutricionales. Con horarios cambiantes y un presupuesto ajustado, es común que consuman pocas verduras, frutas o menestras, acudan con frecuencia a bebidas azucaradas y comida rápida, y omitan comidas del día. Para atender este problema, se desarrolló una plataforma web bajo la metodología Scrum Solo que elabora menús semanales al menor costo posible a partir de los precios publicados por el Sistema de Abastecimiento y Precios (SISAP) del Ministerio de Desarrollo Agrario y Riego para los mercados de Lima. Su motor resuelve un modelo de programación lineal entera que cubre los requerimientos de energía y nutrientes sin exceder el presupuesto del usuario, e incluye recordatorios, registro de comidas y metas graduales para facilitar la continuidad. Al evaluar el optimizador con precios reales de 2023, el menú costó S/ 10,05 diarios en promedio, 30,5 % menos que un plan válido armado sin considerar los precios, y cumplió las metas nutricionales en las 52 semanas analizadas. El efecto sobre los hábitos alimentarios se midió mediante un diseño pre-experimental con pre-test y post-test en 40 estudiantes de la Facultad de Ingeniería Industrial y de Sistemas de la UNI durante dos semanas. En los 40 participantes emparejados, la prueba *t* para muestras relacionadas registró mejoras significativas en las tres dimensiones. El consumo de alimentos recomendados pasó de 39,2 a 57,1 puntos (+17,9; *t*(39) = 8,708; *p* < 0,001; *d*~z~ = 1,38) y la moderación de alimentos no recomendados subió de 37,0 a 56,4 (+19,4; *t*(39) = 9,036; *p* < 0,001; *d*~z~ = 1,43). Las prácticas de alimentación aumentaron de 44,7 a 66,4 (+21,7; *t*(39) = 10,466; *p* < 0,001; *d*~z~ = 1,65). Todos los planes generados durante la intervención cumplieron los requerimientos y el presupuesto, con un costo diario medio de S/ 13,15. La adherencia promedio llegó a 64,6 %, con una correlación positiva respecto al cambio en los hábitos (*rho* = 0,620; *p* < 0,001), y la usabilidad obtuvo 83,1 puntos en la escala SUS.

**Palabras clave:** hábitos alimentarios, planificación de menús, programación lineal, precios de alimentos, estudiantes universitarios.

# Abstract

University students rarely meet dietary recommendations. Between changing class schedules and tight budgets, many eat too few vegetables, fruits, and legumes, turn often to sugary drinks and fast food, and skip meals. To address this, a web platform was built using the Scrum Solo methodology to generate weekly menus at the lowest possible cost from market prices published for Lima by the Supply and Price System (SISAP) of Peru's Ministry of Agrarian Development and Irrigation. Its engine solves an integer linear programming model that satisfies energy and nutrient requirements within each user's budget, paired with reminders, meal logging, and gradual goals to support follow-through. Tested against real 2023 prices, the optimized menu averaged S/ 10.05 per day, 30.5% less than a nutritionally valid plan generated without price data, and met all requirements across the 52 weeks evaluated. The effect on eating habits was measured through a two-week pre-experimental pretest-posttest study with 40 students from the Faculty of Industrial and Systems Engineering at the National University of Engineering. Across the 40 paired participants, paired *t*-tests showed significant gains in all three dimensions. Recommended food consumption rose from 39.2 to 57.1 (+17.9; *t*(39) = 8.708; *p* < 0.001; *d*~z~ = 1.38), and moderation of non-recommended foods increased from 37.0 to 56.4 (+19.4; *t*(39) = 9.036; *p* < 0.001; *d*~z~ = 1.43). Eating practices moved from 44.7 to 66.4 (+21.7; *t*(39) = 10.466; *p* < 0.001; *d*~z~ = 1.65). Every plan generated during the intervention met both nutritional targets and user budgets, at a mean daily cost of S/ 13.15. Mean adherence reached 64.6% and correlated positively with habit change (*rho* = 0.620; *p* < 0.001), while usability averaged 83.1 on the SUS scale.

**Keywords:** eating habits, menu planning, linear programming, food prices, university students.

```{=openxml}
<w:p><w:pPr><w:pageBreakBefore/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:b/></w:rPr><w:t>Tabla de Contenido</w:t></w:r></w:p>
<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \o "1-3" \h \z \u </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>Clic derecho y «Actualizar campo» para generar la tabla de contenido.</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>
<w:p><w:pPr><w:pageBreakBefore/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:b/></w:rPr><w:t>Lista de Tablas</w:t></w:r></w:p>
<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \h \z \c "Tabla" </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>Clic derecho y «Actualizar campo» para generar la lista de tablas.</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>
<w:p><w:pPr><w:pageBreakBefore/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:b/></w:rPr><w:t>Lista de Figuras</w:t></w:r></w:p>
<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \h \z \c "Figura" </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>Clic derecho y «Actualizar campo» para generar la lista de figuras.</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>
<w:p><w:pPr><w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1418" w:right="1418" w:bottom="1418" w:left="1701" w:header="709" w:footer="709" w:gutter="0"/><w:pgNumType w:fmt="lowerRoman" w:start="1"/><w:titlePg/></w:sectPr></w:pPr></w:p>
```
