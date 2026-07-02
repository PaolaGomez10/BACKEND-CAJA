from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario: Mapped[str] = mapped_column(String(20), unique=True)
    password_hash: Mapped[str]
    nombre: Mapped[str]
    rol: Mapped[str]
    intentos: Mapped[int] = mapped_column(default=0)
    bloqueado_hasta: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    cliente: Mapped["Cliente | None"] = relationship(back_populates="usuario", uselist=False)
    asesor: Mapped["Asesor | None"] = relationship(back_populates="usuario", uselist=False)


class Cliente(Base):
    __tablename__ = "clientes"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), unique=True)
    documento: Mapped[str] = mapped_column(String(20))
    telefono: Mapped[str] = mapped_column(String(15))
    direccion: Mapped[str] = mapped_column(String(200))
    email: Mapped[str] = mapped_column(String(100))

    usuario: Mapped["Usuario"] = relationship(back_populates="cliente")


class Asesor(Base):
    __tablename__ = "asesores"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), unique=True)
    codigo_empleado: Mapped[str] = mapped_column(String(20))
    telefono: Mapped[str] = mapped_column(String(15))
    zona: Mapped[str] = mapped_column(String(100))

    usuario: Mapped["Usuario"] = relationship(back_populates="asesor")


class CuentaAhorro(Base):
    __tablename__ = "cuentas_ahorro"

    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    numero_cuenta: Mapped[str] = mapped_column(String(30), unique=True)
    saldo: Mapped[float] = mapped_column(Float, default=0)
    moneda: Mapped[str] = mapped_column(String(3), default="PEN")

    movimientos: Mapped[list["Movimiento"]] = relationship(back_populates="cuenta", order_by="Movimiento.fecha.desc()")


class Movimiento(Base):
    __tablename__ = "movimientos"

    id: Mapped[int] = mapped_column(primary_key=True)
    cuenta_id: Mapped[int] = mapped_column(ForeignKey("cuentas_ahorro.id"))
    tipo: Mapped[str] = mapped_column(String(30))
    monto: Mapped[float] = mapped_column(Float)
    descripcion: Mapped[str] = mapped_column(String(200))
    fecha: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    cuenta: Mapped["CuentaAhorro"] = relationship(back_populates="movimientos")


class Solicitud(Base):
    __tablename__ = "solicitudes_credito"

    id: Mapped[int] = mapped_column(primary_key=True)
    expediente: Mapped[str] = mapped_column(String(30), unique=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    monto: Mapped[float] = mapped_column(Float)
    plazo_meses: Mapped[int]
    destino: Mapped[str]
    estado: Mapped[str] = mapped_column(default="enviado")
    observacion: Mapped[str] = mapped_column(default="")
    latitud: Mapped[float | None] = mapped_column(nullable=True)
    longitud: Mapped[float | None] = mapped_column(nullable=True)
    ingreso: Mapped[float | None] = mapped_column(nullable=True)
    gasto: Mapped[float | None] = mapped_column(nullable=True)
    buro: Mapped[str | None] = mapped_column(nullable=True)
    monto_aprobado: Mapped[float | None] = mapped_column(nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    documentos: Mapped[list["DocumentoSolicitud"]] = relationship(back_populates="solicitud")
    firma: Mapped["FirmaDigital | None"] = relationship(back_populates="solicitud", uselist=False)


class DocumentoSolicitud(Base):
    __tablename__ = "documentos_solicitud"

    id: Mapped[int] = mapped_column(primary_key=True)
    solicitud_id: Mapped[int] = mapped_column(ForeignKey("solicitudes_credito.id"))
    nombre: Mapped[str] = mapped_column(String(100))
    tipo: Mapped[str] = mapped_column(String(30))
    archivo_base64: Mapped[str] = mapped_column(Text)

    solicitud: Mapped["Solicitud"] = relationship(back_populates="documentos")


class FirmaDigital(Base):
    __tablename__ = "firmas"

    id: Mapped[int] = mapped_column(primary_key=True)
    solicitud_id: Mapped[int] = mapped_column(ForeignKey("solicitudes_credito.id"), unique=True)
    firma_base64: Mapped[str] = mapped_column(Text)

    solicitud: Mapped["Solicitud"] = relationship(back_populates="firma")


class Credito(Base):
    __tablename__ = "creditos"

    id: Mapped[int] = mapped_column(primary_key=True)
    solicitud_id: Mapped[int] = mapped_column(ForeignKey("solicitudes_credito.id"), unique=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    monto: Mapped[float]
    tea: Mapped[float] = mapped_column(default=0.4092)
    plazo_meses: Mapped[int]
    cuota: Mapped[float]
    saldo: Mapped[float]

    cronograma: Mapped[list["CronogramaPago"]] = relationship(back_populates="credito", order_by="CronogramaPago.cuota_nro")


class CronogramaPago(Base):
    __tablename__ = "cronograma_pagos"

    id: Mapped[int] = mapped_column(primary_key=True)
    credito_id: Mapped[int] = mapped_column(ForeignKey("creditos.id"))
    cuota_nro: Mapped[int]
    fecha_vencimiento: Mapped[date] = mapped_column(Date)
    monto_cuota: Mapped[float] = mapped_column(Float)
    capital: Mapped[float] = mapped_column(Float)
    interes: Mapped[float] = mapped_column(Float)
    saldo: Mapped[float] = mapped_column(Float)

    credito: Mapped["Credito"] = relationship(back_populates="cronograma")


class SyncOutbox(Base):
    __tablename__ = "sync_outbox"

    id: Mapped[int] = mapped_column(primary_key=True)
    entidad: Mapped[str] = mapped_column(String(50))
    operacion: Mapped[str] = mapped_column(String(20))
    payload: Mapped[str] = mapped_column(Text)
    estado: Mapped[str] = mapped_column(String(20), default="pendiente")
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SyncLog(Base):
    __tablename__ = "sync_log"

    id: Mapped[int] = mapped_column(primary_key=True)
    entidad: Mapped[str] = mapped_column(String(50))
    operacion: Mapped[str] = mapped_column(String(20))
    resultado: Mapped[str] = mapped_column(String(20))
    detalle: Mapped[str] = mapped_column(String(200))
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Notificacion(Base):
    __tablename__ = "notificaciones"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    titulo: Mapped[str] = mapped_column(String(100))
    mensaje: Mapped[str] = mapped_column(String(300))
    tipo: Mapped[str] = mapped_column(String(30), default="info")
    leido: Mapped[bool] = mapped_column(default=False)
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    enlace: Mapped[str | None] = mapped_column(String(100), nullable=True)
