"""HU06 y HU08: precio de cada alimento (ADR-003), costo y aporte nutricional de las preparaciones.

- Precio del alimento: precio minorista promedio de Lima del producto SISAP vinculado (últimos 14 días).
  Si no hay, se estima con el precio mayorista × la razón mediana minorista/mayorista de su mercado en
  los últimos 28 días.
- Costo de una preparación (Anexo 3, sección 4.3): c_r = Σ q_ri · p_i / f_i, con q en kg comestibles,
  p en soles por kg comprado y f la fracción comestible.
"""
import re
import statistics
import unicodedata
from dataclasses import dataclass, field
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Alimento, Equivalencia, Ingrediente, Precio, Preparacion
from ..tiempo import hoy as hoy_lima

UBIGEO_LIMA = "150000"
DIAS_VIGENCIA = 14
DIAS_RAZON = 28
MIN_PRODUCTOS_RAZON = 3
GRAMOS_PORCION_FRUTA_VERDURA = 80  # una porción de frutas o verduras (OMS: 5 × 80 g = 400 g)


def normalizar(nombre: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", sin_tildes.lower()).strip()


@dataclass
class PrecioAlimento:
    precio_kg: float
    origen: str  # "minorista" | "estimado desde mayorista"
    productos: list[str]
    fecha: date


class Precios:
    """Calcula y guarda en memoria los precios de una solicitud (evita repetir consultas)."""

    def __init__(self, db: Session, hoy: date | None = None):
        self.db = db
        self.hoy = hoy or hoy_lima()
        self._precios: dict[int, PrecioAlimento | None] = {}
        self._razones: dict[str, float | None] = {}

    def _ultimo(self, producto: str, fuente: str) -> Precio | None:
        return self.db.scalar(
            select(Precio).where(Precio.producto == producto, Precio.fuente == fuente,
                                 Precio.ubigeo == UBIGEO_LIMA,
                                 Precio.fecha >= self.hoy - timedelta(days=DIAS_VIGENCIA),
                                 Precio.fecha <= self.hoy)
            .order_by(Precio.fecha.desc()).limit(1))

    def razon(self, mercado: str) -> float | None:
        """Mediana de precio minorista / mayorista de los productos comunes a Lima y al mercado."""
        if mercado not in self._razones:
            desde = self.hoy - timedelta(days=DIAS_RAZON)

            def medianas(**filtro) -> dict[str, float]:
                filas = self.db.execute(select(Precio.producto, Precio.precio).filter_by(**filtro)
                                        .where(Precio.fecha >= desde, Precio.fecha <= self.hoy)).all()
                por_producto: dict[str, list[float]] = {}
                for producto, precio in filas:
                    por_producto.setdefault(normalizar(producto), []).append(precio)
                return {k: statistics.median(v) for k, v in por_producto.items()}

            minorista = medianas(fuente="minorista_ciudades", ubigeo=UBIGEO_LIMA)
            mayorista = medianas(fuente="mayorista_lima", mercado=mercado)
            razones = [minorista[k] / mayorista[k] for k in minorista.keys() & mayorista.keys() if mayorista[k] > 0]
            self._razones[mercado] = statistics.median(razones) if len(razones) >= MIN_PRODUCTOS_RAZON else None
        return self._razones[mercado]

    def de_alimento(self, alimento_id: int) -> PrecioAlimento | None:
        if alimento_id in self._precios:
            return self._precios[alimento_id]
        equivalencias = self.db.scalars(select(Equivalencia).where(Equivalencia.alimento_id == alimento_id)).all()
        minoristas, estimados = [], []
        for eq in equivalencias:
            p = self._ultimo(eq.producto_sisap, "minorista_ciudades")
            if p is not None:
                minoristas.append((p.precio / eq.kg_por_unidad, eq.producto_sisap, p.fecha))
                continue
            p = self._ultimo(eq.producto_sisap, "mayorista_lima")
            if p is not None and (r := self.razon(p.mercado)) is not None:
                estimados.append((p.precio * r / eq.kg_por_unidad, eq.producto_sisap, p.fecha))
        elegidos, origen = (minoristas, "minorista") if minoristas else (estimados, "estimado desde mayorista")
        resultado = None
        if elegidos:
            resultado = PrecioAlimento(precio_kg=statistics.median(x[0] for x in elegidos), origen=origen,
                                       productos=[x[1] for x in elegidos], fecha=max(x[2] for x in elegidos))
        self._precios[alimento_id] = resultado
        return resultado


@dataclass
class ResumenPreparacion:
    preparacion: Preparacion
    costo_porcion: float | None  # None si algún ingrediente no tiene precio
    energia_kcal: float
    proteinas_g: float
    grasas_g: float
    carbohidratos_g: float
    porciones_fruta_verdura: float
    ingredientes: list[dict] = field(default_factory=list)
    sin_precio: list[str] = field(default_factory=list)


def resumir(db: Session, prep: Preparacion, precios: Precios) -> ResumenPreparacion:
    """Costo y nutrientes por porción de una preparación."""
    filas = db.execute(select(Ingrediente, Alimento).join(Alimento, Ingrediente.alimento_id == Alimento.id)
                       .where(Ingrediente.preparacion_id == prep.id)).all()
    n = prep.porciones or 1
    costo = 0.0
    tot = {"energia_kcal": 0.0, "proteinas_g": 0.0, "grasas_g": 0.0, "carbohidratos_g": 0.0}
    gramos_fyv = 0.0
    ingredientes, sin_precio = [], []
    for ing, ali in filas:
        factor = ing.cantidad_g / 100
        for clave in tot:
            tot[clave] += factor * getattr(ali, clave)
        if ali.fruta_o_verdura:
            gramos_fyv += ing.cantidad_g
        precio = precios.de_alimento(ali.id)
        costo_ing = None
        if precio is None:
            sin_precio.append(ali.nombre)
        else:
            costo_ing = (ing.cantidad_g / 1000) * precio.precio_kg / (ali.fraccion_comestible or 1)
            costo += costo_ing
        ingredientes.append({
            "alimento": ali.nombre, "cantidad_g": round(ing.cantidad_g / n, 1),
            "precio_kg": round(precio.precio_kg, 2) if precio else None,
            "origen_precio": precio.origen if precio else None,
            "costo": round(costo_ing / n, 2) if costo_ing is not None else None,
        })
    return ResumenPreparacion(
        preparacion=prep, costo_porcion=None if sin_precio else costo / n,
        energia_kcal=tot["energia_kcal"] / n, proteinas_g=tot["proteinas_g"] / n, grasas_g=tot["grasas_g"] / n,
        carbohidratos_g=tot["carbohidratos_g"] / n,
        porciones_fruta_verdura=gramos_fyv / GRAMOS_PORCION_FRUTA_VERDURA / n,
        ingredientes=ingredientes, sin_precio=sin_precio,
    )
