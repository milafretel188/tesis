"""Contenidos breves (BCT 5.1, información sobre consecuencias para la salud): un consejo práctico por semana,
adaptado a la cocina peruana, que se muestra en la pantalla «Hoy» con el motivo por el que ayuda."""
from datetime import date

from sqlalchemy.orm import Session

from .habitos import fechas_con_plan

# (consejo, por qué ayuda)
CONSEJOS = [
    ("Prepare el ceviche con pescado fresco y bien refrigerado, acompáñelo con camote y choclo, y consúmalo "
     "el mismo día.",
     "El pescado aporta proteína y grasas omega-3; la frescura y el consumo inmediato reducen el riesgo de "
     "intoxicación."),
    ("En el lomo saltado, duplique la cebolla y el tomate, y reduzca a la mitad el arroz y las papas; mejor "
     "sancochadas que fritas.",
     "Más fibra y menos calorías por plato, con el mismo sabor."),
    ("Coma menestras con arroz al menos tres veces por semana y agregue quinua, kiwicha o tarwi desamargado "
     "a sus sopas.",
     "Aportan proteína vegetal y fibra, que prolongan la saciedad."),
    ("Exprima limón sobre las menestras y deje el té o el café para una hora después del almuerzo. Si tiene "
     "anemia, consulte a su médico.",
     "La vitamina C mejora la absorción del hierro de las menestras; el té y el café la reducen."),
    ("Incluya sangrecita o hígado bien cocidos una vez por semana, en un guiso con verduras. En su familia, "
     "son especialmente importantes para los niños pequeños.",
     "Aportan hierro de mejor absorción con poca grasa."),
    ("Rellene la causa con pollo o pescado cocido y palta, use poca mayonesa y manténgala refrigerada.",
     "Menos grasa añadida; el frío evita que se multipliquen las bacterias."),
    ("Prepare el ají de gallina con menos pan, queso y aceite, y más ají amarillo y pollo deshilachado; "
     "acompáñelo con ensalada.",
     "Menos grasa y calorías, con el mismo sabor criollo."),
    ("Sazone con ajíes, huacatay, culantro y comino, y reduzca la sal y los cubitos de caldo. Si tiene "
     "hipertensión, siga la indicación de su médico.",
     "Menos sodio y más sabor."),
    ("En el menú del día, elija la sopa de verduras, pida la mitad del arroz y prefiera fruta como postre.",
     "Más fibra y saciedad, y menos azúcar."),
    ("Prefiera fruta de temporada entera, como mandarina, papaya, cocona, camu camu o carambola, en lugar de "
     "gaseosas o jugos azucarados.",
     "Vitaminas y fibra sin azúcar añadida; las bebidas azucaradas aportan calorías que no sacian."),
]


def semana_de_uso(db: Session, usuario_id: int, hoy: date) -> int:
    """Semana desde el primer día con plan (1 = primera semana)."""
    fechas = [f for f in fechas_con_plan(db, usuario_id, hoy) if f <= hoy]
    return (hoy - min(fechas)).days // 7 + 1 if fechas else 1


def consejo_de_la_semana(db: Session, usuario_id: int, hoy: date) -> dict:
    semana = semana_de_uso(db, usuario_id, hoy)
    texto, motivo = CONSEJOS[(semana - 1) % len(CONSEJOS)]
    return {"semana": semana, "texto": texto, "por_que": motivo}
