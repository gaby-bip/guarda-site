"""Contrato que todo verificador precisa cumprir (abstração)."""
from abc import ABC, abstractmethod

from guardasite.dominio.pagina import Pagina
from guardasite.dominio.relatorio import Achado, Severidade


class Verificador(ABC):
    @abstractmethod
    def verificar(self, pagina: Pagina) -> list[Achado]:
        """Analisa a página e devolve os achados."""

    @staticmethod
    def ok(titulo: str, explicacao: str) -> Achado:
        return Achado(titulo, Severidade.OK, explicacao)
