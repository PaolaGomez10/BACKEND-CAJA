from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


class LoginIn(BaseModel):
    usuario: str
    password: str


class SolicitudIn(BaseModel):
    monto: float = Field(gt=0, le=100000)
    plazo_meses: int = Field(ge=3, le=36)
    destino: str = Field(min_length=3)


class SolicitudOut(BaseModel):
    id: int
    expediente: str
    cliente_id: int
    monto: float
    plazo_meses: int
    destino: str
    estado: str
    observacion: str
    ingreso: float | None = None
    gasto: float | None = None
    buro: str | None = None
    monto_aprobado: float | None = None


class VisitaIn(BaseModel):
    observacion: str
    latitud: float
    longitud: float


class EvaluacionIn(BaseModel):
    ingreso: float = Field(gt=0)
    gasto: float = Field(ge=0)


class DecisionIn(BaseModel):
    decision: Literal["aprobado", "condicionado", "rechazado"]
    monto_aprobado: float | None = None
    observacion: str = ""


class CreditoOut(BaseModel):
    id: int
    monto: float
    cuota: float
    saldo: float
    plazo_meses: int
    tea: float


class ClienteOut(BaseModel):
    id: int
    documento: str
    nombre: str
    telefono: str
    direccion: str
    email: str


class AsesorOut(BaseModel):
    id: int
    codigo_empleado: str
    nombre: str
    telefono: str
    zona: str


class CuentaOut(BaseModel):
    id: int
    numero_cuenta: str
    saldo: float
    moneda: str


class MovimientoOut(BaseModel):
    id: int
    tipo: str
    monto: float
    descripcion: str
    fecha: datetime


class CronogramaOut(BaseModel):
    cuota_nro: int
    fecha_vencimiento: date
    monto_cuota: float
    capital: float
    interes: float
    saldo: float


class DocumentoIn(BaseModel):
    nombre: str
    tipo: str
    archivo_base64: str


class FirmaIn(BaseModel):
    firma_base64: str


class ReporteSolicitudes(BaseModel):
    total: int
    pendientes: int
    en_evaluacion: int
    en_comite: int
    aprobados: int
    rechazados: int
    desembolsados: int


class ReporteCreditos(BaseModel):
    total_creditos: int
    monto_total: float
    monto_desembolsado: float
    saldo_pendiente: float


class SimularIn(BaseModel):
    monto: float = Field(gt=0, le=100000)
    plazo_meses: int = Field(ge=3, le=36)
    tea: float = Field(default=0.4092, ge=0, le=1)


class SimularCuota(BaseModel):
    cuota_nro: int
    monto_cuota: float
    capital: float
    interes: float
    saldo: float


class SimularOut(BaseModel):
    cuota_mensual: float
    tea: float
    tem: float
    total_intereses: float
    total_pagar: float
    cronograma: list[SimularCuota]


class NotificacionOut(BaseModel):
    id: int
    titulo: str
    mensaje: str
    tipo: str
    leido: bool
    creado_en: datetime
    enlace: str | None = None


class UsuarioOut(BaseModel):
    id: int
    usuario: str
    nombre: str
    rol: str


class UsuarioCreateIn(BaseModel):
    usuario: str = Field(min_length=3, max_length=20)
    password: str = Field(min_length=6)
    nombre: str = Field(min_length=3)
    rol: Literal["cliente", "asesor", "supervisor", "admin"]
    documento: str | None = None
    telefono: str | None = None
    direccion: str | None = None
    email: str | None = None
    codigo_empleado: str | None = None
    zona: str | None = None
