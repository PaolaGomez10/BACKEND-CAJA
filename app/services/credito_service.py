from datetime import date, timedelta
from math import pow

from sqlalchemy.orm import Session

from ..models import Credito, CronogramaPago, Solicitud


class CreditoService:
    TEA_DEFAULT = 0.4092

    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def calcular_cuota(monto: float, tea: float, plazo_meses: int) -> float:
        tem = pow(1 + tea, 1 / 12) - 1
        cuota = monto * tem / (1 - pow(1 + tem, -plazo_meses))
        return round(cuota, 2)

    @staticmethod
    def generar_cronograma(
        monto: float, tea: float, plazo_meses: int, cuota: float, fecha_inicio: date | None = None
    ) -> list[dict]:
        tem = pow(1 + tea, 1 / 12) - 1
        cronograma = []
        saldo = monto
        inicio = fecha_inicio or date.today()

        for i in range(1, plazo_meses + 1):
            interes = round(saldo * tem, 2)
            capital = round(cuota - interes, 2)
            saldo = round(saldo - capital, 2)
            if saldo < 0:
                capital += saldo
                cuota = round(capital + interes, 2)
                saldo = 0.0
            fecha_venc = inicio.replace(day=1) + timedelta(days=32 * i)
            fecha_venc = fecha_venc.replace(day=min(15, 28))
            cronograma.append({
                "cuota_nro": i,
                "fecha_vencimiento": fecha_venc,
                "monto_cuota": cuota,
                "capital": capital,
                "interes": interes,
                "saldo": saldo,
            })

        return cronograma

    def desembolsar(self, solicitud: Solicitud) -> tuple[Credito, list[CronogramaPago]]:
        monto = solicitud.monto_aprobado or solicitud.monto
        cuota = self.calcular_cuota(monto, self.TEA_DEFAULT, solicitud.plazo_meses)
        credito = Credito(
            solicitud_id=solicitud.id,
            cliente_id=solicitud.cliente_id,
            monto=monto,
            plazo_meses=solicitud.plazo_meses,
            cuota=cuota,
            saldo=monto,
        )
        self.session.add(credito)
        self.session.flush()

        data = self.generar_cronograma(monto, self.TEA_DEFAULT, solicitud.plazo_meses, cuota)
        cuotas = []
        for row in data:
            c = CronogramaPago(credito_id=credito.id, **row)
            self.session.add(c)
            cuotas.append(c)

        solicitud.estado = "desembolsado"
        self.session.flush()
        return credito, cuotas
