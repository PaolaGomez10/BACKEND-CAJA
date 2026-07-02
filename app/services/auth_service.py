from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from ..core.config import BLOCK_DURATION_MINUTES, MAX_LOGIN_ATTEMPTS
from ..core.jwt import create_token
from ..core.security import verify_password
from ..models import Usuario


class AuthService:
    def __init__(self, session: Session):
        self.session = session

    def authenticate(self, usuario: str, password: str) -> dict:
        user = (
            self.session.query(Usuario)
            .filter(Usuario.usuario == usuario)
            .first()
        )
        now = datetime.utcnow()

        if user and user.bloqueado_hasta and user.bloqueado_hasta > now:
            raise PermissionError("Usuario bloqueado temporalmente")

        if not user or not verify_password(password, user.password_hash):
            if user:
                user.intentos += 1
                if user.intentos >= MAX_LOGIN_ATTEMPTS:
                    user.bloqueado_hasta = now + timedelta(
                        minutes=BLOCK_DURATION_MINUTES
                    )
                    user.intentos = 0
                self.session.commit()
            raise ValueError("Credenciales incorrectas")

        user.intentos = 0
        user.bloqueado_hasta = None
        self.session.commit()

        token = create_token(user.id, user.rol)
        return {
            "access_token": token,
            "token_type": "bearer",
            "rol": user.rol,
            "nombre": user.nombre,
        }
