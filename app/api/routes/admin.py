from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ...core.security import hash_password
from ...database import get_db
from ...models import Asesor, Cliente, Credito, Notificacion, Solicitud, SyncLog, SyncOutbox, Usuario
from ...schemas import (
    CreditoOut,
    DecisionIn,
    NotificacionOut,
    ReporteCreditos,
    ReporteSolicitudes,
    SolicitudOut,
    UsuarioCreateIn,
    UsuarioOut,
)
from ...services import CreditoService, SyncService
from ..dependencies import require_roles

router = APIRouter(prefix="/admin", tags=["Administracion"])


def _sol_out(s: Solicitud) -> SolicitudOut:
    return SolicitudOut(
        id=s.id, expediente=s.expediente, cliente_id=s.cliente_id, monto=s.monto,
        plazo_meses=s.plazo_meses, destino=s.destino, estado=s.estado,
        observacion=s.observacion, ingreso=s.ingreso, gasto=s.gasto,
        buro=s.buro, monto_aprobado=s.monto_aprobado,
    )


@router.get("/solicitudes")
def listar_solicitudes(
    user=Depends(require_roles("admin", "supervisor")),
    session: Session = Depends(get_db),
    estado: str | None = Query(None),
    busqueda: str | None = Query(None),
):
    q = session.query(Solicitud)
    if estado:
        q = q.filter(Solicitud.estado == estado)
    if busqueda:
        like = f"%{busqueda}%"
        q = q.filter(Solicitud.expediente.ilike(like))
    items = q.order_by(Solicitud.id.desc()).all()
    return [_sol_out(x) for x in items]


@router.get("/solicitudes/{solicitud_id}")
def detalle_solicitud(
    solicitud_id: int,
    user=Depends(require_roles("admin", "supervisor")),
    session: Session = Depends(get_db),
):
    item = session.get(Solicitud, solicitud_id)
    if not item:
        raise HTTPException(404, "Solicitud no encontrada")
    return _sol_out(item)


@router.put("/solicitudes/{solicitud_id}/decision")
def decidir_solicitud(
    solicitud_id: int, data: DecisionIn,
    user=Depends(require_roles("admin")),
    session: Session = Depends(get_db),
):
    item = session.get(Solicitud, solicitud_id)
    if not item:
        raise HTTPException(404, "Solicitud no encontrada")
    if item.estado not in ("recibido_comite", "en_evaluacion"):
        raise HTTPException(409, "La solicitud no esta lista para comite")
    item.estado = data.decision
    item.observacion = data.observacion
    item.monto_aprobado = data.monto_aprobado or (item.monto if data.decision == "aprobado" else None)
    session.add(
        Notificacion(
            usuario_id=item.cliente_id, titulo=f"Solicitud {data.decision}",
            mensaje=f"Tu expediente {item.expediente} fue {data.decision}. Ver detalle en la app.",
            tipo=data.decision, enlace=f"/solicitudes/{item.id}",
        )
    )
    sync = SyncService(session)
    sync.enqueue("solicitudes_credito", data.decision, {"id": item.id, "expediente": item.expediente})
    session.commit()
    return _sol_out(item)


@router.post("/solicitudes/{solicitud_id}/desembolso", status_code=status.HTTP_201_CREATED)
def desembolsar_solicitud(
    solicitud_id: int,
    user=Depends(require_roles("admin")),
    session: Session = Depends(get_db),
):
    item = session.get(Solicitud, solicitud_id)
    if not item or item.estado not in ("aprobado", "condicionado"):
        raise HTTPException(409, "La solicitud no esta aprobada")
    if session.query(Credito).filter(Credito.solicitud_id == item.id).first():
        raise HTTPException(409, "Credito ya desembolsado")
    service = CreditoService(session)
    credito, cuotas = service.desembolsar(item)
    session.add(
        Notificacion(
            usuario_id=item.cliente_id, titulo="Credito desembolsado",
            mensaje=f"Tu credito de S/ {credito.monto} fue desembolsado. Revisa tu cronograma.",
            tipo="exito", enlace=f"/creditos/{credito.id}",
        )
    )
    sync = SyncService(session)
    sync.enqueue("creditos", "desembolso", {"credito_id": credito.id, "monto": credito.monto})
    sync.procesar_pendientes()
    session.commit()
    return {
        "credito_id": credito.id, "estado": item.estado,
        "monto": credito.monto, "cuota": credito.cuota, "cuotas_programadas": len(cuotas),
    }


