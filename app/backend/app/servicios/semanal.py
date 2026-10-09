"""HU16: cada madrugada se genera, con su recalibración, el plan de quienes terminaron su semana y se les avisa."""
import logging
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import tiempo
from ..models import Perfil, PlanAlimentario
from ..routers.cribado import ultimo_cribado
from .recalibracion import siguiente_plan
from .recordatorios import Mensaje, enviar

logger = logging.getLogger(__name__)


def generar_planes_vencidos(db: Session, hoy: date) -> int:
    vencidos = db.scalars(select(PlanAlimentario).where(PlanAlimentario.vigente,
                                                        PlanAlimentario.inicio <= hoy - timedelta(days=7)))
    generados = 0
    for plan in list(vencidos):
        perfil = db.get(Perfil, plan.usuario_id)
        cribado = ultimo_cribado(db, plan.usuario_id)
        if perfil is None or cribado is None or not cribado.apto:
            continue
        try:
            semana = siguiente_plan(db, perfil, hoy)
        except Exception:  # un usuario con problemas no detiene a los demás
            logger.exception("No se pudo generar el plan semanal del usuario %s", plan.usuario_id)
            db.rollback()
            continue
        if semana.plan is None:
            continue
        generados += 1
        cuerpo = semana.recalibracion.mensaje if semana.recalibracion else "Ya puede ver sus comidas de esta semana."
        enviar(db, [Mensaje(plan.usuario_id, "plan_semanal", "Su plan de esta semana está listo", cuerpo,
                            url="/plan")], tiempo.ahora())
    return generados
