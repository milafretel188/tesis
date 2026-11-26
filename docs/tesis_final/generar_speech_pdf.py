"""Genera el PDF del speech de sustentación (≤ 15 min, ~13,5–14 min reales) alineado
a las 18 diapositivas de Fretel_Calderon_Milagros_exposicion.pptx, más el banco de
20 preguntas del jurado.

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
        "Buenos días, señores miembros del jurado y estimado asesor. Soy Milagros Valeria Fretel Calderon, de la FIIS-UNI, y presento mi tesis titulada «Plataforma web de planificación de menús con optimización de costos para mejorar los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026». En una frase, este trabajo construye y evalúa una plataforma web que genera menús semanales al menor costo posible usando precios reales de los mercados de Lima, y acompaña al estudiante día a día para mejorar sus hábitos.",
        "Regla del título: VI (plataforma web de planificación de menús con optimización de costos) + «para mejorar» + VD (hábitos alimentarios) + unidad de análisis (estudiantes de la FIIS-UNI) + año (2026). Enfoque exclusivo en alimentación saludable, sin déficit calórico.",
        None,
    ),
    (
        2, "El problema de investigación", "0:25 – 1:20", "55 s",
        "El problema no es que los estudiantes desconozcan qué es saludable, sino que no logran llevarlo a la práctica. Según la ENDES 2025 del INEI, solo el 9,6 % de los peruanos de 15 años a más consume cinco porciones diarias de frutas y verduras, y en Lima Metropolitana el 67,2 % presenta sobrepeso u obesidad. Además, según la FAO, el 33,0 % de la población no puede costear una dieta saludable.\n\nEn nuestra facultad, el pre-test a 40 estudiantes confirmó este escenario: las tres dimensiones estuvieron por debajo de 50 sobre 100 —39,2 en alimentos recomendados, 37,0 en moderación de no recomendados y 44,7 en prácticas—. Con horarios cambiantes y presupuesto fijo, cuando falta planificación predomina lo más rápido: snacks con octógonos, gaseosas o comida rápida.",
        "Fuentes: INEI (2026b, ENDES 2025), FAO et al. (2026) y pre-test propio en la FIIS-UNI (n = 40).",
        None,
    ),
    (
        3, "Causas y efectos del problema", "1:20 – 2:00", "40 s",
        "El árbol de problemas resume estas relaciones. Al centro están los hábitos alimentarios inadecuados en estudiantes de la FIIS. En la base, cinco causas directas: no planificar la semana, presupuesto limitado sin conocer el costo de comer sano, no saber dónde comprar a mejor precio, horarios irregulares y falta de seguimiento adaptado al estudiante. Arriba se reflejan los efectos: bajo consumo de alimentos frescos, exceso de ultraprocesados y mayor riesgo de exceso de peso a futuro.",
        "Cada causa se vincula a un componente de X: planificación → X1; costo y mercado → X2; horarios y seguimiento → X3.",
        None,
    ),
    (
        4, "Secuencia manual vs. plataforma", "2:00 – 2:45", "45 s",
        "Aquí comparamos la secuencia manual frente a la propuesta. Hoy el estudiante decide en el momento, sin plan, sin precios actualizados ni registro, así que nada le muestra si mejora. Con la plataforma, cada semana recibe un menú optimizado con precios vigentes del SISAP, una lista de compras con el mercado más conveniente, recordatorios ligados a su rutina y registro de un toque. Si una semana no logra cumplir, el sistema recalibra y simplifica el plan en lugar de empujarlo al abandono.",
        "Reglas de recalibración (HU16): adherencia ≥ 80 % avanza meta gradual; 50–80 % pregunta dificultad; < 50 % dos semanas seguidas simplifica a recetas rápidas.",
        "¿Qué pasa si un estudiante falla una semana? El sistema no castiga: pregunta qué le dificultó (tiempo, costo, gusto u horario) y, tras dos semanas por debajo de 50 %, simplifica el plan.",
    ),
    (
        5, "Alternativas de solución", "2:45 – 3:30", "45 s",
        "Comparamos cuatro alternativas: consejería presencial, charlas educativas, aplicaciones comerciales como MyFitnessPal, Yazio, Lifesum o Fitia, y nuestra plataforma. La consejería tiene máximo criterio profesional, pero cuesta por consulta y no acompaña entre sesiones; las apps comerciales sí acompañan, pero ninguna usa precios de Lima ni ajusta el menú al presupuesto.\n\nRecalco que la plataforma no reemplaza al nutricionista: se apoya en las guías del MINSA y las Tablas del INS, cubre el gasto energético sin déficit y aplica un cribado inicial que deriva a un profesional a quien presente riesgo clínico.",
        "Cribado inicial (RF03): cuestionario SCOFF (≥ 2 bloquea) + 5 condiciones excluyentes (embarazo/lactancia, enfermedad con dieta terapéutica, tratamiento para bajar de peso, marcapasos, otro programa).",
        None,
    ),
    (
        6, "Problema, objetivo e hipótesis", "3:30 – 4:10", "40 s",
        "El problema general pregunta de qué manera la plataforma web de planificación de menús con optimización de costos mejora los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026. El objetivo general busca determinarlo y la hipótesis general plantea que los mejora significativamente. Los tres problemas, objetivos e hipótesis específicos desagregan el estudio en las tres dimensiones de Y: Y1 consumo de alimentos recomendados, Y2 moderación de no recomendados e Y3 prácticas de alimentación.",
        "Regla de aceptación de la hipótesis general: solo se acepta si se rechaza H₀ en las tres dimensiones (p < 0,05 y diferencia media positiva).",
        None,
    ),
    (
        7, "Variables y operacionalización", "4:10 – 4:50", "40 s",
        "Operacionalizamos la tesis como un sistema Y = F(X). Las entradas X son los componentes medidos con el registro del sistema: X1.1 cumplimiento nutricional de los planes, X2.1 respeto al presupuesto y X3.1 adherencia. La salida Y son los hábitos alimentarios medidos de 0 a 100 en Y1.1, Y2.1 e Y3.1. Y F(x) expresa el procesamiento: la relación entre la adherencia real (X3.1) y el cambio obtenido en cada dimensión (ΔY), evaluada con la correlación de Spearman.",
        "Escala 1–5 → 0–100: Y1 = (suma − 6)/24×100; Y2 inversa (6 − r) = (36 − suma − 6)/24×100; Y3 = (suma − 4)/16×100.",
        None,
    ),
    (
        8, "Antecedentes investigativos", "4:50 – 5:45", "55 s",
        "De una búsqueda sistemática de 5 841 registros entre 2021 y 2026 organizamos la evidencia en dos líneas. En intervenciones digitales, Zhou et al. (2026) hallaron efectos positivos en el 67 % de 46 estudios en universitarios; Vanwinkelen et al. (2026) mostraron un efecto mayor en adultos jóvenes (d = 0,46) y cuando hay recordatorios (d = 0,58 frente a 0,30); y en Lima, Atalaya Benites y Mamani-Urrutia (2026) y Mar Porras y Valdivia Huarac (2024) confirmaron mejoras con apps móviles. En optimización con precios reales, Germino et al. (2023) y Yoshioka Vargas et al. (2026) demostraron dietas viables a costo mínimo.\n\nLa brecha cubierta es integrar ambas líneas —optimización semanal con precios públicos locales y seguimiento conductual— en universitarios peruanos.",
        "Shatwan et al. (2023) refuerza la brecha: una app que solo fijaba metas diarias no mejoró frutas y verduras en 6 semanas.",
        None,
    ),
    (
        9, "Metodología de investigación", "5:45 – 6:45", "60 s",
        "La investigación es aplicada, cuantitativa, explicativa y con diseño pre-experimental de pre-test y post-test en un solo grupo (G: O1 → X → O2). De 1 949 estudiantes de la FIIS (DIRCE, 2026), G*Power calculó un mínimo de 34 participantes para dz = 0,5, α = 0,05 y potencia 0,80. Convocamos a 40 estudiantes y los 40 completaron ambas mediciones.\n\nEl cuestionario de 16 ítems fue validado por juicio de una nutricionista del Hospital PNP —con V de Aiken promedio de 0,85 a 1,00 tras reformular 9 ítems— y logró un alfa de Cronbach global de 0,830 en el pre-test (0,751 en Y1; 0,774 en Y2; 0,588 en Y3) y 0,799 en el post-test. Evaluamos usabilidad con SUS, normalidad con Shapiro-Wilk, contraste con t pareada o Wilcoxon y F(x) con Spearman, cumpliendo la Ley N.° 29733.",
        "Cautela honesta: la dimensión Y3 tuvo alfa 0,588 en el pre-test (subió a 0,683 en el post-test) por tener solo 4 ítems de prácticas distintas.",
        "¿Por qué una sola experta? Por disponibilidad en la ventana previa al pre-test; se declara como limitación en 3.5 y 3.7.",
    ),
    (
        10, "Desarrollo con Scrum Solo", "6:45 – 7:25", "40 s",
        "El software se construyó con Scrum Solo (Pagotto et al., 2016), una adaptación formal para proyectos de una sola desarrolladora con el asesor como orientador. Ejecutamos seis sprints semanales —un sprint 0 de arquitectura y cinco incrementos funcionales—, completando 20 historias de usuario (99 puntos) y 113 pruebas automatizadas en pytest que verifican cálculos nutricionales, costos, optimización y seguridad.",
        "Cada cambio en el repositorio está trazado a una historia HU01–HU20 y verificado en integración continua.",
        None,
    ),
    (
        11, "Arquitectura de la plataforma", "7:25 – 8:10", "45 s",
        "La arquitectura es cliente-servidor sin contenedores (ADR-002), ideal para mantenimiento individual. El cliente es una aplicación web progresiva en React y TypeScript instalable en el celular. El servidor corre FastAPI en Python 3.12 con PostgreSQL local y el optimizador lineal entero en PuLP con el solver CBC, limitado a 2,5 segundos por corrida.\n\nComo el portal SISAP bloquea conexiones desde el extranjero, implementamos un relevo programado desde una computadora en Lima que extrae los precios cada día a las 07:00 y los envía por SSH con llave al servidor.",
        "Catálogo: 49 alimentos INS (2017), 90 equivalencias SISAP y 58 preparaciones peruanas. Si el SISAP falla, usa los últimos precios válidos.",
        None,
    ),
    (
        12, "La plataforma en el celular", "8:10 – 8:50", "40 s",
        "Estas son tres pantallas reales en planalimentario.duckdns.org. A la izquierda, el plan semanal con comidas peruanas, energía y costo diario. Al centro, la lista de compras agrupada que compara el mercado del barrio frente a los mayoristas de Lima según el distrito del usuario. Y a la derecha, la pantalla «Hoy», donde marca cada comida cumplida con un toque y recibe sus recordatorios «si–entonces».",
        "ADR-003: solo sugiere mercado mayorista si el ahorro neto compensa la distancia desde el distrito del estudiante.",
        None,
    ),
    (
        13, "Resultado técnico de la optimización", "8:50 – 9:40", "50 s",
        "Evaluamos el optimizador en dos niveles. Primero, con los precios minoristas reales de Lima de 2023: cumplió los requerimientos en las 52 de 52 semanas, con un costo diario promedio de S/ 10,05 —30,5 % menos que un plan válido sin considerar precios—.\n\nSegundo, en la operación real con los 40 estudiantes: los 80 planes generados cumplieron al 100 % los requerimientos nutricionales (X1.1) y el presupuesto declarado (X2.1), con un costo diario promedio de S/ 13,15, por debajo del gasto diario mediano reportado (S/ 17,00).",
        "Diferencia S/ 10,05 vs. S/ 13,15: en 2023 se evaluó un solo perfil de 2 050 kcal; en el estudio hubo 20 hombres y 20 mujeres (hasta ~3 050 kcal) con precios de noviembre de 2026.",
        None,
    ),
    (
        14, "Resultados: hábitos antes y después", "9:40 – 10:40", "60 s",
        "Aquí vemos los resultados de los 40 participantes emparejados tras dos semanas. Las tres dimensiones subieron con claridad: Y1.1 (alimentos recomendados) pasó de 39,2 a 57,1 puntos (+17,9), liderada por pescado, menestras y verduras; Y2.1 (moderación de no recomendados) subió de 37,0 a 56,4 (+19,4), reduciendo productos con octógonos, snacks y frituras, aunque azúcar y sal cambiaron menos; e Y3.1 (prácticas) pasó de 44,7 a 66,4 (+21,7), destacando el plato saludable y los horarios regulares.\n\nEl puntaje global subió de 39,7 a 59,1 (+19,4). La adherencia media X3.1 fue de 64,6 % —con 90,0 % activos en la segunda semana— y la usabilidad SUS alcanzó 83,1 puntos sobre 100, superando ampliamente el estándar de 68.",
        "Comparativa: usabilidad SUS 83,1 es casi idéntica a Garcia et al. (2021) con 83,4; mejora global +19,4 es comparable a Cohen et al. (2023) con +21,1.",
        None,
    ),
    (
        15, "Prueba de hipótesis y relación F(x)", "10:40 – 11:45", "65 s",
        "Verificamos la normalidad de las diferencias con Shapiro-Wilk: las tres dimensiones resultaron normales (p = 0,444 en Y1; 0,895 en Y2; y 0,362 en Y3). Aplicamos la prueba t para muestras relacionadas —confirmada también con Wilcoxon, p < 0,001—.\n\nEn las tres hipótesis específicas rechazamos H₀ con diferencias positivas y p < 0,001: en HE1, t(39) = 8,708 (dz = 1,38); en HE2, t(39) = 9,036 (dz = 1,43); y en HE3, t(39) = 10,466 (dz = 1,65). Por tanto, se acepta la hipótesis general (global: t(39) = 11,074; p < 0,001; dz = 1,75).\n\nEn F(x), Spearman confirmó correlación positiva significativa entre adherencia y mejora: rho = 0,573 en Y1, 0,423 en Y2, 0,574 en Y3 y 0,620 global (p < 0,001). Interpretamos la magnitud con cautela por la falta de grupo control, el autorreporte y las dos semanas.",
        "Por qué dz intragrupo es mayor que el d de metaanálisis (0,33–0,58): divide entre la DE de diferencias (menor que la intersujetos) y no descuenta un grupo control.",
        None,
    ),
    (
        16, "Conclusiones", "11:45 – 12:45", "60 s",
        "En conclusión: primero, la plataforma mejoró significativamente el consumo de alimentos recomendados (+17,9 puntos; t(39) = 8,708; p < 0,001). Segundo, mejoró la moderación de alimentos no recomendados (+19,4 puntos; t(39) = 9,036; p < 0,001). Tercero, mejoró las prácticas de alimentación (+21,7 puntos; t(39) = 10,466; p < 0,001, con la reserva del alfa inicial de 0,588), aceptándose la hipótesis general con una usabilidad SUS de 83,1 y correlación positiva entre adherencia y mejora (rho = 0,620). Y cuarto, la optimización con precios públicos del SISAP demostró ser viable y asequible tanto en 2023 (S/ 10,05/día; −30,5 %) como en el estudio real (S/ 13,15/día; 100 % de planes válidos).",
        "Alineación 1 a 1 con los tres objetivos específicos, el objetivo general y la validación técnica del optimizador.",
        None,
    ),
    (
        17, "Recomendaciones", "12:45 – 13:30", "45 s",
        "Planteamos cuatro recomendaciones concretas: primero, que un nutricionista valide el catálogo y las reglas antes del despliegue masivo; segundo, replicar el estudio con grupo control y al menos diez semanas para verificar la consolidación del hábito; tercero, incorporar precios de comedores universitarios y menús cercanos a la UNI, complementando el autorreporte con registros dietéticos o fotografías; y cuarto, escalar la plataforma a otras facultades y programas de bienestar universitario, explorando la integración de la actividad física.",
        "Cada recomendación responde directamente a una limitación reconocida en el estudio.",
        None,
    ),
    (
        18, "Cierre", "13:30 – 13:55", "25 s",
        "La plataforma se encuentra operativa en planalimentario.duckdns.org. Agradezco al jurado y a mi asesor por su tiempo y atención. Quedo atenta a sus preguntas. Muchas gracias.",
        "Tiempo total estimado: ~13 min 55 s (margen de seguridad de ~1 min antes del tope de 15 minutos).",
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
            <strong>Para que domines:</strong> {html.escape(dom)}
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

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Speech de sustentación — Milagros V. Fretel Calderon</title>
<style>
  @page {{ size: A4; margin: 16mm 16mm 18mm 16mm; }}
  body {{
    font-family: "Times New Roman", Georgia, serif;
    color: #222;
    font-size: 10.5pt;
    line-height: 1.42;
    margin: 0;
  }}
  .cover {{
    border: 1.5px solid #C00000;
    background: #F7F1E3;
    padding: 16px 20px;
    margin-bottom: 14px;
  }}
  .uni {{ font-size: 10pt; font-weight: bold; color: #7A1216; letter-spacing: 0.4px; text-transform: uppercase; }}
  h1 {{ margin: 4px 0 6px; font-size: 17pt; color: #C00000; }}
  .sub {{ font-size: 11pt; color: #222; margin: 0 0 8px; font-style: italic; }}
  .meta {{ font-size: 9.5pt; color: #444; }}
  .badges {{ margin-top: 8px; }}
  .badge {{
    display: inline-block; background: #7A1216; color: #fff;
    padding: 2px 9px; font-size: 9pt; font-weight: bold; margin-right: 6px;
  }}
  .badge.light {{ background: #EEE3C8; color: #7A1216; border: 1px solid #D4C3A3; }}
  h2 {{
    font-size: 13pt; color: #7A1216; border-bottom: 1.5px solid #C00000;
    padding-bottom: 3px; margin: 16px 0 10px; page-break-after: avoid;
  }}
  h3 {{
    font-size: 11pt; color: #C00000; margin: 12px 0 6px; page-break-after: avoid;
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 9pt; margin-bottom: 10px; }}
  th {{ background: #7A1216; color: #fff; padding: 4px 6px; text-align: left; }}
  td {{ border-bottom: 1px solid #DFD3B8; padding: 3px 6px; }}
  tr:nth-child(even) td {{ background: #FAF6EC; }}
  .c {{ text-align: center; }}
  .slide-card {{
    border: 1px solid #DFD3B8; margin-bottom: 11px; page-break-inside: avoid;
  }}
  .slide-head {{
    background: #7A1216; color: #fff; padding: 5px 10px;
    display: flex; justify-content: space-between; align-items: center; font-size: 9.8pt;
  }}
  .slide-num {{ font-weight: bold; color: #EEE3C8; }}
  .slide-title {{ font-weight: bold; flex: 1; margin: 0 10px; }}
  .slide-time {{ background: #C00000; padding: 1px 7px; font-size: 8.8pt; font-weight: bold; }}
  .speech-box {{
    background: #FDFBF6; border-left: 4px solid #C00000;
    padding: 8px 12px; font-size: 10.5pt;
  }}
  .speech-box p {{ margin: 0 0 6px; text-align: justify; }}
  .speech-box p:last-child {{ margin-bottom: 0; }}
  .box-label {{
    font-size: 8pt; font-weight: bold; letter-spacing: 0.7px; color: #C00000; margin-bottom: 4px;
  }}
  .domina-box {{
    background: #F4EEE0; padding: 6px 12px; font-size: 9.2pt; color: #333;
    border-top: 1px solid #E6DCC5;
  }}
  .preg-slide {{
    background: #FFF6F6; padding: 5px 12px; font-size: 9.2pt; color: #5A1010;
    border-top: 1px solid #EBD1D1;
  }}
  .page-break {{ page-break-before: always; }}
  .qa {{
    border-left: 3px solid #7A1216; background: #FAF6EC;
    padding: 6px 10px; margin-bottom: 7px; page-break-inside: avoid;
  }}
  .q {{ font-weight: bold; color: #7A1216; margin-bottom: 2px; font-size: 9.8pt; }}
  .a {{ font-size: 9.5pt; text-align: justify; }}
  .tip {{
    font-size: 9.2pt; background: #F7F1E3; border: 1px solid #DFD3B8;
    padding: 8px 12px; margin-bottom: 10px;
  }}
</style>
</head>
<body>
  <div class="cover">
    <div class="uni">Universidad Nacional de Ingeniería · Facultad de Ingeniería Industrial y de Sistemas</div>
    <h1>Speech de sustentación y defensa ante jurado</h1>
    <p class="sub">«Plataforma web de planificación de menús con optimización de costos para mejorar los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026»</p>
    <div class="meta"><strong>Tesista:</strong> Milagros Valeria Fretel Calderon &nbsp;|&nbsp; <strong>Asesor:</strong> Juan Carlos Sotelo Villena &nbsp;|&nbsp; <strong>Exposición:</strong> 11 de diciembre de 2026</div>
    <div class="badges">
      <span class="badge">Duración objetivo: ~14 min (máx. 15 min)</span>
      <span class="badge light">{total_palabras:,} palabras habladas (~{est_min:.1f} min a 135 ppm)</span>
      <span class="badge light">18 diapositivas + 20 preguntas de jurado</span>
    </div>
  </div>

  <div class="tip">
    <strong>Control de ritmo para no pasarte de 15 minutos:</strong> debes llegar a la <strong>Diapositiva 8</strong> al minuto <strong>5:45</strong>, a la <strong>Diapositiva 14</strong> al minuto <strong>9:40</strong> y cerrar la <strong>Diapositiva 18</strong> en <strong>13:55</strong> (dejando 1 minuto de colchón para pausas o señalamiento de gráficos).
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
