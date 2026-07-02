CATEGORIAS = ["Normal", "Normal", "CPP", "Deficiente", "Dudoso", "Perdida"]


class BuroService:
    @staticmethod
    def consultar(documento: str) -> str:
        ultimo_digito = int(documento[-1])
        return CATEGORIAS[ultimo_digito % len(CATEGORIAS)]
