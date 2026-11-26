"""Genera el PDF completo de estudio y sustentación:
  - Mapa de tiempos (máx. 15 min; ~13–14 min reales)
  - Parte 1: Speech diapositiva por diapositiva (LO QUE DICES + explicación profunda PARA QUE DOMINES)
  - Parte 2: Banco de 20 preguntas probables del jurado
  - Parte 3: Glosario completo de todas las siglas y guía del panorama completo de la tesis

    python docs/tesis_final/generar_speech_pdf.py

Salida: entregas/version_final/Fretel_Calderon_Milagros_speech_exposicion.pdf
"""
import html
import subprocess
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
SALIDA_PDF = RAIZ / "entregas" / "version_final" / "Fretel_Calderon_Milagros_speech_exposicion.pdf"
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

DIAPOSITIVAS = [
    (
        1, "Portada", "0:00 – 0:25", "25 s",
        "Buenos días, señores miembros del jurado y estimado asesor. Soy Milagros Valeria Fretel Calderon, de la Facultad de Ingeniería Industrial y de Sistemas de la UNI, y presento mi tesis titulada «Plataforma web de planificación de menús con optimización de costos para mejorar los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026». En una frase, este trabajo construye y evalúa una plataforma web que genera menús semanales al menor costo posible usando precios reales de los mercados de Lima, y acompaña al estudiante día a día para mejorar sus hábitos.",
        "El título sigue la regla estricta del asesor: Variable Independiente (la solución que propones: «plataforma web de planificación de menús con optimización de costos») + verbo de impacto («para mejorar») + Variable Dependiente (el problema que mides: «hábitos alimentarios») + población («estudiantes de la FIIS-UNI») + año («2026»). Ojo: la tesis es SOLO de alimentación saludable (no incluye ejercicio físico y no busca bajar de peso, por eso el plan no tiene déficit de calorías).",
        None,
    ),
    (
        2, "El problema de investigación", "0:25 – 1:20", "55 s",
        "El problema no es que los estudiantes desconozcan qué es saludable, sino que no logran llevarlo a la práctica. Según la Encuesta Demográfica y de Salud Familiar 2025 del INEI, solo el 9,6 % de los peruanos de 15 años a más consume cinco porciones diarias de frutas y verduras, y en Lima Metropolitana el 67,2 % presenta sobrepeso u obesidad. Además, según la Organización de las Naciones Unidas para la Alimentación y la Agricultura (FAO), el 33,0 % de la población no puede costear una dieta saludable.\n\nEn nuestra facultad, el pre-test a 40 estudiantes confirmó este escenario: las tres dimensiones estuvieron por debajo de 50 sobre 100 —39,2 en alimentos recomendados, 37,0 en moderación de no recomendados y 44,7 en prácticas—. Con horarios cambiantes y presupuesto fijo, cuando falta planificación predomina lo más rápido: snacks con octógonos, gaseosas o comida rápida.",
        "Siglas aquí: ENDES = Encuesta Demográfica y de Salud Familiar (encuesta anual oficial de salud del INEI); INEI = Instituto Nacional de Estadística e Informática; FAO = agencia de la ONU para alimentación y agricultura; FIIS = Facultad de Ingeniería Industrial y de Sistemas. Por qué mostramos los datos del pre-test (39,2 / 37,0 / 44,7) tan temprano: porque prueban con datos propios que el problema nacional también ocurre dentro de nuestra facultad antes de usar la plataforma.",
        None,
    ),
    (
        3, "Causas y efectos del problema", "1:20 – 2:00", "40 s",
        "El árbol de problemas resume estas relaciones. Al centro están los hábitos alimentarios inadecuados en estudiantes de la FIIS. En la base, cinco causas directas: no planificar la semana, presupuesto limitado sin conocer el costo de comer sano, no saber dónde comprar a mejor precio, horarios irregulares y falta de seguimiento adaptado al estudiante. Arriba se reflejan los efectos: bajo consumo de alimentos frescos, exceso de ultraprocesados y mayor riesgo de exceso de peso a futuro.",
        "Cada raíz del árbol justifica un módulo de tu software (nada está puesto por adorno): (1) no planificar → generador semanal de menús (X1); (2) presupuesto y no saber dónde comprar → optimizador con precios del SISAP + lista de compras comparando mercado del barrio vs. mayoristas (X2); (3) horarios y falta de seguimiento → rutina «si–entonces», recordatorios y registro de un toque (X3).",
        None,
    ),
    (
        4, "Secuencia manual vs. plataforma", "2:00 – 2:45", "45 s",
        "Aquí comparamos la secuencia manual frente a la propuesta. Hoy el estudiante decide en el momento, sin plan, sin precios actualizados ni registro, así que nada le muestra si mejora. Con la plataforma, cada semana recibe un menú optimizado con precios vigentes del Sistema de Abastecimiento y Precios (SISAP), una lista de compras con el mercado más conveniente, recordatorios ligados a su rutina y registro de un toque. Si una semana no logra cumplir, el sistema recalibra y simplifica el plan en lugar de empujarlo al abandono.",
        "SISAP = Sistema de Abastecimiento y Precios del Ministerio de Desarrollo Agrario y Riego (MIDAGRI), que publica diariamente precios reales de frutas, verduras, carnes y abarrotes en Lima. La «recalibración semanal» (HU16) es clave: si el usuario cumple ≥ 80 % de sus comidas, sube a la siguiente meta gradual; entre 50 % y 80 %, le pregunta qué le dificultó; si baja de 50 % dos semanas seguidas, simplifica el plan a recetas rápidas (≤ 30 min) y menos platos distintos para evitar que abandone.",
        "¿Qué pasa si un estudiante falla una semana? El sistema no castiga: pregunta qué le dificultó (tiempo, costo, gusto u horario) y, tras dos semanas por debajo de 50 %, simplifica el plan.",
    ),
    (
        5, "Alternativas de solución", "2:45 – 3:30", "45 s",
        "Comparamos cuatro alternativas: consejería presencial, charlas educativas, aplicaciones comerciales como MyFitnessPal, Yazio, Lifesum o Fitia, y nuestra plataforma. La consejería tiene máximo criterio profesional, pero cuesta por consulta y no acompaña entre sesiones; las apps comerciales sí acompañan, pero ninguna usa precios de Lima ni ajusta el menú al presupuesto.\n\nRecalco que la plataforma no reemplaza al nutricionista: se apoya en las guías alimentarias del Ministerio de Salud y las Tablas peruanas del Instituto Nacional de Salud, cubre el gasto energético sin déficit y aplica un cribado inicial que deriva a un profesional a quien presente riesgo clínico.",
        "MINSA = Ministerio de Salud (Guías alimentarias para la población peruana, 2019). INS = Instituto Nacional de Salud (Tablas peruanas de composición de alimentos, 2017, de donde salen las calorías y macronutrientes de los 49 alimentos del catálogo). El cribado inicial incluye el cuestionario SCOFF (5 preguntas sobre riesgo de trastornos alimentarios; si responde «Sí» a 2 o más, la app bloquea el plan) + 5 condiciones médicas excluyentes (embarazo/lactancia, enfermedad con dieta terapéutica, medicamentos/cirugía para bajar de peso, marcapasos u otro programa).",
        None,
    ),
    (
        6, "Problema, objetivo e hipótesis", "3:30 – 4:10", "40 s",
        "El problema general pregunta de qué manera la plataforma web de planificación de menús con optimización de costos mejora los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026. El objetivo general busca determinarlo y la hipótesis general plantea que los mejora significativamente. Los tres problemas, objetivos e hipótesis específicos desagregan el estudio en las tres dimensiones de Y: Y1 consumo de alimentos recomendados, Y2 moderación de no recomendados e Y3 prácticas de alimentación.",
        "En metodología de tesis (matriz de consistencia), problema, objetivo e hipótesis deben usar exactamente las mismas palabras y variables. Además fijamos una regla exigente para aceptar la hipótesis general: no basta que suba el promedio total; tiene que rechazarse la hipótesis nula (H₀) con mejora positiva y significativa (p < 0,05) en las TRES dimensiones (Y1, Y2 e Y3).",
        None,
    ),
    (
        7, "Variables y operacionalización", "4:10 – 4:50", "40 s",
        "Operacionalizamos la tesis como un sistema Y igual a F de X. Las entradas X son los componentes de la plataforma medidos automáticamente con su registro: X1.1 cumplimiento nutricional de los planes, X2.1 respeto al presupuesto y X3.1 adherencia al plan. La salida Y son los hábitos alimentarios medidos de 0 a 100 en Y1.1, Y2.1 e Y3.1. Y F(x) expresa el procesamiento: la relación entre la adherencia real (X3.1) y el cambio obtenido en cada dimensión (Delta Y), evaluada con la correlación de Spearman.",
        "Por qué Y = F(X): fue una observación directa del profesor para estructurar la tesis con enfoque de sistemas. X = lo que hace/registra el sistema (CSV del panel de investigadora); Y = lo que cambia en el estudiante (cuestionario de 16 ítems en escala 1–5 llevado a 0–100, volteando Y2 con «6 − respuesta» para que siempre mayor puntaje = mejor hábito); F(x) = prueba con Spearman si quienes cumplieron más comidas en la app fueron quienes más mejoraron (ΔY = Post − Pre).",
        None,
    ),
    (
        8, "Antecedentes investigativos", "4:50 – 5:45", "55 s",
        "De una búsqueda sistemática de 5 841 registros entre 2021 y 2026 organizamos la evidencia en dos líneas. En intervenciones digitales, Zhou et al. (2026) hallaron efectos positivos en el 67 % de 46 estudios en universitarios; Vanwinkelen et al. (2026) mostraron un efecto mayor en adultos jóvenes (d igual a 0,46) y cuando hay recordatorios (0,58 frente a 0,30); y en Lima, Atalaya Benites y Mamani-Urrutia (2026) y Mar Porras y Valdivia Huarac (2024) confirmaron mejoras con aplicaciones móviles. En optimización con precios reales, Germino et al. (2023) y Yoshioka Vargas et al. (2026) demostraron dietas viables a costo mínimo.\n\nLa brecha cubierta es integrar ambas líneas —optimización semanal con precios públicos locales y seguimiento conductual— en universitarios peruanos.",
        "Qué significa la «d» de Vanwinkelen (d = 0,33 / 0,46 / 0,58): es la d de Cohen (tamaño del efecto; 0,2 pequeño, 0,5 mediano, 0,8 grande). También es útil mencionar a Shatwan et al. (2023) si preguntan: en ese estudio una app que solo fijaba metas diarias NO mejoró frutas/verduras en 6 semanas, lo que demuestra que dar un menú concreto + compras + recordatorios es superior a solo dar consejos.",
        None,
    ),
    (
        9, "Metodología de investigación", "5:45 – 6:45", "60 s",
        "La investigación es aplicada, cuantitativa, explicativa y con diseño pre-experimental de pre-test y post-test en un solo grupo. De 1 949 estudiantes de la FIIS registrados por la DIRCE en 2026, el software G*Power calculó un mínimo de 34 participantes para un efecto medio, significancia de 0,05 y potencia de 0,80. Convocamos a 40 estudiantes y los 40 completaron ambas mediciones.\n\nEl cuestionario de 16 ítems fue validado por juicio de una nutricionista del Hospital PNP —con V de Aiken promedio de 0,85 a 1,00 tras reformular 9 ítems— y logró un alfa de Cronbach global de 0,830 en el pre-test y 0,799 en el post-test. Evaluamos la usabilidad con la escala SUS, la normalidad con Shapiro-Wilk, el contraste con t pareada o Wilcoxon y F(x) con Spearman, cumpliendo la Ley 29733 de protección de datos.",
        "Desglose de términos clave: (1) G: O1 → X → O2 significa 1 grupo (G), medición inicial (O1), intervención (X) y medición final (O2). (2) DIRCE = Dirección de Registro Central y Estadística de la UNI. (3) G*Power = programa estándar para calcular tamaño de muestra mínimo. (4) V de Aiken = índice de validez de contenido (0 a 1; ≥ 0,80 aceptable). (5) Alfa de Cronbach = mide si las preguntas de una misma dimensión son coherentes entre sí (≥ 0,70 deseable; Y3 dio 0,588 en pre-test y subió a 0,683 en post-test por tener solo 4 ítems de prácticas distintas). (6) SUS = System Usability Scale (escala de usabilidad de 0 a 100; 68 es el promedio mundial).",
        "¿Por qué una sola experta? Por disponibilidad en la ventana previa al pre-test; se declara honestamente como limitación en las secciones 3.5 y 3.7.",
    ),
    (
        10, "Desarrollo con Scrum Solo", "6:45 – 7:25", "40 s",
        "El software se construyó con Scrum Solo (Pagotto et al., 2016), una adaptación formal para proyectos de una sola desarrolladora con el asesor como orientador. Ejecutamos seis sprints semanales —un sprint 0 de arquitectura y cinco incrementos funcionales—, completando 20 historias de usuario (99 puntos) y 113 pruebas automatizadas en pytest que verifican cálculos nutricionales, costos, optimización y seguridad.",
        "Siglas: HU01–HU20 = Historias de Usuario (requisitos escritos desde el punto de vista del usuario). CI = Integración Continua (GitHub Actions corre las 113 pruebas automáticas en pytest cada vez que se sube código). Por qué Scrum Solo: Scrum tradicional exige un equipo con roles separados (Scrum Master, Product Owner, devs); como la tesis es individual, Pagotto et al. (2016) formalizan Scrum para una sola persona.",
        None,
    ),
    (
        11, "Arquitectura de la plataforma", "7:25 – 8:10", "45 s",
        "La arquitectura es cliente-servidor sin contenedores, pensada para mantenimiento por una sola persona. En el cliente corre una aplicación web progresiva en React y TypeScript instalable en el celular. El servidor corre FastAPI en Python 3.12 con base de datos PostgreSQL local y el optimizador de programación lineal entera en PuLP con el solver CBC, limitado a 2,5 segundos por corrida.\n\nComo el portal SISAP bloquea conexiones desde el extranjero, implementamos un relevo programado desde una computadora en Lima que extrae los precios cada día a las 07:00 y los envía de forma cifrada por SSH con llave al servidor.",
        "Siglas técnicas: PWA = Progressive Web App (web que se instala en Android/iOS como app sin tiendas). API REST = canal HTTP/JSON entre celular y servidor. JWT = JSON Web Token (pase de sesión seguro). PuLP/CBC = librería Python y motor matemático open-source de programación lineal entera (LP). VPS = Servidor Virtual Privado (Ubuntu en Contabo, Alemania). SSH = protocolo cifrado con llave para transferir archivos. ADR-002 / ADR-007 = Registros de Decisión de Arquitectura que documentan por qué no usamos Docker y por qué se creó el relevo desde Lima.",
        None,
    ),
    (
        12, "La plataforma en el celular", "8:10 – 8:50", "40 s",
        "Estas son tres pantallas reales en planalimentario.duckdns.org. A la izquierda, el plan semanal con comidas peruanas, energía y costo diario. Al centro, la lista de compras agrupada que compara el mercado del barrio frente a los mayoristas de Lima según el distrito del usuario. Y a la derecha, la pantalla «Hoy», donde marca cada comida cumplida con un toque y recibe sus recordatorios «si–entonces».",
        "Qué significa «planificación si–entonces» (técnica conductual de Michie et al., 2013): unir una comida a una rutina que el estudiante ya hace cada día (ejemplo: «Si termino mis clases de la mañana, entonces como mi almuerzo del plan»). Eso facilita repetir la conducta hasta volverla hábito. Además, la lista de compras (ADR-003) solo sugiere ir a un mercado mayorista (Santa Anita, Gran Mercado Mayorista o Mercado N.° 2) si el ahorro neto compensa el costo/distancia desde su distrito.",
        None,
    ),
    (
        13, "Resultado técnico de la optimización", "8:50 – 9:40", "50 s",
        "Evaluamos el optimizador en dos niveles. Primero, con los precios minoristas reales de Lima de 2023: cumplió los requerimientos en las 52 de 52 semanas, con un costo diario promedio de S/ 10,05 —30,5 % menos que un plan válido sin considerar precios—.\n\nSegundo, en la operación real con los 40 estudiantes: los 80 planes generados cumplieron al 100 % los requerimientos nutricionales (X1.1) y el presupuesto declarado (X2.1), con un costo diario promedio de S/ 13,15, por debajo del gasto diario mediano reportado de S/ 17,00.",
        "Cómo calcula la app las calorías de cada estudiante: primero estima la TMR (Tasa Metabólica en Reposo) con la fórmula de Mifflin-St Jeor (edad, sexo, peso, talla), la multiplica por el NAF (Nivel de Actividad Física: 1,40 / 1,70 / 2,00) para obtener el GET (Gasto Energético Total), y fija la meta = GET (sin déficit). Por qué en 2023 dio S/ 10,05 y en el estudio S/ 13,15: en 2023 se probó un solo perfil de 2 050 kcal con precios de 2023; en el estudio hubo 20 hombres y 20 mujeres (metas hasta ~3 050 kcal), alergias individuales y precios de noviembre de 2026.",
        None,
    ),
    (
        14, "Resultados: hábitos antes y después", "9:40 – 10:40", "60 s",
        "Aquí vemos los resultados de los 40 participantes emparejados tras dos semanas. Las tres dimensiones subieron con claridad: Y1.1 (alimentos recomendados) pasó de 39,2 a 57,1 puntos (+17,9), liderada por pescado, menestras y verduras; Y2.1 (moderación de no recomendados) subió de 37,0 a 56,4 (+19,4), reduciendo productos con octógonos, snacks y frituras, aunque azúcar y sal cambiaron menos; e Y3.1 (prácticas) pasó de 44,7 a 66,4 (+21,7), destacando el plato saludable y los horarios regulares.\n\nEl puntaje global subió de 39,7 a 59,1 (+19,4). La adherencia media X3.1 fue de 64,6 % —con 90,0 % activos en la segunda semana— y la usabilidad en la escala SUS alcanzó 83,1 puntos sobre 100, superando ampliamente el estándar de 68.",
        "Lectura inteligente de los resultados: (1) Que azúcar en bebidas y sal en mesa cambien menos coincide exactamente con Atalaya Benites y Mamani-Urrutia (2026) en Lima, porque son gestos automáticos más difíciles de cambiar en 2 semanas. (2) Que SUS sea 83,1 es casi idéntico a Garcia et al. (2021) con 83,4. (3) Que 4 estudiantes no registraran comidas en semana 2 (10 % de inactividad) es mucho menor que el 38 % de abandono promedio reportado por Wang et al. (2024).",
        None,
    ),
    (
        15, "Prueba de hipótesis y relación F(x)", "10:40 – 11:45", "65 s",
        "Verificamos la normalidad de las diferencias con Shapiro-Wilk: las tres dimensiones resultaron normales (p = 0,444 en Y1; 0,895 en Y2; y 0,362 en Y3). Aplicamos la prueba t para muestras relacionadas —confirmada también con Wilcoxon, p menor que 0,001—.\n\nEn las tres hipótesis específicas rechazamos la hipótesis nula con diferencias positivas y p menor que 0,001: en HE1, t igual a 8,708 (dz igual a 1,38); en HE2, t igual a 9,036 (dz igual a 1,43); y en HE3, t igual a 10,466 (dz igual a 1,65). Por tanto, se acepta la hipótesis general.\n\nEn F(x), la correlación de Spearman confirmó relación positiva significativa entre adherencia y mejora: rho igual a 0,573 en Y1, 0,423 en Y2, 0,574 en Y3 y 0,620 global (p menor que 0,001). Interpretamos la magnitud con cautela por la falta de grupo control, el autorreporte y las dos semanas.",
        "Significado simple de cada cifra estadística: (1) Shapiro-Wilk W y p ≥ 0,05 = las diferencias tienen forma de campana normal, así que podemos usar la prueba t pareada. (2) t(39) = el 39 son los grados de libertad (n − 1 = 40 − 1); cuanto más grande es t, más lejos está el cambio de ser cero. (3) p < 0,001 = probabilidad menor a 0,1 % de que esta mejora haya ocurrido por pura suerte. (4) dz = tamaño del efecto intragrupo (diferencia media ÷ DE de diferencias); es más grande que el «d» de metaanálisis con grupo control porque se compara a cada persona consigo misma y sin grupo control. (5) rho de Spearman = correlación entre 0 y 1 que confirma que mayor adherencia en la app se asocia con mayor mejora.",
        None,
    ),
    (
        16, "Conclusiones", "11:45 – 12:45", "60 s",
        "En conclusión: primero, la plataforma mejoró significativamente el consumo de alimentos recomendados (+17,9 puntos; t = 8,708; p menor que 0,001). Segundo, mejoró la moderación de alimentos no recomendados (+19,4 puntos; t = 9,036; p menor que 0,001). Tercero, mejoró las prácticas de alimentación (+21,7 puntos; t = 10,466; p menor que 0,001, con la reserva del alfa inicial de 0,588), aceptándose la hipótesis general con una usabilidad SUS de 83,1 y correlación positiva entre adherencia y mejora (rho = 0,620). Y cuarto, la optimización con precios públicos del SISAP demostró ser viable y asequible tanto en 2023 (S/ 10,05 por día; 30,5 % menos) como en el estudio real (S/ 13,15 por día; 100 % de planes válidos).",
        "Regla de oro de sustentación: cada conclusión responde directamente a un objetivo de la Diapositiva 6 con su dato exacto (sin inventar temas nuevos al final).",
        None,
    ),
    (
        17, "Recomendaciones", "12:45 – 13:30", "45 s",
        "Planteamos cuatro recomendaciones concretas: primero, que un nutricionista valide el catálogo y las reglas antes del despliegue masivo; segundo, replicar el estudio con grupo control y al menos diez semanas para verificar la consolidación del hábito; tercero, incorporar precios de comedores universitarios y menús cercanos a la UNI, complementando el autorreporte con registros dietéticos o fotografías; y cuarto, escalar la plataforma a otras facultades y programas de bienestar universitario, explorando la integración de la actividad física.",
        "Cada recomendación cierra una limitación reconocida: sin nutricionista en catálogo → validación profesional; 2 semanas sin control → 10+ semanas con grupo control; solo mercados SISAP → sumar comedores/menús; solo FIIS y alimentación → otras facultades y actividad física.",
        None,
    ),
    (
        18, "Cierre", "13:30 – 13:55", "25 s",
        "La plataforma se encuentra operativa en planalimentario.duckdns.org. Agradezco al jurado y a mi asesor por su tiempo y atención. Quedo atenta a sus preguntas. Muchas gracias.",
        "Tiempo total estimado: ~13 a 14 minutos (siempre ≤ 15 min). Si el jurado pide ver la plataforma en vivo, ten abiertas las credenciales de usuario de prueba y de investigadora.",
        None,
    ),
]