@router.get("/reportes/solicitudes")
def reporte_solicitudes(
    user=Depends(require_roles("admin", "supervisor")),
    session: Session = Depends(get_db),
):
    total = session.query(Solicitud).count()
    pendientes = session.query(Solicitud).filter(Solicitud.estado == "enviado").count()
    en_evaluacion = session.query(Solicitud).filter(Solicitud.estado == "en_evaluacion").count()
    en_comite = session.query(Solicitud).filter(Solicitud.estado == "recibido_comite").count()
    aprobados = session.query(Solicitud).filter(Solicitud.estado == "aprobado").count()
    rechazados = session.query(Solicitud).filter(Solicitud.estado == "rechazado").count()
    desembolsados = session.query(Solicitud).filter(Solicitud.estado == "desembolsado").count()
    return ReporteSolicitudes(
        total=total, pendientes=pendientes, en_evaluacion=en_evaluacion,
        en_comite=en_comite, aprobados=aprobados, rechazados=rechazados, desembolsados=desembolsados,
    )


@router.get("/reportes/creditos")
def reporte_creditos(
    user=Depends(require_roles("admin", "supervisor")),
    session: Session = Depends(get_db),
):
    creditos = session.query(Credito).all()
    total = len(creditos)
    monto_total = sum(c.monto for c in creditos)
    saldo_pendiente = sum(c.saldo for c in creditos)
    return ReporteCreditos(
        total_creditos=total, monto_total=round(monto_total, 2),
        monto_desembolsado=round(monto_total - saldo_pendiente, 2),
        saldo_pendiente=round(saldo_pendiente, 2),
    )


@router.get("/usuarios")
def listar_usuarios(
    user=Depends(require_roles("admin")),
    session: Session = Depends(get_db),
):
    usuarios = session.query(Usuario).order_by(Usuario.id).all()
    return [UsuarioOut(id=u.id, usuario=u.usuario, nombre=u.nombre, rol=u.rol) for u in usuarios]


@router.post("/usuarios", status_code=status.HTTP_201_CREATED)
def crear_usuario(
    data: UsuarioCreateIn,
    user=Depends(require_roles("admin")),
    session: Session = Depends(get_db),
):
    existe = session.query(Usuario).filter(Usuario.usuario == data.usuario).first()
    if existe:
        raise HTTPException(409, "El usuario ya existe")
    nuevo = Usuario(usuario=data.usuario, password_hash=hash_password(data.password), nombre=data.nombre, rol=data.rol)
    session.add(nuevo)
    session.flush()
    if data.rol == "cliente":
        session.add(Cliente(usuario_id=nuevo.id, documento=data.documento or data.usuario, telefono=data.telefono or "", direccion=data.direccion or "", email=data.email or ""))
    elif data.rol == "asesor":
        session.add(Asesor(usuario_id=nuevo.id, codigo_empleado=data.codigo_empleado or data.usuario, telefono=data.telefono or "", zona=data.zona or ""))
    session.commit()
    return UsuarioOut(id=nuevo.id, usuario=nuevo.usuario, nombre=nuevo.nombre, rol=nuevo.rol)


@router.put("/usuarios/{usuario_id}")
def actualizar_usuario(
    usuario_id: int, data: UsuarioCreateIn,
    user=Depends(require_roles("admin")),
    session: Session = Depends(get_db),
):
    item = session.get(Usuario, usuario_id)
    if not item:
        raise HTTPException(404, "Usuario no encontrado")
    item.nombre = data.nombre
    if data.password:
        item.password_hash = hash_password(data.password)
    session.commit()
    return UsuarioOut(id=item.id, usuario=item.usuario, nombre=item.nombre, rol=item.rol)
