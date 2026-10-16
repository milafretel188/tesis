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

# Versión provisional: el texto definitivo es el del Anexo 4.7 de la tesis, aún por redactar.
CONSENTIMIENTO_VERSION = "borrador-0.2"
CONSENTIMIENTO_TEXTO = (
    "Esta plataforma forma parte de una investigación de la Universidad Nacional de Ingeniería sobre "
    "la reducción del exceso de peso en adultos de Lima Metropolitana. Si acepta, usará la plataforma "
    "durante doce semanas y se le medirá el peso, la talla, la cintura y el porcentaje de grasa al "
    "inicio y al final. Sus datos de salud se guardan de forma protegida, se analizan con un código en "
    "lugar de su nombre y no se comparten (Ley N.° 29733). Se almacenan cifrados en un servicio en la nube "
    "con servidores en los Estados Unidos, lo que constituye un flujo transfronterizo de datos personales. "
    "La plataforma no reemplaza la atención "
    "médica ni nutricional. Su participación es voluntaria y puede retirarse en cualquier momento."
)
