"""Os cabeçalhos HTTP ativam as proteções do navegador?"""
import re

from guardasite.dominio.pagina import Pagina
from guardasite.dominio.relatorio import Achado, Severidade
from guardasite.verificadores.base import Verificador


class VerificadorCabecalhos(Verificador):
    def verificar(self, pagina: Pagina) -> list[Achado]:
        csp = self._ler_csp(pagina.cabecalho("Content-Security-Policy"))
        achados = [self._csp(csp), self._clickjacking(pagina, csp),
                   self._nosniff(pagina), self._referrer(pagina)]
        return achados + self._versao_exposta(pagina)

    @staticmethod
    def _ler_csp(valor: str) -> dict[str, list[str]]:
        diretivas: dict[str, list[str]] = {}
        for trecho in valor.split(";"):
            partes = trecho.lower().split()
            if partes:
                diretivas.setdefault(partes[0], partes[1:])
        return diretivas

    def _csp(self, csp: dict[str, list[str]]) -> Achado:
        if not csp:
            return Achado("CSP ausente", Severidade.MEDIA,
                          "Sem Content-Security-Policy, falta uma camada de defesa contra XSS.",
                          "Defina uma CSP. Teste antes com Content-Security-Policy-Report-Only.")
        scripts = csp.get("script-src", csp.get("default-src"))
        if scripts is None:
            return Achado("CSP não restringe scripts", Severidade.MEDIA,
                          "A política existe, mas não tem script-src nem default-src.",
                          "Adicione script-src 'self' ou uma política com nonce.")
        # Com nonce ou hash, navegadores atuais ignoram 'unsafe-inline'.
        protegido = any(s.startswith(("'nonce-", "'sha")) for s in scripts)
        if "'unsafe-inline'" in scripts and not protegido:
            return Achado("CSP permite scripts inline", Severidade.BAIXA,
                          "'unsafe-inline' reduz muito a proteção contra XSS.",
                          "Troque 'unsafe-inline' por nonces ou hashes.")
        return self.ok("CSP definida", "Há uma política para os scripts da página.")

    def _clickjacking(self, pagina: Pagina, csp: dict[str, list[str]]) -> Achado:
        xfo = pagina.cabecalho("X-Frame-Options").strip().lower()
        if "frame-ancestors" in csp or xfo in {"deny", "sameorigin"}:
            return self.ok("Proteção contra clickjacking",
                           "O site controla quem pode exibi-lo em um iframe.")
        return Achado("Sem proteção contra clickjacking", Severidade.MEDIA,
                      "Outro site pode exibir esta página em um iframe e enganar o clique do usuário.",
                      "Use frame-ancestors 'self' na CSP ou X-Frame-Options: SAMEORIGIN.")

    def _nosniff(self, pagina: Pagina) -> Achado:
        if pagina.cabecalho("X-Content-Type-Options").strip().lower() == "nosniff":
            return self.ok("MIME sniffing bloqueado", "O navegador respeita o tipo de arquivo declarado.")
        return Achado("MIME sniffing permitido", Severidade.BAIXA,
                      "O navegador pode interpretar um arquivo como outro tipo, como um script.",
                      "Envie X-Content-Type-Options: nosniff.")

    def _referrer(self, pagina: Pagina) -> Achado:
        if pagina.cabecalho("Referrer-Policy"):
            return self.ok("Referrer-Policy definida",
                           "O site declara quanto da URL compartilha com terceiros.")
        return Achado("Referrer-Policy não declarada", Severidade.INFO,
                      "Navegadores atuais já usam um padrão razoável, mas é melhor declarar.",
                      "Envie Referrer-Policy: strict-origin-when-cross-origin.")

    @staticmethod
    def _versao_exposta(pagina: Pagina) -> list[Achado]:
        expostos = [nome for nome in ("Server", "X-Powered-By")
                    if re.search(r"\d+\.\d+", pagina.cabecalho(nome))]
        if not expostos:
            return []
        return [Achado("Versão do servidor exposta", Severidade.BAIXA,
                       f"O cabeçalho {' e '.join(expostos)} revela a versão da tecnologia usada.",
                       "Oculte a versão e, principalmente, mantenha o software atualizado.")]
