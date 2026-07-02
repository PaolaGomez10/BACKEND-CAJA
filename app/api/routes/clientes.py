from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ...database import get_db
from ...models import Credito, CronogramaPago, CuentaAhorro, Movimiento, Notificacion, Solicitud
from ...schemas import (
    ClienteOut,
    CreditoOut,
    CronogramaOut,
    CuentaOut,
    MovimientoOut,
    NotificacionOut,
    SolicitudIn,
    SolicitudOut,
)
from ..dependencies import require_roles

router = APIRouter(prefix="/cliente", tags=["Clientes"])


def _sol_out(s: Solicitud) -> SolicitudOut:
    return SolicitudOut(
        id=s.id,
        expediente=s.expediente,
        cliente_id=s.cliente_id,
        monto=s.monto,
        plazo_meses=s.plazo_meses,
        destino=s.destino,
        estado=s.estado,
        observacion=s.observacion,
        ingreso=s.ingreso,
        gasto=s.gasto,
        buro=s.buro,
        monto_aprobado=s.monto_aprobado,
    )


@router.get("/perfil")
def mi_perfil(
    user=Depends(require_roles("cliente")),
    session: Session = Depends(get_db),
):
    from ...models import Cliente

    cliente = session.query(Cliente).filter(Cliente.usuario_id == user.id).first()
    if not cliente:
        raise HTTPException(404, "Perfil no encontrado")
    return ClienteOut(
        id=cliente.id,
        documento=cliente.documento,
        nombre=user.nombre,
        telefono=cliente.telefono,
        direccion=cliente.direccion,
        email=cliente.email,
    )


@router.get("/cuentas")
def mis_cuentas(
    user=Depends(require_roles("cliente")),
    session: Session = Depends(get_db),
):
    cuentas = session.query(CuentaAhorro).filter(CuentaAhorro.cliente_id == user.id).all()
    return [
        CuentaOut(id=c.id, numero_cuenta=c.numero_cuenta, saldo=c.saldo, moneda=c.moneda)
        for c in cuentas
    ]


@router.get("/cuentas/{cuenta_id}/movimientos")
def mis_movimientos(
    cuenta_id: int,
    user=Depends(require_roles("cliente")),
    session: Session = Depends(get_db),
):
    cuenta = session.get(CuentaAhorro, cuenta_id)
    if not cuenta or cuenta.cliente_id != user.id:
        raise HTTPException(404, "Cuenta no encontrada")
    movs = session.query(Movimiento).filter(Movimiento.cuenta_id == cuenta_id).all()
    return [
        MovimientoOut(id=m.id, tipo=m.tipo, monto=m.monto, descripcion=m.descripcion, fecha=m.fecha)
        for m in movs
    ]


@router.post("/solicitudes", status_code=status.HTTP_201_CREATED)
def crear_solicitud(
    data: SolicitudIn,
    user=Depends(require_roles("cliente")),
    session: Session = Depends(get_db),
):
    item = Solicitud(expediente="PENDIENTE", cliente_id=user.id, **data.model_dump())
    session.add(item)
    session.flush()
    item.expediente = f"AND-{datetime.utcnow():%Y%m%d}-{item.id:05d}"
    session.add(
        Notificacion(
            usuario_id=user.id,
            titulo="Solicitud creada",
            mensaje=f"Tu expediente {item.expediente} fue enviado al banco.",
            tipo="exito",
            enlace=f"/solicitudes/{item.id}",
        )
    )
    session.commit()
    session.refresh(item)
    return _sol_out(item)


@router.get("/solicitudes")
def mis_solicitudes(
    user=Depends(require_roles("cliente")),
    session: Session = Depends(get_db),
):
    items = (
        session.query(Solicitud)
        .filter(Solicitud.cliente_id == user.id)
        .order_by(Solicitud.id.desc())
        .all()
    )
    return [_sol_out(x) for x in items]


@router.get("/solicitudes/{solicitud_id}")
def detalle_solicitud(
    solicitud_id: int,
    user=Depends(require_roles("cliente")),
    session: Session = Depends(get_db),
):
    item = session.get(Solicitud, solicitud_id)
    if not item or item.cliente_id != user.id:
        raise HTTPException(404, "Solicitud no encontrada")
    return _sol_out(item)


@router.get("/creditos")
def mis_creditos(
    user=Depends(require_roles("cliente")),
    session: Session = Depends(get_db),
):
    items = session.query(Credito).filter(Credito.cliente_id == user.id).all()
    return [
        CreditoOut(id=x.id, monto=x.monto, cuota=x.cuota, saldo=x.saldo, plazo_meses=x.plazo_meses, tea=x.tea)
        for x in items
    ]


@router.get("/creditos/{credito_id}")
def detalle_credito(
    credito_id: int,
    user=Depends(require_roles("cliente")),
    session: Session = Depends(get_db),
):
    credito = session.get(Credito, credito_id)
    if not credito or credito.cliente_id != user.id:
        raise HTTPException(404, "Credito no encontrado")
    return CreditoOut(
        id=credito.id, monto=credito.monto, cuota=credito.cuota, saldo=credito.saldo,
        plazo_meses=credito.plazo_meses, tea=credito.tea,
    )


@router.get("/creditos/{credito_id}/cronograma")
def cronograma_credito(
    credito_id: int,
    user=Depends(require_roles("cliente")),
    session: Session = Depends(get_db),
):
    credito = session.get(Credito, credito_id)
    if not credito or credito.cliente_id != user.id:
        raise HTTPException(404, "Credito no encontrado")
    cuotas = (
        session.query(CronogramaPago)
        .filter(CronogramaPago.credito_id == credito_id)
        .order_by(CronogramaPago.cuota_nro)
        .all()
    )
    return [
        CronogramaOut(
            cuota_nro=c.cuota_nro, fecha_vencimiento=c.fecha_vencimiento,
            monto_cuota=c.monto_cuota, capital=c.capital, interes=c.interes, saldo=c.saldo,
        )
        for c in cuotas
    ]


@router.get("/notificaciones")
def mis_notificaciones(
    user=Depends(require_roles("cliente")),
    session: Session = Depends(get_db),
    solo_no_leidas: bool = Query(False, alias="no_leidas"),
):
    q = session.query(Notificacion).filter(Notificacion.usuario_id == user.id)
    if solo_no_leidas:
        q = q.filter(Notificacion.leido == False)
    items = q.order_by(Notificacion.id.desc()).limit(50).all()
    return [
        NotificacionOut(
            id=n.id, titulo=n.titulo, mensaje=n.mensaje, tipo=n.tipo,
            leido=n.leido, creado_en=n.creado_en, enlace=n.enlace,
        )
        for n in items
    ]


@router.get("/notificaciones/no-leidas-count")
def notificaciones_no_leidas_count(
    user=Depends(require_roles("cliente")),
    session: Session = Depends(get_db),
):
    count = (
        session.query(Notificacion)
        .filter(Notificacion.usuario_id == user.id, Notificacion.leido == False)
        .count()
    )
    return {"count": count}


@router.put("/notificaciones/{notificacion_id}/leer")
def marcar_notificacion_leida(
    notificacion_id: int,
    user=Depends(require_roles("cliente")),
    session: Session = Depends(get_db),
):
    item = session.get(Notificacion, notificacion_id)
    if not item or item.usuario_id != user.id:
        raise HTTPException(404, "Notificacion no encontrada")
    item.leido = True
    session.commit()
    return {"mensaje": "Notificacion marcada como leida"}
