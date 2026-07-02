from datetime import datetime, timedelta

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import admin, asesores, auth, clientes
from .core.security import hash_password
from .database import Base, SessionLocal, engine
from .models import Asesor, Cliente, CuentaAhorro, Movimiento, Usuario

app = FastAPI(title="Banco Andino Core Mobile", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(clientes.router)
app.include_router(asesores.router)
app.include_router(admin.router)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        if not session.query(Usuario).first():
            session.add_all([
                Usuario(
                    usuario="12345678",
                    password_hash=hash_password("cliente123"),
                    nombre="Maria Quispe",
                    rol="cliente",
                ),
                Usuario(
                    usuario="A001",
                    password_hash=hash_password("asesor123"),
                    nombre="Carlos Soto",
                    rol="asesor",
                ),
                Usuario(
                    usuario="admin",
                    password_hash=hash_password("admin123"),
                    nombre="Comite Central",
                    rol="admin",
                ),
            ])
            session.flush()

            session.add_all([
                Cliente(
                    usuario_id=1,
                    documento="12345678",
                    telefono="999888777",
                    direccion="Av. Principal 123, Lima",
                    email="maria@email.com",
                ),
                Asesor(
                    usuario_id=2,
                    codigo_empleado="A001",
                    telefono="987654321",
                    zona="Lima Centro",
                ),
            ])
            session.flush()

            session.add_all([
                CuentaAhorro(
                    cliente_id=1,
                    numero_cuenta="001-1234567890",
                    saldo=15000.00,
                    moneda="PEN",
                ),
                CuentaAhorro(
                    cliente_id=1,
                    numero_cuenta="001-0987654321",
                    saldo=500.00,
                    moneda="USD",
                ),
            ])
            session.flush()

            ahora = datetime.utcnow()
            session.add_all([
                Movimiento(cuenta_id=1, tipo="deposito", monto=5000, descripcion="Deposito en ventanilla", fecha=ahora - timedelta(days=30)),
                Movimiento(cuenta_id=1, tipo="deposito", monto=10000, descripcion="Transferencia recibida", fecha=ahora - timedelta(days=15)),
                Movimiento(cuenta_id=1, tipo="retiro", monto=2000, descripcion="Retiro cajero automatico", fecha=ahora - timedelta(days=7)),
                Movimiento(cuenta_id=2, tipo="deposito", monto=500, descripcion="Deposito inicial", fecha=ahora - timedelta(days=60)),
            ])
            session.commit()


@app.get("/salud")
def salud():
    return {"estado": "ok"}
