"""HU12 rutina «si-entonces», HU13 registro de un toque y peso semanal, HU15 progreso, rachas y logros."""
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Usuario
from ..schemas import MomentoEntrada, PesoSemanalEntrada, RegistroComidaEntrada
from ..seguridad import usuario_actual
from ..servicios import habitos as h
from .. import tiempo

router = APIRouter(prefix="/api/habitos", tags=["HU12–HU15 hábitos"])


def _logros_nuevos(db: Session, usuario_id: int, hoy: date) -> list[str]:
    return [h.nombre_logro(c) for c in h.actualizar_logros(db, usuario_id, hoy)]


@router.get("/momentos")
def ver_momentos(usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    return {"opciones": h.OPCIONES_MOMENTO, "momentos": h.momentos(db, usuario.id)}


@router.put("/momentos")
def guardar_momentos(datos: list[MomentoEntrada], usuario: Usuario = Depends(usuario_actual),
                     db: Session = Depends(get_db)):
    tipos = [d.tipo_comida for d in datos]
    if len(set(tipos)) != len(tipos):
        raise HTTPException(422, "Cada comida debe aparecer una sola vez")
    h.guardar_momentos(db, usuario.id, [d.model_dump() for d in datos])
    return {"momentos": h.momentos(db, usuario.id),
            "logros_nuevos": _logros_nuevos(db, usuario.id, tiempo.ahora().date())}


def _dia(db: Session, usuario_id: int, fecha: date, etiqueta: str, hoy: date, rutina: dict) -> dict | None:
    comidas = h.comidas_de_fecha(db, usuario_id, fecha)
    if not comidas:
        return None
    registros = h.registros_de_fecha(db, usuario_id, fecha)
    salida = []
    for tipo, (c, nombre) in sorted(comidas.items(), key=lambda kv: rutina[kv[0]]["hora"]):
        m = rutina[tipo]
        reg = registros.get(tipo)
        salida.append({
            "tipo_comida": tipo, "preparacion_id": c.preparacion_id, "preparacion": nombre, "tamano": c.tamano,
            "energia_kcal": round(c.energia_kcal), "hora": m["hora"], "momento": m["momento"],
            "frase": h.frase_si_entonces(m["momento"], tipo, nombre) if m["momento"] else None,
            "cumplida": reg is not None, "puede_deshacer": reg is not None and h.puede_deshacer(reg, hoy)})
    return {"fecha": fecha, "etiqueta": etiqueta, "comidas": salida,
            "cumplidas": len(registros), "planificadas": len(comidas)}


@router.get("/hoy")
def hoy(usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    momento = tiempo.ahora()
    dia = momento.date()
    rutina = {m["tipo_comida"]: m for m in h.momentos(db, usuario.id)}
    dias = [d for d in (_dia(db, usuario.id, dia, "Hoy", dia, rutina),
                        _dia(db, usuario.id, dia - timedelta(days=h.DIAS_REGISTRO_ATRASADO), "Ayer", dia, rutina))
            if d is not None]
    fechas = h.fechas_con_registro(db, usuario.id)
    return {"fecha": dia, "dias": dias, "rutina_definida": all(m["definido"] for m in rutina.values()),
            "reenganche": h.mensaje_reenganche(db, usuario.id, dia, f"{momento:%H:%M}"),
            "racha": h.racha(fechas, dia), "registro_hoy": dia in fechas,
            "peso": h.estado_peso(db, usuario.id, dia)}


@router.post("/registros", status_code=status.HTTP_201_CREATED)
def registrar(datos: RegistroComidaEntrada, usuario: Usuario = Depends(usuario_actual),
              db: Session = Depends(get_db)):
    try:
        h.registrar_comida(db, usuario.id, datos.fecha, datos.tipo_comida)
    except h.RegistroNoPermitido as e:
        raise HTTPException(422, str(e)) from e
    dia = tiempo.ahora().date()
    return {"racha": h.racha(h.fechas_con_registro(db, usuario.id), dia),
            "logros_nuevos": _logros_nuevos(db, usuario.id, dia)}


@router.delete("/registros/{fecha}/{tipo_comida}", status_code=status.HTTP_204_NO_CONTENT)
def deshacer(fecha: date, tipo_comida: str, usuario: Usuario = Depends(usuario_actual),
             db: Session = Depends(get_db)):
    try:
        h.deshacer_registro(db, usuario.id, fecha, tipo_comida)
    except h.RegistroNoPermitido as e:
        raise HTTPException(422, str(e)) from e
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/peso", status_code=status.HTTP_201_CREATED)
def peso(datos: PesoSemanalEntrada, usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    dia = tiempo.ahora().date()
    r = h.registrar_peso(db, usuario.id, datos.peso_kg, datos.confirmar, dia)
    if r.requiere_confirmacion:
        raise HTTPException(status.HTTP_409_CONFLICT, {"mensaje": r.mensaje, "requiere_confirmacion": True})
    if not r.registrado:
        raise HTTPException(422, r.mensaje)
    return {"peso": h.estado_peso(db, usuario.id, dia), "logros_nuevos": _logros_nuevos(db, usuario.id, dia)}


@router.get("/progreso")
def progreso(usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    return h.progreso(db, usuario.id, tiempo.ahora().date())
