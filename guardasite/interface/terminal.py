"""Mostra o relatório no terminal."""
from guardasite.dominio.relatorio import Relatorio, Severidade


class RelatorioTerminal:
    CORES = {Severidade.ALTA: "91", Severidade.MEDIA: "93", Severidade.BAIXA: "94",
             Severidade.INFO: "90", Severidade.OK: "92"}

    def __init__(self, colorido: bool = True):
        self._colorido = colorido

    def exibir(self, relatorio: Relatorio) -> None:
        print(f"\nGuardaSite | {self._limpar(relatorio.url)}")
        print(f"Nota: {relatorio.nota}/100\n")
        for achado in relatorio.ordenados:
            print(f"{self._etiqueta(achado.severidade)} {self._limpar(achado.titulo)}")
            if achado.correcao:
                print(f"          {self._limpar(achado.explicacao)}")
                print(f"          Correção: {achado.correcao}")

    def _etiqueta(self, severidade: Severidade) -> str:
        texto = f"[{severidade.rotulo}]".ljust(9)
        return f"\033[{self.CORES[severidade]}m{texto}\033[0m" if self._colorido else texto

    @staticmethod
    def _limpar(texto: str) -> str:
        """Remove caracteres de controle que um site poderia injetar no terminal."""
        return "".join(c for c in texto if c.isprintable())
