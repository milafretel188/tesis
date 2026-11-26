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

Los hábitos alimentarios de los estudiantes universitarios suelen alejarse de las recomendaciones: consumen pocas verduras, frutas y menestras, recurren con frecuencia a bebidas azucaradas y comida rápida, y omiten comidas por sus horarios y su presupuesto. Esta investigación desarrolló una plataforma web que planifica los menús de la semana al menor costo, con los precios que el Sistema de Abastecimiento y Precios (SISAP) del Ministerio de Desarrollo Agrario y Riego publica para los mercados de Lima, y que acompaña al estudiante con recordatorios, registro de comidas y metas graduales. La plataforma se construyó con la metodología Scrum Solo y su motor resuelve un modelo de programación lineal entera que cumple los requerimientos de energía y nutrientes dentro del presupuesto del usuario. Con precios reales de 2023, el plan optimizado costó en promedio S/ 10,05 diarios, 30,5 % menos que un plan válido elaborado sin considerar los precios, y cumplió los requerimientos en las 52 semanas evaluadas. El efecto sobre los hábitos se evaluó con un diseño pre-experimental de pre-test y post-test en un grupo de 40 estudiantes de la Facultad de Ingeniería Industrial y de Sistemas de la UNI, que usaron la plataforma durante dos semanas. En los 40 participantes emparejados, las tres dimensiones mejoraron de forma significativa según la prueba *t* para muestras relacionadas: el consumo de alimentos recomendados pasó de 39,2 a 57,1 puntos (+17,9; *t*(39) = 8,708; *p* < 0,001; *d*~z~ = 1,38), la moderación de alimentos no recomendados subió de 37,0 a 56,4 (+19,4; *t*(39) = 9,036; *p* < 0,001; *d*~z~ = 1,43) y las prácticas de alimentación aumentaron de 44,7 a 66,4 (+21,7; *t*(39) = 10,466; *p* < 0,001; *d*~z~ = 1,65). Todos los planes generados durante la intervención cumplieron los requerimientos y el presupuesto (costo diario medio de S/ 13,15), la adherencia media fue de 64,6 % —correlacionada positivamente con el cambio de hábitos (*rho* = 0,620; *p* < 0,001)— y la usabilidad alcanzó 83,1 puntos en la escala SUS.

**Palabras clave:** hábitos alimentarios, planificación de menús, programación lineal, precios de alimentos, estudiantes universitarios.

# Abstract

University students' eating habits often fall short of dietary recommendations: they eat few vegetables, fruits and legumes, frequently consume sugary drinks and fast food, and skip meals because of their schedules and budgets. This research developed a web platform that plans weekly menus at the lowest cost, using the prices published for Lima's markets by the Supply and Price System (SISAP) of Peru's Ministry of Agrarian Development and Irrigation, and that supports students with reminders, meal logging and gradual goals. The platform was built with the Scrum Solo methodology, and its engine solves an integer linear programming model that meets energy and nutrient requirements within the user's budget. With real 2023 prices, the optimized plan cost an average of S/ 10.05 per day, 30.5% less than a valid plan built without considering prices, and met the requirements in all 52 weeks evaluated. The effect on eating habits was assessed with a pre-experimental pretest-posttest design in a group of 40 students from the Faculty of Industrial and Systems Engineering of the National University of Engineering, who used the platform for two weeks. Across the 40 paired participants, all three dimensions improved significantly on paired *t*-tests: recommended food consumption rose from 39.2 to 57.1 (+17.9; *t*(39) = 8.708; *p* < 0.001; *d*~z~ = 1.38), moderation of non-recommended foods increased from 37.0 to 56.4 (+19.4; *t*(39) = 9.036; *p* < 0.001; *d*~z~ = 1.43), and eating practices rose from 44.7 to 66.4 (+21.7; *t*(39) = 10.466; *p* < 0.001; *d*~z~ = 1.65). All plans generated during the intervention met nutritional requirements and user budgets (mean daily cost of S/ 13.15), mean adherence was 64.6%—positively correlated with habit improvement (*rho* = 0.620; *p* < 0.001)—and usability reached 83.1 on the SUS scale.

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
