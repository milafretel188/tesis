"""Datos de referencia del sprint 1: distritos de Lima Metropolitana y consentimiento informado."""

# Lima Metropolitana: 43 distritos de la provincia de Lima y 7 de la Provincia Constitucional del Callao
DISTRITOS_LIMA = (
    "Ancón", "Ate", "Barranco", "Breña", "Carabayllo", "Chaclacayo", "Chorrillos", "Cieneguilla",
    "Comas", "El Agustino", "Independencia", "Jesús María", "La Molina", "La Victoria", "Lima",
    "Lince", "Los Olivos", "Lurigancho", "Lurín", "Magdalena del Mar", "Miraflores", "Pachacámac",
    "Pucusana", "Pueblo Libre", "Puente Piedra", "Punta Hermosa", "Punta Negra", "Rímac",
    "San Bartolo", "San Borja", "San Isidro", "San Juan de Lurigancho", "San Juan de Miraflores",
    "San Luis", "San Martín de Porres", "San Miguel", "Santa Anita", "Santa María del Mar",
    "Santa Rosa", "Santiago de Surco", "Surquillo", "Villa El Salvador", "Villa María del Triunfo",
)
DISTRITOS_CALLAO = (
    "Bellavista", "Callao", "Carmen de la Legua Reynoso", "La Perla", "La Punta", "Mi Perú", "Ventanilla",
)
DISTRITOS = DISTRITOS_LIMA + DISTRITOS_CALLAO

# Resumen del consentimiento informado del Anexo 4.7 de la tesis (el documento completo se firma en el pre-test).
# Cambiar la versión obliga a aceptar de nuevo el texto al registrarse.
CONSENTIMIENTO_VERSION = "2.0"
CONSENTIMIENTO_TEXTO = (
    "Esta plataforma forma parte de una investigación de la Universidad Nacional de Ingeniería que evalúa si "
    "una plataforma web de planificación de menús mejora los hábitos alimentarios de estudiantes universitarios. "
    "Si acepta, responderá un cuestionario sobre sus hábitos de alimentación al inicio, usará la plataforma "
    "durante dos semanas y responderá el mismo cuestionario y una encuesta sobre la plataforma al final. "
    "No se realizan mediciones corporales. El plan cubre su gasto energético estimado: no busca que baje de peso. "
    "Sus respuestas y sus datos se analizan con un código en lugar de su nombre, solo la investigadora tiene "
    "acceso a ellos y los resultados se publican de forma agrupada, conforme a la Ley N.° 29733. Se guardan en un "
    "servidor ubicado en Alemania, lo que constituye un flujo transfronterizo de datos personales; su peso y "
    "las respuestas del cribado se guardan cifrados. Puede ejercer sus derechos de acceso, rectificación, "
    "cancelación y oposición escribiendo a la investigadora. La plataforma no reemplaza la atención médica ni "
    "nutricional. Su participación es voluntaria y gratuita, no afecta sus notas, y puede retirarse en "
    "cualquier momento, sin consecuencias, y pedir que se eliminen sus datos."
)
