from math import pow

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ...database import get_db
from ...models import Cliente, Credito, DocumentoSolicitud, FirmaDigital, Notificacion, Solicitud, Usuario
from ...schemas import (
    ClienteOut,
    DocumentoIn,
    EvaluacionIn,
    FirmaIn,
    ReporteSolicitudes,
    SimularIn,
    SimularOut,
    SimularCuota,
    SolicitudOut,
    VisitaIn,
)
from ...services import BuroService, CreditoService, SyncService
from ..dependencies import require_roles

router = APIRouter(prefix="/asesor", tags=["Fuerza de Ventas"])


def _sol_out(s: Solicitud) -> SolicitudOut:
    return SolicitudOut(
        id=s.id, expediente=s.expediente, cliente_id=s.cliente_id, monto=s.monto,
        plazo_meses=s.plazo_meses, destino=s.destino, estado=s.estado,
        observacion=s.observacion, ingreso=s.ingreso, gasto=s.gasto,
        buro=s.buro, monto_aprobado=s.monto_aprobado,
    )


@router.get("/cartera")
def cartera(
    user=Depends(require_roles("asesor", "supervisor")),
    session: Session = Depends(get_db),
    estado: str | None = Query(None),
    busqueda: str | None = Query(None),
):
    q = session.query(Solicitud).filter(
        Solicitud.estado.in_(["enviado", "en_evaluacion", "condicionado"])
    )
    if estado:
        q = q.filter(Solicitud.estado == estado)
    if busqueda:
        like = f"%{busqueda}%"
        q = q.join(Usuario, Solicitud.cliente_id == Usuario.id).filter(
            Usuario.nombre.ilike(like) | Solicitud.expediente.ilike(like)
        )
    items = q.order_by(Solicitud.id.desc()).all()
    return [_sol_out(x) for x in items]


@router.get("/cartera/todos")
def cartera_todos(
    user=Depends(require_roles("asesor", "supervisor")),
    session: Session = Depends(get_db),
    estado: str | None = Query(None),
    busqueda: str | None = Query(None),
):
    q = session.query(Solicitud)
    if estado:
        q = q.filter(Solicitud.estado == estado)
    if busqueda:
        like = f"%{busqueda}%"
        q = q.join(Usuario, Solicitud.cliente_id == Usuario.id).filter(
            Usuario.nombre.ilike(like) | Solicitud.expediente.ilike(like)
        )
    items = q.order_by(Solicitud.id.desc()).all()
    return [_sol_out(x) for x in items]


@router.get("/clientes/{cliente_id}")
def ficha_cliente(
    cliente_id: int,
    user=Depends(require_roles("asesor", "supervisor")),
    session: Session = Depends(get_db),
):
    cliente = session.query(Cliente).filter(Cliente.usuario_id == cliente_id).first()
    if not cliente:
        raise HTTPException(404, "Cliente no encontrado")
    usuario = session.get(Usuario, cliente_id)
    return ClienteOut(
        id=cliente.id, documento=cliente.documento,
        nombre=usuario.nombre if usuario else "N/A",
        telefono=cliente.telefono, direccion=cliente.direccion, email=cliente.email,
    )


@router.put("/solicitudes/{solicitud_id}/visita")
def registrar_visita(
    solicitud_id: int, data: VisitaIn,
    user=Depends(require_roles("asesor")),
    session: Session = Depends(get_db),
):
    item = session.get(Solicitud, solicitud_id)
    if not item:
        raise HTTPException(404, "Solicitud no encontrada")
    item.observacion = data.observacion
    item.latitud = data.latitud
    item.longitud = data.longitud
    item.estado = "en_evaluacion"
    session.commit()
    return _sol_out(item)


@router.put("/solicitudes/{solicitud_id}/evaluacion")
def evaluar_solicitud(
    solicitud_id: int, data: EvaluacionIn,
    user=Depends(require_roles("asesor")),
    session: Session = Depends(get_db),
):
    item = session.get(Solicitud, solicitud_id)
    if not item:
        raise HTTPException(404, "Solicitud no encontrada")
    item.ingreso = data.ingreso
    item.gasto = data.gasto
    item.buro = BuroService.consultar(str(item.cliente_id))
    session.commit()
    capacidad = max(0, (data.ingreso - data.gasto) * 0.35)
    cuota_estimada = item.monto / item.plazo_meses
    return {
        **_sol_out(item).model_dump(),
        "capacidad_cuota": round(capacidad, 2),
        "resultado": "viable" if capacidad > cuota_estimada else "observar",
    }