PREGUNTAS = [
    ("A. Metodología y validez", [
        ("1. ¿Por qué un diseño pre-experimental sin grupo control?",
         "El calendario del semestre no permitía reclutar y seguir un grupo control paralelo. Reconocemos esa limitación explícitamente en los Capítulos I, III y V; como respaldo interno, la correlación positiva entre adherencia del sistema (X3.1) y mejora (rho = 0,620; p < 0,001) indica que quienes usaron más la plataforma mejoraron más."),
        ("2. ¿Por qué solo dos semanas si formar un hábito toma ~66 días?",
         "Fue el plazo viable dentro del semestre. Diferenciamos entre cambio inicial en la frecuencia de conductas (observable en 2 semanas) y hábito automatizado (~66 días según Lally et al., 2010), recomendando estudios de ≥ 10 semanas."),
        ("3. ¿Por qué validó el cuestionario con una sola experta?",
         "Por disponibilidad durante la ventana previa al pre-test se contó con una nutricionista del Hospital PNP. En 3.5 y 3.7 aclaramos que con una jueza la V de Aiken expresa su juicio individual (0,85–1,00) y no acuerdo interjueces, aunque permitió reformular 9 de 16 ítems."),
        ("4. ¿Cómo calculó la muestra de 40 estudiantes?",
         "G*Power para t pareada bilateral (dz = 0,5; α = 0,05; potencia 0,80) exigió mínimo 34 participantes. Se convocó a 40 previendo abandonos y los 40 completaron ambas mediciones."),
        ("5. ¿Por qué creó un cuestionario propio en vez de usar ECHAES?",
         "ECHAES (35 ítems, 10 dimensiones) mide factores fuera de nuestro alcance (actividad física, alimentación emocional). Construimos 16 ítems alineados a las guías del MINSA (2019) y a las tres dimensiones que interviene la plataforma."),
    ]),
    ("B. Estadística y resultados", [
        ("6. ¿Por qué Y3 tuvo alfa de Cronbach de 0,588 en el pre-test?",
         "Tiene solo 4 ítems que miden prácticas cotidianas distintas (desayuno, horarios, plato saludable y comida casera). En el post-test subió a 0,683 y el cuestionario completo superó 0,70 en ambas tomas (0,830 y 0,799). Interpretamos Y3 con esa reserva."),
        ("7. ¿Por qué los dz (1,38–1,65) son mayores que los del metaanálisis (0,33–0,58)?",
         "dz es un efecto intragrupo de medidas repetidas (divide por la DE de diferencias, menor que la intersujetos) y sin grupo control el autorreporte a dos semanas puede recoger efecto de novedad y deseabilidad social. Lo discutimos abiertamente en 5.3.1."),
        ("8. ¿Por qué usó t pareada y no Wilcoxon?",
         "Shapiro-Wilk sobre ΔY dio p ≥ 0,05 en las tres dimensiones (0,444; 0,895; 0,362), cumpliendo normalidad. Aun así, verificamos con Wilcoxon y también resultó p < 0,001 en todas."),
        ("9. ¿Qué es F(x) y por qué no tiene una hipótesis aparte?",
         "Es el procesamiento del modelo Y = F(X): mide con Spearman la relación entre adherencia (X3.1) y ΔY (rho = 0,573; 0,423; 0,574; global 0,620). Las hipótesis específicas ya contrastan el cambio en Y1, Y2 e Y3."),
        ("10. ¿Por qué 4 estudiantes no registraron comidas en semana 2 pero sí respondieron el post-test?",
         "Inactividad de registro (10 %, menor al 38 % de Wang et al., 2024) no impide responder la encuesta final. Mantener a los 40 en el análisis es más conservador y evita sesgo de selección."),
        ("11. ¿Cómo interpreta el SUS de 83,1?",
         "Sobre una escala de 0–100 donde 68 es el promedio de referencia (Sauro y Lewis, 2016), 83,1 (DE 7,5) indica usabilidad buena/excelente, comparable a Garcia et al. (2021) con 83,4."),
    ]),
    ("C. Ingeniería, optimización y SISAP", [
        ("12. ¿Cómo funciona el modelo de programación lineal entera?",
         "Variable binaria x[d, t, r, s] en PuLP/CBC (tamaños 0,75–1,5). Minimiza costo semanal sujeto a energía ±10 % (Mifflin-St Jeor × NAF, sin déficit), macros IOM, presupuesto diario, ≥ 5 frutas/verduras, ≤ 2 repeticiones/semana y exclusión de alergias/rechazos."),
        ("13. ¿Por qué el optimizador no garantiza siempre el óptimo exacto?",
         "Para cumplir RNF02 (< 10 s en móvil), CBC usa límite de 2,5 s y brecha gapRel = 1 %. Si es infactible relaja variedad o informa el presupuesto mínimo sin entregar nunca un plan inadecuado."),
        ("14. ¿Por qué extrae precios del SISAP desde una PC en Lima?",
         "El portal SISAP bloquea conexiones TCP fuera del Perú y el VPS está en Alemania. Una tarea diaria a las 07:00 en Lima extrae el CSV con el módulo independiente SISAP/ y lo releva por SSH con llave (ADR-007)."),
        ("15. ¿Por qué no usó Docker ni microservicios?",
         "Según ADR-002, en Scrum Solo un único servicio FastAPI + systemd + nginx + PostgreSQL local reduce complejidad operativa y RAM, manteniendo el desacoplamiento por módulos."),
        ("16. ¿Por qué costó S/ 13,15/día en el estudio vs. S/ 10,05/día en 2023?",
         "En 2023 se evaluó un solo perfil de 2 050 kcal con precios de 2023; en el estudio participaron 20 hombres y 20 mujeres (hasta ~3 050 kcal) con restricciones individuales y precios de noviembre de 2026."),
    ]),
    ("D. Seguridad clínica, ética y demo", [
        ("17. ¿No es riesgoso que un software recomiende menús sin médico?",
         "Es orientación educativa sin déficit calórico basada en MINSA (2019) e INS (2017); bloquea y deriva con cribado SCOFF + 5 condiciones excluyentes, y recomienda validación del catálogo por un nutricionista."),
        ("18. ¿Cómo cumple la Ley N.° 29733 de datos personales?",
         "Hash de contraseñas, cifrado Fernet para datos de salud (peso, alergias, cribado), HTTPS, consentimiento v2.0 informando flujo transfronterizo a Alemania, control de roles y CSV anonimizado solo con códigos P00XX."),
        ("19. ¿Qué papel cumple el Excel de tratamiento de variables?",
         "Documenta de extremo a extremo cómo cada dato crudo (registros del sistema y respuestas 1–5) se transforma en X1.1–X3.1, F(x) e Y1.1–Y3.1, con fórmulas ejecutables de verificación y la matriz de consistencia."),
        ("20. ¿Puede mostrar la plataforma y la exportación del estudio en vivo?",
         "Sí, en https://planalimentario.duckdns.org: con una cuenta de usuario se ven plan, lista de compras y registro de un toque; con la cuenta de investigadora se ve el panel «Datos del estudio» y la descarga directa del CSV anonimizado."),
    ]),
]

