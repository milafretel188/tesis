"""HU10: lista de compras de la semana y mercado sugerido (ADR-003; Anexo 3, sección 4.3).

Candidatos K_u: el mercado de la zona (precio minorista de Lima, distancia 0) y los tres mercados
mayoristas de alimentos. Para cada mayorista k:
    S_k = Σ_i Q_i · p_ik + μ · dist(u, k)
con p_ik = precio mayorista si k vende el insumo i y precio de la zona si no. Se sugiere el mayorista con
menor S_k solo si ahorra al menos U frente a comprar todo en la zona.
"""
import json
import math
import statistics
from dataclasses import dataclass, field
from datetime import timedelta
from functools import lru_cache
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..models import Alimento, ComidaPlanificada, Equivalencia, Ingrediente, Perfil, PlanAlimentario, Precio, Preparacion
from .costos import DIAS_VIGENCIA, UBIGEO_LIMA, Precios

MERCADOS_ALIMENTOS = ("Gran Mercado Mayorista de Lima", "Santa Anita", "Mercado Mayorista N.° 2 de Frutas")
ZONA = "Mercado de su zona"
UBICACIONES = Path(__file__).resolve().parents[1] / "datos" / "ubicaciones.json"


@lru_cache
def ubicaciones() -> dict:
    return json.loads(UBICACIONES.read_text(encoding="utf-8"))


def distancia_km(a: dict, b: dict) -> float:
    """Distancia en línea recta (fórmula del haversine)."""
    lat1, lon1, lat2, lon2 = map(math.radians, (a["lat"], a["lon"], b["lat"], b["lon"]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


@dataclass
class Item:
    alimento_id: int
    alimento: str
    gramos_comprar: float
    precio_zona: float | None = None
    precios_mayoristas: dict[str, float] = field(default_factory=dict)


def cantidades_semana(db: Session, plan: PlanAlimentario) -> dict[int, float]:
    """Gramos comestibles de cada alimento en todo el plan."""
    total: dict[int, float] = {}
    filas = db.execute(select(ComidaPlanificada.tamano, Preparacion.porciones, Ingrediente.alimento_id,
                              Ingrediente.cantidad_g)
                       .join(Preparacion, ComidaPlanificada.preparacion_id == Preparacion.id)
                       .join(Ingrediente, Ingrediente.preparacion_id == Preparacion.id)
                       .where(ComidaPlanificada.plan_id == plan.id))
    for tamano, porciones, alimento_id, cantidad_g in filas:
        total[alimento_id] = total.get(alimento_id, 0) + cantidad_g / (porciones or 1) * tamano
    return total


def _precio_mayorista(db: Session, precios: Precios, alimento_id: int, mercado: str) -> float | None:
    valores = []
    for eq in db.scalars(select(Equivalencia).where(Equivalencia.alimento_id == alimento_id)):
        p = db.scalar(select(Precio).where(Precio.producto == eq.producto_sisap, Precio.fuente == "mayorista_lima",
                                           Precio.mercado == mercado, Precio.ubigeo == UBIGEO_LIMA,
                                           Precio.fecha >= precios.hoy - timedelta(days=DIAS_VIGENCIA),
                                           Precio.fecha <= precios.hoy)
                      .order_by(Precio.fecha.desc()).limit(1))
        if p is not None:
            valores.append(p.precio / eq.kg_por_unidad)
    return statistics.median(valores) if valores else None


def lista_de_compras(db: Session, plan: PlanAlimentario, perfil: Perfil) -> dict:
    precios = Precios(db)
    items = []
    for alimento_id, gramos in cantidades_semana(db, plan).items():
        ali = db.get(Alimento, alimento_id)
        item = Item(alimento_id, ali.nombre, gramos / (ali.fraccion_comestible or 1))
        pz = precios.de_alimento(alimento_id)
        item.precio_zona = pz.precio_kg if pz else None
        for m in MERCADOS_ALIMENTOS:
            if (pm := _precio_mayorista(db, precios, alimento_id, m)) is not None:
                item.precios_mayoristas[m] = pm
        items.append(item)

    kg = lambda it: it.gramos_comprar / 1000  # noqa: E731
    con_precio = [it for it in items if it.precio_zona is not None]
    costo_zona = sum(kg(it) * it.precio_zona for it in con_precio)

    ubic = ubicaciones()
    origen = ubic["distritos"].get(perfil.distrito)
    evaluados = []
    for m in MERCADOS_ALIMENTOS:
        comprables = [it for it in con_precio if m in it.precios_mayoristas]
        if not comprables or origen is None or m not in ubic["mercados"]:
            continue
        d = distancia_km(origen, ubic["mercados"][m])
        s_k = (sum(kg(it) * it.precios_mayoristas.get(m, it.precio_zona) for it in con_precio)
               + settings.costo_traslado_km * d)
        evaluados.append({"mercado": m, "distancia_km": round(d, 1), "costo_total": round(s_k, 2),
                          "ahorro": round(costo_zona - s_k, 2), "productos": len(comprables)})
    evaluados.sort(key=lambda e: e["costo_total"])
    mejor = evaluados[0] if evaluados and evaluados[0]["ahorro"] >= settings.umbral_ahorro_semanal else None

    grupos: dict[str, list[dict]] = {}
    for it in sorted(items, key=lambda i: i.alimento):
        lugar = mejor["mercado"] if mejor and mejor["mercado"] in it.precios_mayoristas else ZONA
        precio = it.precios_mayoristas[lugar] if lugar != ZONA else it.precio_zona
        grupos.setdefault(lugar, []).append({
            "alimento": it.alimento, "cantidad_kg": round(kg(it), 3),
            "costo": round(kg(it) * precio, 2) if precio is not None else None,
        })
    return {
        "lugar_sugerido": mejor["mercado"] if mejor else ZONA,
        "costo_zona": round(costo_zona, 2),
        "ahorro_estimado": mejor["ahorro"] if mejor else 0.0,
        "mercados_evaluados": evaluados,
        "grupos": [{"lugar": lugar, "costo": round(sum(i["costo"] or 0 for i in lista), 2), "items": lista}
                   for lugar, lista in sorted(grupos.items(), key=lambda g: g[0] == ZONA)],
        "sin_precio": [it.alimento for it in items if it.precio_zona is None],
        "parametros": {"costo_traslado_km": settings.costo_traslado_km, "umbral_ahorro": settings.umbral_ahorro_semanal},
    }
