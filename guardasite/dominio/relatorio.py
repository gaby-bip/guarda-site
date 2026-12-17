"""Achado e Relatorio: o resultado da análise e a regra da nota."""
from dataclasses import dataclass, field
from enum import Enum


class Severidade(Enum):
    """Cada severidade tem um rótulo e quantos pontos tira da nota."""

    ALTA = ("Alta", 25)
    MEDIA = ("Média", 10)
    BAIXA = ("Baixa", 5)
    INFO = ("Info", 0)
    OK = ("OK", 0)

    def __init__(self, rotulo: str, pontos: int):
        self.rotulo = rotulo
        self.pontos = pontos


@dataclass(frozen=True)
class Achado:
    titulo: str
    severidade: Severidade
    explicacao: str
    correcao: str = ""


@dataclass
class Relatorio:
    url: str
    achados: list[Achado] = field(default_factory=list)

    @property
    def nota(self) -> int:
        """Nota didática de 0 a 100. Não é um padrão de mercado."""
        return max(0, 100 - sum(a.severidade.pontos for a in self.achados))

    @property
    def ordenados(self) -> list[Achado]:
        ordem = list(Severidade)
        return sorted(self.achados, key=lambda a: ordem.index(a.severidade))

    def contar(self, severidade: Severidade) -> int:
        return sum(a.severidade is severidade for a in self.achados)
