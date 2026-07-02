from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ...database import get_db
from ...schemas import LoginIn
from ...services import AuthService

router = APIRouter(prefix="/auth", tags=["Autenticacion"])


@router.post("/login")
def login(data: LoginIn, session: Session = Depends(get_db)):
    service = AuthService(session)
    try:
        return service.authenticate(data.usuario, data.password)
    except ValueError as e:
        raise HTTPException(401, str(e))
    except PermissionError as e:
        raise HTTPException(423, str(e))
