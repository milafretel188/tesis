# Completar la tesis

Guía de lo que falta para cerrar la tesis, en orden. Cada paso dice quién lo hace.

La tesis no se edita a mano en Word: sus fuentes están en `docs/tesis_final/` y el Word se genera con
`python docs/tesis_final/construir.py`. Todo lo que cambie en la tesis se le pasa a Claude para que lo aplique
en las fuentes y regenere el Word y el PDF.

## 1. Lo que hace la autora antes del post-test

- [x] **1.1 Constancia de la experta.** Escanear o fotografiar la constancia firmada por Alicia Olga Calderon
      Paulino y pasársela a Claude (va en el Anexo 4.2).
- [x] **1.2 Formulario del post-test.** Duplicar el formulario del pre-test sin cambiar las 16 preguntas de
      hábitos y agregar:
  - Sección «Datos», después del código: edad (número), sexo (Mujer / Hombre) y gasto diario aproximado en
    alimentación (S/, número).
  - Sección final «Tu opinión sobre la plataforma»: cuadrícula con columnas 1 = Totalmente en desacuerdo a
    5 = Totalmente de acuerdo y las 10 preguntas SUS del Anexo 4.4 de la tesis.
- [x] **1.3 Cuenta de investigadora.** Es la única que ve los datos del estudio y su exportación (la cuenta de
      administradora no los ve). Crearla con otro correo (por ejemplo, `tucorreo+investigacion@gmail.com`) y una
      contraseña propia:
      `ssh -t tesis-vps "cd /opt/tesis/app/backend && runuser -u tesis -- .venv/bin/python -m app.cli crear-usuario CORREO investigador"`
- [x] **1.4 Uso de la plataforma.** Recordar a los participantes que usen la plataforma (plan, compras,
      recordatorios y registro de comidas) hasta el día anterior al post-test.

## 2. Lo que hace la autora el día del post-test

- [x] **2.1 Aplicar el post-test** a los 40 participantes. Cada uno escribe el mismo código del pre-test (el que
      ve en «Mis datos» de la plataforma, de P0002 a P0041).
- [x] **2.2 Descargar las respuestas** del post-test en CSV desde Google Forms.
- [x] **2.3 Descargar la exportación del panel:** ingresar a la plataforma con la cuenta de investigadora y
      usar «Descargar datos anonimizados (CSV)».
- [x] **2.4 Pasarle a Claude los dos CSV** (2.2 y 2.3).

### Qué se ve en la exportación del panel (paso 2.3)

Al ingresar con la cuenta de investigadora, el menú muestra el panel «Datos del estudio» con:

- Un resumen: cuántos participantes tienen plan, cuántos planes se generaron y hasta qué semana llegan.
- Cinco tarjetas: X1.1 Planes que cumplen los requerimientos, X2.1 Planes dentro del presupuesto, Costo diario
  promedio de los planes, X3.1 Adherencia al plan y Activos en la semana 2 (final).
- El botón **«Descargar datos anonimizados (CSV)»**, que baja un archivo llamado `datos_estudio_AAAA-MM-DD.csv`
  (se abre con Excel).

El archivo tiene **una fila por participante y por semana** (con 40 participantes y dos semanas, unas 80 filas) y
estas columnas, sin nombres, correos ni pesos:

| Columna | Qué significa |
|---|---|
| `codigo` | Código del participante (P0002 a P0041), el mismo del formulario |
| `semana`, `desde`, `hasta` | Número de semana de uso (1 o 2) y sus fechas |
| `planes_generados` | Planes semanales que generó en esa semana |
| `planes_cumplen_energia_macros` | De esos planes, cuántos cumplen la energía y los macronutrientes (base de X1.1) |
| `planes_dentro_presupuesto` | Cuántos no superan su presupuesto diario (base de X2.1) |
| `costo_diario_promedio` | Costo diario promedio de sus planes, en soles |
| `comidas_planificadas`, `comidas_cumplidas` | Comidas del plan y comidas que marcó como cumplidas (base de X3.1) |
| `adherencia` | Comidas cumplidas ÷ comidas planificadas de esa semana |
| `activo` | 1 si registró al menos una comida en esa semana; 0 si no |
| `plan_simplificado`, `cambios_de_plato`, `alertas_perdida_rapida` | Datos complementarios de uso |

Si un participante no generó ningún plan, no aparece en el archivo. No hay que editar nada: se le pasa a Claude
tal como se descargó.