GLOSARIO = [
    ("Instituciones y fuentes oficiales", [
        ("UNI / FIIS", "Universidad Nacional de Ingeniería / Facultad de Ingeniería Industrial y de Sistemas."),
        ("DIRCE", "Dirección de Registro Central y Estadística de la UNI (fuente oficial de la población: 1 949 alumnos)."),
        ("INEI / ENDES", "Instituto Nacional de Estadística e Informática / Encuesta Demográfica y de Salud Familiar (edición 2025: 9,6 % frutas y verduras; 67,2 % exceso de peso en Lima)."),
        ("FAO", "Organización de las Naciones Unidas para la Alimentación y la Agricultura (33,0 % no puede costear dieta saludable)."),
        ("MINSA", "Ministerio de Salud del Perú (Guías alimentarias para la población peruana, 2019)."),
        ("INS", "Instituto Nacional de Salud (Tablas peruanas de composición de alimentos, 2017 — calorías y macros de 49 alimentos)."),
        ("MIDAGRI / SISAP", "Ministerio de Desarrollo Agrario y Riego / Sistema de Abastecimiento y Precios (publica precios diarios de mercados de Lima)."),
        ("IOM", "Institute of Medicine (fija los rangos de macronutrientes: 15–25 % proteínas, 20–30 % grasas, 45–60 % carbohidratos)."),
    ]),
    ("Metodología, variables y psicometría", [
        ("VI / VD", "Variable Independiente (la solución aplicada: la plataforma = X) y Variable Dependiente (lo que cambia: los hábitos = Y)."),
        ("X, F(x), Y", "Modelo sistémico: X = entradas/componentes de la app (X1.1, X2.1, X3.1); F(x) = relación uso→mejora (Spearman); Y = resultados en hábitos (Y1.1, Y2.1, Y3.1)."),
        ("ΔY (Delta Y)", "Cambio entre mediciones: puntaje del post-test menos puntaje del pre-test (si > 0, hubo mejora)."),
        ("G: O1 → X → O2", "Notación de diseño pre-experimental: 1 grupo (G), pre-test (O1), intervención (X) y post-test (O2)."),
        ("H₀ / H₁", "Hipótesis nula (no mejora) e hipótesis alterna (sí mejora significativamente). HE = Hipótesis Específica; HG = Hipótesis General."),
        ("SCOFF", "Test clínico breve de 5 preguntas para detectar riesgo de trastornos de la conducta alimentaria (≥ 2 bloquea el plan y deriva)."),
        ("TMR / NAF / GET", "Tasa Metabólica en Reposo (Mifflin-St Jeor) × Nivel de Actividad Física (1,40 / 1,70 / 2,00) = Gasto Energético Total (meta calórica sin déficit)."),
        ("IMC", "Índice de Masa Corporal (peso en kg ÷ talla en metros al cuadrado)."),
        ("SUS", "System Usability Scale: cuestionario internacional de 10 ítems (0–100) sobre facilidad de uso. Referencia = 68; tu plataforma = 83,1."),
        ("V de Aiken", "Índice de validez de contenido por juicio de experto (0 a 1; aceptable ≥ 0,80)."),
        ("Alfa de Cronbach (α)", "Mide consistencia interna del cuestionario (0 a 1; deseable ≥ 0,70). Global: 0,830 pre-test y 0,799 post-test."),
        ("ECHAES", "Escala chilena de hábitos alimentarios en universitarios (35 ítems), citada para justificar por qué diseñaste un cuestionario propio más acotado."),
    ]),
    ("Estadística inferencial", [
        ("n / DE / gl", "Tamaño de muestra (40) / Desviación Estándar (dispersión) / grados de libertad (40 en Shapiro-Wilk; 39 en t pareada)."),
        ("G*Power", "Software estadístico para calcular el tamaño mínimo de muestra (dio 34 para dz = 0,5, α = 0,05 y potencia 0,80)."),
        ("Shapiro-Wilk (W)", "Prueba de normalidad sobre ΔY. Si p ≥ 0,05 es normal (usas t pareada); si p < 0,05 no es normal (usas Wilcoxon)."),
        ("t pareada / Wilcoxon", "Pruebas que comparan al mismo grupo antes y después (t = paramétrica con normalidad; Wilcoxon = no paramétrica de respaldo)."),
        ("Valor p / α = 0,05", "Probabilidad de que el resultado sea azar. Si p < 0,05 (en tu tesis p < 0,001), el cambio es estadísticamente significativo."),
        ("d / dz (Cohen)", "Tamaño del efecto (magnitud práctica de la mejora: 0,2 pequeño, 0,5 mediano, ≥ 0,8 grande). dz es la versión para muestras pareadas."),
        ("rho (ρ) de Spearman", "Correlación no paramétrica (−1 a +1) usada en F(x) para ver si mayor adherencia X3.1 acompaña a mayor mejora ΔY."),
    ]),
    ("Ingeniería de software y arquitectura", [
        ("HU / RF / RNF", "Historia de Usuario (HU01–HU20) / Requisito Funcional (qué hace la app) / Requisito No Funcional (velocidad, seguridad, usabilidad)."),
        ("ADR", "Architecture Decision Record: ficha que justifica decisiones clave (ADR-002 sin Docker, ADR-003 mercados, ADR-007 relevo SISAP)."),
        ("PWA", "Progressive Web App: aplicación web en React + TypeScript que se instala en el celular como app nativa."),
        ("API REST / JWT", "Interfaz HTTP/JSON entre celular y servidor / JSON Web Token (credencial cifrada de sesión)."),
        ("LP / PuLP / CBC / gapRel", "Programación Lineal Entera / librería Python / solver open-source / tolerancia de optimalidad del 1 % para responder en ≤ 2,5 s."),
        ("VPS / SSH / TCP / HTTPS", "Servidor Virtual Privado (Ubuntu en Alemania) / conexión segura por llave / protocolo de red bloqueado por SISAP / web cifrada."),
        ("CI / pytest / Fernet / CSV", "Integración Continua / motor de tus 113 pruebas / cifrado simétrico de datos de salud / archivo de tabla compatible con Excel."),
    ]),
]


