# Estudio de hábitos alimentarios: protocolo del pre-test y del post-test

**Diseño:** pre-experimental con pre-test y post-test en un solo grupo. **Intervención:** dos semanas de uso de la
plataforma (https://planalimentario.duckdns.org). **Muestra objetivo:** 40 estudiantes inscritos para que lleguen al
menos 34 al post-test (34 = t para muestras relacionadas, efecto medio dz = 0,5, α = 0,05, potencia 0,80).

| Momento | Fecha | Qué se hace |
|---|---|---|
| Juicio de expertos | 24–25/11 | 3 a 5 expertos califican los 16 ítems y firman la constancia (`docs/estudio_habitos/validacion_expertos.docx`, o en digital `datos/estudio/plantillas/excel/ficha_validacion_expertos.xlsx`); la V de Aiken se calcula en `consolidado_v_aiken.xlsx` |
| **Pre-test** | **Jueves 26/11** | Consentimiento, cuestionario, instalación de la app y primer plan |
| Uso | 27/11 – 9/12 | Plan semanal, registro de comidas, recordatorios (sin sesiones presenciales) |
| **Post-test** | **Jueves 10/12** | Mismo cuestionario + escala SUS |

## 1. Convocatoria (para enviar hoy)

> Hola, soy Milagros Fretel, estudiante de Ingeniería de Sistemas de la UNI. Busco voluntarios para probar una
> plataforma web gratuita que arma tu menú semanal con comida peruana, dentro de tu presupuesto y con precios reales
> de los mercados de Lima. Es para mi tesis.
>
> **Qué implica:** una sesión de 25 minutos el **jueves 26/11** (responder un cuestionario e instalar la app), usar la
> app dos semanas y responder otro cuestionario el **jueves 10/12**. No hay mediciones corporales ni costo.
>
> **Requisitos:** ser estudiante, tener 18 años o más y un celular con internet.
> Escríbeme para reservar tu lugar.

## 2. Criterios

- **Inclusión:** estudiante de la FIIS-UNI, 18 años o más, celular con internet (datos móviles o wifi), acepta el
  consentimiento.
- **Exclusión:** embarazo o lactancia; enfermedad que exige dieta indicada por un profesional; seguir otra dieta o
  programa; riesgo en el cribado SCOFF (la app lo aplica al registrarse y no genera el plan).

## 3. Guion de la sesión del pre-test (25 minutos)

1. **Presentación (3 min):** objetivo del estudio, que es voluntario, que no afecta notas y que pueden retirarse.
2. **Registro en la app (7 min):** abrir el enlace **con datos móviles** (algunas redes bloquean los dominios
   «duckdns»), crear la cuenta, leer y aceptar el consentimiento 2.0, responder el cribado y completar «Mis datos».
3. **Código (1 min):** cada participante anota el código que aparece en «Mis datos» (P0001, P0002…). Es el único
   identificador que se usa en el análisis.
4. **Cuestionario pre-test (8 min):** formulario en línea con el código, edad, sexo y los 16 ítems de la sección 4.
   Responderlo **antes** de mirar el plan, para que la línea de base no esté influida por la app.
5. **Primer plan (4 min):** generar el plan, activar los recordatorios en «Rutina» e instalar la app en la pantalla
   de inicio (Android: menú ⋮ → «Instalar aplicación»; iPhone: Compartir → «Agregar a inicio»).
6. **Cierre (2 min):** recordar la fecha del post-test (jueves 10/12) y dejar un contacto para dudas.

**Registro de la sesión:** fecha, hora, lugar, número de asistentes, número de cuentas creadas e incidencias.
Guardar la lista de asistencia (nombres) **fuera del repositorio**, separada de los códigos.

## 4. Cuestionario de hábitos alimentarios (pre-test y post-test)

**Instrucción:** indique con qué frecuencia realizó cada conducta **durante las últimas dos semanas**.
Escala: 1 = Nunca; 2 = Rara vez (una vez por semana o menos); 3 = A veces (dos o tres veces por semana);
4 = Frecuentemente (cuatro a seis veces por semana); 5 = Siempre (todos los días).

**Y1. Consumo de alimentos recomendados (ítems 1 a 6)**

1. Incluyo verduras (crudas o cocidas) en el almuerzo y en la cena.
2. Como fruta entera (no en jugo).
3. Consumo menestras, como frejol, lentejas, garbanzos o pallares.
4. Como pescado, fresco o en conserva, en el almuerzo o en la cena.
5. Elijo cereales integrales (avena, quinua, arroz integral) o tubérculos (papa, camote, yuca) en lugar de pan blanco, fideos o galletas.
6. Tomo de 6 a 8 vasos de agua natural al día.

**Y2. Moderación de alimentos no recomendados (ítems 7 a 12; se califican al revés: 6 − respuesta)**

7. Tomo gaseosas, jugos envasados u otras bebidas azucaradas.
8. Consumo alimentos o bebidas envasados que llevan octógonos de advertencia, como «Alto en azúcar», «Alto en sodio» o «Alto en grasas saturadas».
9. Consumo golosinas, galletas dulces o snacks salados de bolsa (por ejemplo, papitas fritas o chizitos).
10. Consumo alimentos fritos, como pollo broaster, salchipapas o papas fritas.
11. Agrego azúcar a mis bebidas, como café, té, infusiones o jugos.
12. Agrego sal a la comida ya servida.

**Y3. Prácticas de alimentación (ítems 13 a 16)**

13. Tomo desayuno, aunque la hora varíe según mis clases.
14. Hago mis comidas principales (desayuno, almuerzo y cena) a horas parecidas cada día, con una diferencia de una hora como máximo.
15. Sirvo mis platos como en la imagen: la mitad de verduras, un cuarto de cereales o tubérculos y un cuarto de carnes, huevos o menestras.
16. Como preparaciones caseras hechas con ingredientes frescos (preparadas por mí, por mi familia o en un menú casero).

El ítem 15 se acompaña de la imagen del plato saludable (`docs/tesis_final/img/plato_saludable.png`).

**Versión 2 (25/11/2026):** los ítems 1, 5, 6, 9, 10, 13, 14, 15 y 16 se reformularon según las observaciones de la experta (V de Aiken < 0,80 en algún criterio); los ítems 2, 3, 4, 7, 8, 11 y 12 se mantienen.

**Puntaje por dimensión (0 a 100):** (suma de los ítems de la dimensión − n.º de ítems) ÷ (4 × n.º de ítems) × 100.
Los ítems 7 a 12 se recodifican antes como 6 − respuesta.

**Post-test:** además, la escala SUS de 10 ítems (Anexo 4.5 de la tesis).

## 5. Validez y confiabilidad (reales, no supuestas)

- **Juicio de expertos:** 3 a 5 expertos (nutricionistas o docentes) llenan la ficha Excel; se calcula la V de Aiken
  por ítem y se conserva el ítem si V ≥ 0,80 (Escurra, 1988), el mismo criterio de la tesis. Con 5 expertos el
  coeficiente es más estable que con 3. Guardar las fichas firmadas.
- **Confiabilidad:** alfa de Cronbach por dimensión con las respuestas del pre-test.
- **Base de datos:** las respuestas del formulario se copian en una copia de `datos/estudio/plantillas/excel/respuestas_pre_post.xlsx` guardada en `datos/estudio/privado/` (no se sube al repositorio). La hoja calcula Y1, Y2, Y3, el alfa por dimensión, la t para muestras relacionadas y el SUS.
- Si un ítem se reformula por los expertos, se usa la versión reformulada en el pre-test y en el post-test.