@router.put("/solicitudes/{solicitud_id}/documentos")
def subir_documentos(
    solicitud_id: int, data: list[DocumentoIn],
    user=Depends(require_roles("asesor")),
    session: Session = Depends(get_db),
):
    item = session.get(Solicitud, solicitud_id)
    if not item:
        raise HTTPException(404, "Solicitud no encontrada")
    for doc in data:
        session.add(DocumentoSolicitud(solicitud_id=solicitud_id, nombre=doc.nombre, tipo=doc.tipo, archivo_base64=doc.archivo_base64))
    session.commit()
    return {"mensaje": f"{len(data)} documento(s) registrado(s)"}


@router.put("/solicitudes/{solicitud_id}/firma")
def registrar_firma(
    solicitud_id: int, data: FirmaIn,
    user=Depends(require_roles("asesor")),
    session: Session = Depends(get_db),
):
    item = session.get(Solicitud, solicitud_id)
    if not item:
        raise HTTPException(404, "Solicitud no encontrada")
    existing = session.query(FirmaDigital).filter(FirmaDigital.solicitud_id == solicitud_id).first()
    if existing:
        existing.firma_base64 = data.firma_base64
    else:
        session.add(FirmaDigital(solicitud_id=solicitud_id, firma_base64=data.firma_base64))
    session.commit()
    return {"mensaje": "Firma registrada"}


@router.put("/solicitudes/{solicitud_id}/enviar-comite")
def enviar_a_comite(
    solicitud_id: int,
    user=Depends(require_roles("asesor")),
    session: Session = Depends(get_db),
):
    item = session.get(Solicitud, solicitud_id)
    if not item:
        raise HTTPException(404, "Solicitud no encontrada")
    if item.ingreso is None or item.latitud is None:
        raise HTTPException(409, "Falta registrar visita o evaluacion")
    item.estado = "recibido_comite"
    session.commit()
    return _sol_out(item)


@router.post("/simular")
def simular_credito(data: SimularIn):
    tem = pow(1 + data.tea, 1 / 12) - 1
    cuota = data.monto * tem / (1 - pow(1 + tem, -data.plazo_meses))
    cuota = round(cuota, 2)
    cronograma = []
    saldo = data.monto
    total_intereses = 0
    for i in range(1, data.plazo_meses + 1):
        interes = round(saldo * tem, 2)
        capital = round(cuota - interes, 2)
        saldo = round(saldo - capital, 2)
        if saldo < 0:
            capital += saldo
            cuota = round(capital + interes, 2)
            saldo = 0.0
        total_intereses += interes
        cronograma.append(SimularCuota(cuota_nro=i, monto_cuota=cuota, capital=capital, interes=interes, saldo=saldo))
    return SimularOut(
        cuota_mensual=cuota, tea=data.tea, tem=round(tem, 6),
        total_intereses=round(total_intereses, 2),
        total_pagar=round(data.monto + total_intereses, 2),
        cronograma=cronograma,
    )


@router.post("/solicitudes/{solicitud_id}/desembolso", status_code=201)
def desembolsar_asesor(
    solicitud_id: int,
    user=Depends(require_roles("asesor", "supervisor")),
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
            mensaje=f"Tu credito de S/ {credito.monto} fue desembolsado.",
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


@router.get("/reportes")
def reportes_asesor(
    user=Depends(require_roles("asesor", "supervisor")),
    session: Session = Depends(get_db),
):
    total = session.query(Solicitud).count()
    pendientes = session.query(Solicitud).filter(Solicitud.estado == "enviado").count()
    en_evaluacion = session.query(Solicitud).filter(Solicitud.estado == "en_evaluacion").count()
    en_comite = session.query(Solicitud).filter(Solicitud.estado == "recibido_comite").count()
    aprobados = session.query(Solicitud).filter(Solicitud.estado == "aprobado").count()
    desembolsados = session.query(Solicitud).filter(Solicitud.estado == "desembolsado").count()
    rechazados = session.query(Solicitud).filter(Solicitud.estado == "rechazado").count()
    creditos = session.query(Credito).count()
    return {
        "total": total, "pendientes": pendientes, "en_evaluacion": en_evaluacion,
        "en_comite": en_comite, "aprobados": aprobados, "rechazados": rechazados,
        "desembolsados": desembolsados, "creditos_desembolsados": creditos,
    }