def construir_html() -> str:
    total_palabras = sum(len(s[4].split()) for s in DIAPOSITIVAS)
    est_min = total_palabras / 135.0

    filas_tiempo = "".join(
        f"<tr><td class='c'>{n}</td><td>{html.escape(tit)}</td><td class='c'>{rango}</td><td class='c'>{dur}</td><td class='c'>{len(texto.split())}</td></tr>"
        for n, tit, rango, dur, texto, _, _ in DIAPOSITIVAS
    )

    bloques_slides = []
    for n, tit, rango, dur, texto, dom, preg in DIAPOSITIVAS:
        parrafos = "".join(f"<p>{html.escape(p)}</p>" for p in texto.split("\n\n"))
        extra_preg = (
            f"<div class='preg-slide'><strong>Si el jurado pregunta aquí:</strong> {html.escape(preg)}</div>"
            if preg else ""
        )
        bloques_slides.append(f"""
        <section class="slide-card">
          <div class="slide-head">
            <span class="slide-num">Diapositiva {n:02d} / 18</span>
            <span class="slide-title">{html.escape(tit)}</span>
            <span class="slide-time">{rango} ({dur})</span>
          </div>
          <div class="speech-box">
            <div class="box-label">LO QUE DICES</div>
            {parrafos}
          </div>
          <div class="domina-box">
            <strong>Para que domines en profundidad:</strong> {html.escape(dom)}
          </div>
          {extra_preg}
        </section>
        """)

    bloques_preg = []
    for bloque_tit, items in PREGUNTAS:
        lis = "".join(
            f"<div class='qa'><div class='q'>{html.escape(q)}</div><div class='a'>{html.escape(a)}</div></div>"
            for q, a in items
        )
        bloques_preg.append(f"<h3>{html.escape(bloque_tit)}</h3>{lis}")

    bloques_glos = []
    for cat, items in GLOSARIO:
        rows = "".join(
            f"<tr><td class='sigla'>{html.escape(s)}</td><td>{html.escape(d)}</td></tr>"
            for s, d in items
        )
        bloques_glos.append(
            f"<h3>{html.escape(cat)}</h3>"
            f"<table class='glos'><thead><tr><th style='width:24%'>Sigla / término</th><th>Qué significa y para qué sirve en tu tesis</th></tr></thead><tbody>{rows}</tbody></table>"
        )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Speech de sustentación y glosario — Milagros V. Fretel Calderon</title>
