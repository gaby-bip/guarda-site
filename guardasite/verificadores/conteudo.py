"""O HTML tem formulários ou recursos inseguros?"""
from html.parser import HTMLParser
from urllib.parse import urljoin

from guardasite.dominio.pagina import Pagina
from guardasite.dominio.relatorio import Achado, Severidade
from guardasite.verificadores.base import Verificador


class _LeitorHtml(HTMLParser):
    """Guarda apenas o que interessa: formulários e recursos carregados."""

    RECURSOS = {"script", "img", "iframe", "audio", "video", "source"}

    def __init__(self):
        super().__init__()
        self.formularios: list[dict] = []
        self.recursos: list[str] = []
        self._aberto: dict | None = None

    def handle_starttag(self, tag, attrs):
        dados = {nome: valor or "" for nome, valor in attrs}
        if tag == "form":
            self._aberto = {"metodo": dados.get("method", "get").lower(),
                            "destino": dados.get("action", ""), "senha": False}
            self.formularios.append(self._aberto)
        elif tag == "input" and self._aberto and dados.get("type", "").lower() == "password":
            self._aberto["senha"] = True
        elif tag in self.RECURSOS and dados.get("src"):
            self.recursos.append(dados["src"])
        elif tag == "link" and "stylesheet" in dados.get("rel", "").lower():
            self.recursos.append(dados.get("href", ""))

    def handle_endtag(self, tag):
        if tag == "form":
            self._aberto = None


class VerificadorConteudo(Verificador):
    def verificar(self, pagina: Pagina) -> list[Achado]:
        leitor = _LeitorHtml()
        leitor.feed(pagina.html)
        achados = []

        if any(f["senha"] and f["metodo"] == "get" for f in leitor.formularios):
            achados.append(Achado("Formulário de senha usa GET", Severidade.ALTA,
                                  "Se enviado assim, a senha vai na URL e fica no histórico e nos logs.",
                                  'Use method="post" no formulário.'))
        if pagina.usa_https:
            if any(self._inseguro(pagina, f["destino"]) for f in leitor.formularios):
                achados.append(Achado("Formulário enviado por HTTP", Severidade.ALTA,
                                      "Os dados preenchidos saem da página sem criptografia.",
                                      "Aponte o action do formulário para https://."))
            if any(self._inseguro(pagina, r) for r in leitor.recursos):
                achados.append(Achado("Conteúdo misto", Severidade.MEDIA,
                                      "A página HTTPS referencia recursos por HTTP.",
                                      "Carregue todos os recursos por https://."))
        return achados or [self.ok("HTML sem problemas visíveis",
                                   "Nenhum formulário ou recurso inseguro no HTML inicial.")]

    @staticmethod
    def _inseguro(pagina: Pagina, endereco: str) -> bool:
        try:
            return urljoin(pagina.url, endereco.strip()).lower().startswith("http://")
        except ValueError:  # endereço malformado no HTML
            return False