## 3. Lo que hace Claude cuando recibe los dos CSV

Si este paso lo hace otra IA, basta con que lea `INSTRUCCIONES_IA_CIERRE.md` (instrucciones exactas de carpetas,
archivos y comandos) y reciba los dos CSV.

- [x] **3.1 Guardar los datos** en `datos/estudio/privado/` como `postest.csv` y `exportacion.csv` (carpeta que
      no se sube a GitHub).
- [x] **3.2 Calcular los resultados** con `python datos/analisis/habitos_pre_post.py`: participantes emparejados,
      puntajes Y1, Y2 e Y3 antes y después, normalidad (Shapiro-Wilk), prueba t o Wilcoxon, tamaño del efecto dz,
      edad, sexo y gasto, puntaje SUS, indicadores X1.1, X2.1 y X3.1, y correlación de Spearman para F(x).
- [x] **3.3 Completar el Capítulo V:** participantes (5.1.1), Tablas 12 a 16, decisión de cada hipótesis y de la
      hipótesis general, relación F(x), interpretación (5.3.1), comparación con los antecedentes (5.3.2) e
      implicaciones (5.3.3).
- [x] **3.4 Completar las conclusiones 1 a 4** y los resultados en el resumen y el abstract.
- [x] **3.5 Actualizar el Capítulo III** si cambian la muestra final o la confiabilidad con el post-test.
- [x] **3.6 Insertar la constancia de la experta** en el Anexo 4.2 (si ya la tiene).
- [x] **3.7 Revisar que no quede ningún pendiente en gris** y regenerar el Word y el PDF finales
      (`entregas/version_final/`).
- [x] **3.8 Completar el PPT** con los resultados (`docs/tesis_final/generar_ppt.py`) y regenerarlo.
- [x] **3.9 Actualizar el Excel del portafolio** (cronograma, entregables y pendientes).
- [x] **3.10 Revisar la coherencia** de todo el documento: mismas cifras en el resumen, el Capítulo V, las
      conclusiones, el PPT y los Excel.
- [x] **3.11 Preparar el guion de la exposición** y las preguntas probables del jurado con sus respuestas.
- [x] **3.12 Subir todo a GitHub** y avisar a la autora qué descargar.

## 4. Lo que hace la autora para la entrega

- [ ] **4.1 Descargar la versión final** desde GitHub: tesis en Word y PDF, PPT y los dos Excel
      (`entregas/version_final/`).
- [ ] **4.2 Turnitin:** similitud de 12 % como máximo e IA de 0 % a 19 %. Si algo sale alto, reescribir con
      palabras propias las partes marcadas y pasarle a Claude el texto nuevo para regenerar el Word.
- [ ] **4.3 Carpeta del Drive** `Apellidos_Nombres` con:
  - Carpeta de la tesis: Word y PDF finales, PPT y código (`entregas/Fretel_Calderon_Milagros_codigo.zip`).
  - Portafolio digital: Excel del portafolio, Excel de tratamiento de variables y PDF de los antecedentes
    (`entregas/antecedentes_pdf/`).
  - Control de versiones: versiones anteriores (`Apellidos_Nombre_Version Nro.`), versión final
    (`Apellidos_Nombre_versionFinal`) y reportes de Turnitin.
- [ ] **4.4 Accesos del profesor:** enviarle el enlace https://planalimentario.duckdns.org y la contraseña de su
      cuenta de administrador (cursouni2023@gmail.com).
- [ ] **4.5 Impresos:** hoja de Turnitin, rúbricas, acta y sobre manila.
- [ ] **4.6 Exposición:** ensayar con el PPT y el guion, y exponer.

## Archivos de referencia

| Qué | Dónde |
|---|---|
| Fuentes de la tesis (capítulos) | `docs/tesis_final/*.md` |
| Generar Word y PDF | `python docs/tesis_final/construir.py` |
| Generar PPT | `python docs/tesis_final/generar_ppt.py` |
| Generar Excel de variables y portafolio | `python docs/tesis_final/generar_excels.py` |
| Análisis pre/post | `python datos/analisis/habitos_pre_post.py` |
| Datos de participantes (privados) | `datos/estudio/privado/` |
| Instrumento y validación | `docs/estudio_habitos/` |
| Código para el profesor | `entregas/Fretel_Calderon_Milagros_codigo.zip` y `ENTREGA_CODIGO.md` |
