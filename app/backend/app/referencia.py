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
CONSENTIMIENTO_VERSION = "1.0"
CONSENTIMIENTO_TEXTO = (
    "Esta plataforma forma parte de una investigación de la Universidad Nacional de Ingeniería que evalúa si "
    "una plataforma de orientación alimentaria reduce el exceso de peso en adultos de Lima Metropolitana. "
    "Si acepta, usará la plataforma durante diez semanas y asistirá a dos evaluaciones presenciales, al inicio "
    "y al final, en las que se medirán su peso, su talla, su cintura y su porcentaje de grasa. "
    "Sus datos de salud son datos sensibles y se tratan conforme a la Ley N.° 29733: se analizan con un código "
    "en lugar de su nombre, solo la investigadora tiene acceso a ellos y los resultados se publican de forma "
    "agrupada. Se guardan en un servidor ubicado en Alemania, con los datos de salud cifrados, lo que "
    "constituye un flujo transfronterizo de datos personales. Puede ejercer sus derechos de acceso, "
    "rectificación, cancelación y oposición escribiendo a la investigadora. "
    "La plataforma no reemplaza la atención médica ni nutricional. Su participación es voluntaria y gratuita, "
    "y puede retirarse en cualquier momento, sin consecuencias, y pedir que se eliminen sus datos."
)
