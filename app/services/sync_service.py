from datetime import datetime

from sqlalchemy.orm import Session

from ..models import SyncLog, SyncOutbox


class SyncService:
    def __init__(self, session: Session):
        self.session = session

    def enqueue(self, entidad: str, operacion: str, payload: dict):
        item = SyncOutbox(
            entidad=entidad,
            operacion=operacion,
            payload=str(payload),
            estado="pendiente",
        )
        self.session.add(item)

    def procesar_pendientes(self):
        items = (
            self.session.query(SyncOutbox)
            .filter(SyncOutbox.estado == "pendiente")
            .all()
        )
        for item in items:
            try:
                # Simula sincronización con núcleo financiero
                self.session.add(
                    SyncLog(
                        entidad=item.entidad,
                        operacion=item.operacion,
                        resultado="ok",
                        detalle="Sincronizado con bd_core_financiero",
                    )
                )
                item.estado = "completado"
            except Exception as e:
                self.session.add(
                    SyncLog(
                        entidad=item.entidad,
                        operacion=item.operacion,
                        resultado="error",
                        detalle=str(e),
                    )
                )
                item.estado = "fallido"
