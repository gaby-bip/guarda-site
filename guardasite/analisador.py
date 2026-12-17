"""Analisador: o "corpo" do projeto. Coordena as outras classes."""
from guardasite.dominio.relatorio import Achado, Relatorio, Severidade
from guardasite.infra.coletor import Coletor
from guardasite.verificadores import Verificador, verificadores_padrao


class Analisador:
    def __init__(self, coletor: Coletor | None = None,
                 verificadores: list[Verificador] | None = None):
        self._coletor = coletor or Coletor()
        self._verificadores = verificadores if verificadores is not None else verificadores_padrao()

    def analisar(self, url: str) -> Relatorio:
        pagina = self._coletor.coletar(url)
        relatorio = Relatorio(pagina.url)
        if pagina.status >= 400:
            relatorio.achados.append(Achado(
                f"Resposta HTTP {pagina.status}", Severidade.INFO,
                "O site devolveu uma página de erro ou bloqueio. O resultado pode não refletir o site real."))
        for verificador in self._verificadores:
            relatorio.achados.extend(verificador.verificar(pagina))
        return relatorio