<style>
  @page {{ size: A4; margin: 15mm 15mm 17mm 15mm; }}
  body {{
    font-family: "Times New Roman", Georgia, serif;
    color: #222;
    font-size: 10.3pt;
    line-height: 1.40;
    margin: 0;
  }}
  .cover {{
    border: 1.5px solid #C00000;
    background: #F7F1E3;
    padding: 15px 18px;
    margin-bottom: 12px;
  }}
  .uni {{ font-size: 9.8pt; font-weight: bold; color: #7A1216; letter-spacing: 0.4px; text-transform: uppercase; }}
  h1 {{ margin: 4px 0 6px; font-size: 16.5pt; color: #C00000; }}
  .sub {{ font-size: 10.8pt; color: #222; margin: 0 0 8px; font-style: italic; }}
  .meta {{ font-size: 9.4pt; color: #444; }}
  .badges {{ margin-top: 8px; }}
  .badge {{
    display: inline-block; background: #7A1216; color: #fff;
    padding: 2px 9px; font-size: 8.8pt; font-weight: bold; margin-right: 6px; margin-bottom: 4px;
  }}
  .badge.light {{ background: #EEE3C8; color: #7A1216; border: 1px solid #D4C3A3; }}
  h2 {{
    font-size: 12.8pt; color: #7A1216; border-bottom: 1.5px solid #C00000;
    padding-bottom: 3px; margin: 14px 0 9px; page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.6pt; color: #C00000; margin: 10px 0 5px; page-break-after: avoid;
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 9pt; margin-bottom: 9px; }}
  th {{ background: #7A1216; color: #fff; padding: 4px 6px; text-align: left; }}
  td {{ border-bottom: 1px solid #DFD3B8; padding: 3px 6px; vertical-align: top; }}
  tr:nth-child(even) td {{ background: #FAF6EC; }}
  .c {{ text-align: center; }}
  .sigla {{ font-weight: bold; color: #7A1216; }}
  .slide-card {{
    border: 1px solid #DFD3B8; margin-bottom: 10px; page-break-inside: avoid;
  }}
  .slide-head {{
    background: #7A1216; color: #fff; padding: 5px 10px;
    display: flex; justify-content: space-between; align-items: center; font-size: 9.6pt;
  }}
  .slide-num {{ font-weight: bold; color: #EEE3C8; }}
  .slide-title {{ font-weight: bold; flex: 1; margin: 0 10px; }}
  .slide-time {{ background: #C00000; padding: 1px 7px; font-size: 8.6pt; font-weight: bold; }}
  .speech-box {{
    background: #FDFBF6; border-left: 4px solid #C00000;
    padding: 8px 12px; font-size: 10.3pt;
  }}
  .speech-box p {{ margin: 0 0 5px; text-align: justify; }}
  .speech-box p:last-child {{ margin-bottom: 0; }}
  .box-label {{
    font-size: 7.8pt; font-weight: bold; letter-spacing: 0.7px; color: #C00000; margin-bottom: 4px;
  }}
  .domina-box {{
    background: #F4EEE0; padding: 6px 12px; font-size: 9pt; color: #333;
    border-top: 1px solid #E6DCC5; text-align: justify;
  }}
  .preg-slide {{
    background: #FFF6F6; padding: 5px 12px; font-size: 9pt; color: #5A1010;
    border-top: 1px solid #EBD1D1;
  }}
  .page-break {{ page-break-before: always; }}
  .qa {{
    border-left: 3px solid #7A1216; background: #FAF6EC;
    padding: 6px 10px; margin-bottom: 6px; page-break-inside: avoid;
  }}
  .q {{ font-weight: bold; color: #7A1216; margin-bottom: 2px; font-size: 9.6pt; }}
  .a {{ font-size: 9.3pt; text-align: justify; }}
  .tip {{
    font-size: 9.2pt; background: #F7F1E3; border: 1px solid #DFD3B8;
    padding: 8px 12px; margin-bottom: 10px;
  }}
  .panorama {{
    background: #FDFBF6; border: 1px solid #C00000; padding: 10px 14px;
    font-size: 9.4pt; margin-bottom: 10px;
  }}
  .panorama ol {{ margin: 4px 0 0 18px; padding: 0; }}
  .panorama li {{ margin-bottom: 4px; text-align: justify; }}
</style>
</head>
<body>
  <div class="cover">
    <div class="uni">Universidad Nacional de Ingeniería · Facultad de Ingeniería Industrial y de Sistemas</div>
    <h1>Speech de sustentación, defensa ante jurado y glosario completo</h1>
    <p class="sub">«Plataforma web de planificación de menús con optimización de costos para mejorar los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026»</p>
    <div class="meta"><strong>Tesista:</strong> Milagros Valeria Fretel Calderon &nbsp;|&nbsp; <strong>Asesor:</strong> Juan Carlos Sotelo Villena &nbsp;|&nbsp; <strong>Exposición:</strong> 11 de diciembre de 2026</div>
    <div class="badges">
      <span class="badge">Duración: ~13–14 min (máx. 15 min)</span>
      <span class="badge light">{total_palabras:,} palabras habladas (~{est_min:.1f} min a 135 ppm)</span>
      <span class="badge light">18 diapositivas + 20 preguntas + glosario completo</span>
    </div>
  </div>

  <div class="tip">
    <strong>Control de ritmo para no pasarte de 15 minutos:</strong> llega a la <strong>Diapositiva 8</strong> en el minuto <strong>5:45</strong>, a la <strong>Diapositiva 14</strong> en el minuto <strong>9:40</strong> y cierra la <strong>Diapositiva 18</strong> en <strong>13:55</strong> (1 minuto de colchón).
  </div>

  <h2>Mapa de tiempos por diapositiva</h2>
  <table>
    <thead><tr><th class="c">#</th><th>Diapositiva</th><th class="c">Marca</th><th class="c">Duración</th><th class="c">Palabras</th></tr></thead>
    <tbody>{filas_tiempo}</tbody>
  </table>

  <div class="page-break"></div>
  <h2>Parte 1. Speech diapositiva por diapositiva (máximo 15 minutos)</h2>
  {"".join(bloques_slides)}

  <div class="page-break"></div>
  <h2>Parte 2. Banco de 20 preguntas probables del jurado</h2>
  {"".join(bloques_preg)}

  <div class="page-break"></div>
  <h2>Parte 3. El panorama completo y glosario de todas las siglas</h2>
  <div class="panorama">
    <strong>Toda tu tesis explicada en 5 pasos (hilo conductor de principio a fin):</strong>
    <ol>
      <li><strong>El problema:</strong> los estudiantes de la FIIS tienen malos hábitos alimentarios (pre-test &lt; 50/100 en las 3 dimensiones) porque comen contra el tiempo, con presupuesto ajustado y sin plan ni seguimiento.</li>
      <li><strong>La solución técnica (X):</strong> construiste una PWA (React + FastAPI + PostgreSQL) con Scrum Solo cuyo motor de programación lineal entera (PuLP/CBC) toma precios reales diarios de los mercados de Lima (SISAP) y arma un menú semanal peruano nutritivo al menor costo, sugiere dónde comprar y acompaña con recordatorios «si–entonces», registro de un toque y recalibración semanal.</li>
      <li><strong>El estudio (Método):</strong> 40 estudiantes de la FIIS respondieron un cuestionario validado de 16 ítems (pre-test), usaron la plataforma 2 semanas (generando 80 planes, 100 % válidos y dentro del presupuesto, a S/ 13,15/día en promedio) y volvieron a responder el cuestionario más la escala de usabilidad SUS (post-test).</li>
      <li><strong>Los resultados (Y y F(x)):</strong> las tres dimensiones mejoraron significativamente según la prueba <em>t</em> pareada (p &lt; 0,001 en todas; Y1 +17,9, Y2 +19,4, Y3 +21,7), aceptándose la hipótesis general. Además, Spearman probó que a mayor adherencia en la app (X3.1 = 64,6 %), mayor fue la mejora (rho = 0,620), y la usabilidad SUS alcanzó 83,1/100.</li>
      <li><strong>Honestidad científica (Limitaciones y futuro):</strong> reconoces abiertamente que no hubo grupo control, que 2 semanas muestran cambio inicial y no hábito consolidado (~66 días), que validó una sola experta y que Y3 tuvo alfa inicial 0,588; y de cada limitación nace una recomendación concreta.</li>
    </ol>
  </div>
  {"".join(bloques_glos)}
</body>
</html>"""


def main():
    SALIDA_PDF.parent.mkdir(parents=True, exist_ok=True)
    html_str = construir_html()
    total_palabras = sum(len(s[4].split()) for s in DIAPOSITIVAS)
    print(f"Palabras habladas: {total_palabras} (~{total_palabras / 135:.1f} min a 135 ppm)")

    with tempfile.TemporaryDirectory() as tmp:
        hpath = Path(tmp) / "speech.html"
        hpath.write_text(html_str, encoding="utf-8")
        cmd = [
            str(EDGE),
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={SALIDA_PDF}",
            hpath.as_uri(),
        ]
        subprocess.run(cmd, check=True)
    print("OK PDF:", SALIDA_PDF, f"({SALIDA_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
