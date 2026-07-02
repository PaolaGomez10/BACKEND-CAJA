from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from ..core.jwt import decode_token
from ..database import get_db
from ..models import Usuario

bearer = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    session: Session = Depends(get_db),
) -> Usuario:
    try:
        payload = decode_token(credentials.credentials)
        user = session.get(Usuario, int(payload["sub"]))
    except Exception as exc:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "Sesion invalida"
        ) from exc
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Usuario no encontrado")
    return user


def require_roles(*allowed: str):
    def dependency(user: Usuario = Depends(get_current_user)):
        if user.rol not in allowed:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN, "No tiene permisos"
            )
        return user

    return dependency
