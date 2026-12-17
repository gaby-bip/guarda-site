"""Os cookies têm os atributos de proteção?"""
from guardasite.dominio.pagina import Pagina
from guardasite.dominio.relatorio import Achado, Severidade
from guardasite.verificadores.base import Verificador


class VerificadorCookies(Verificador):
    PROTECOES = {"secure": "Secure", "httponly": "HttpOnly", "samesite": "SameSite"}

    def verificar(self, pagina: Pagina) -> list[Achado]:
        if not pagina.cookies:
            return [Achado("Nenhum cookie recebido", Severidade.INFO,
                           "A resposta não criou cookies. Páginas de login podem se comportar diferente.")]
        falhas = [falha for cookie in pagina.cookies if (falha := self._faltando(cookie))]
        if not falhas:
            return [self.ok("Cookies protegidos", "Todos usam Secure, HttpOnly e SameSite.")]
        return [Achado("Cookies sem proteção completa", Severidade.MEDIA,
                       f"Falta em {'; '.join(falhas)}. Em cookies de sessão, isso facilita o uso indevido do login.",
                       "Adicione os atributos. HttpOnly só não serve se o JavaScript precisar ler o cookie.")]

    def _faltando(self, cookie: str) -> str:
        """Devolve, por exemplo, "sessao: Secure, HttpOnly", ou vazio se estiver tudo certo."""
        # Só o nome aparece no relatório: o valor pode ser uma sessão válida.
        nome = cookie.split("=", 1)[0].strip()
        atributos = {p.split("=", 1)[0].strip().lower() for p in cookie.split(";")[1:]}
        faltando = [rotulo for chave, rotulo in self.PROTECOES.items() if chave not in atributos]
        return f"{nome}: {', '.join(faltando)}" if faltando else ""
