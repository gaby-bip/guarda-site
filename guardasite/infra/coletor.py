"""Coletor: a única classe que acessa a rede. Faz só requisições GET comuns."""
import socket
import ssl
from datetime import datetime, timezone
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

import certifi

from guardasite.dominio.pagina import Pagina


class ErroDeColeta(Exception):
    """Não foi possível acessar o site."""


class Coletor:
    LIMITE_HTML = 2_000_000
    AGENTE = "GuardaSite/1.0 (projeto de estudo)"

    def __init__(self, tempo_limite: float = 10):
        self._tempo_limite = tempo_limite
        # O certifi evita falsos erros quando faltam autoridades raiz no Windows.
        self._tls = ssl.create_default_context(cafile=certifi.where())

    def coletar(self, url: str) -> Pagina:
        url = self._normalizar(url)
        try:
            with self._abrir(url) as resposta:
                cabecalhos = resposta.headers
                codificacao = cabecalhos.get_content_charset() or "utf-8"
                corpo = resposta.read(self.LIMITE_HTML)
                url_final, status = resposta.url, resposta.status
        except URLError as erro:
            if isinstance(erro.reason, ssl.SSLCertVerificationError):
                raise ErroDeColeta("O certificado TLS não pôde ser validado: "
                                   f"{erro.reason.verify_message}") from erro
            raise ErroDeColeta(f"Não foi possível acessar {url}: {erro.reason}") from erro
        except (OSError, HTTPException, ValueError) as erro:
            raise ErroDeColeta(f"Não foi possível acessar {url}: {erro}") from erro

        try:
            html = corpo.decode(codificacao, errors="replace")
        except LookupError:  # o site declarou uma codificação que não existe
            html = corpo.decode("utf-8", errors="replace")

        https = urlsplit(url_final).scheme == "https"
        return Pagina(
            url=url_final,
            status=status,
            cabecalhos={nome.lower(): valor for nome, valor in cabecalhos.items()},
            cookies=tuple(cabecalhos.get_all("Set-Cookie", [])),
            html=html,
            certificado_expira_em=self._validade_certificado(url_final) if https else None,
            http_redireciona_para_https=self._testar_redirecionamento(url_final) if https else None,
        )

    @staticmethod
    def _normalizar(url: str) -> str:
        url = url.strip()
        if "://" not in url:
            url = "https://" + url
        try:
            partes = urlsplit(url)
            partes.port  # dispara ValueError se a porta for inválida
            valido = partes.scheme in {"http", "https"} and bool(partes.hostname)
        except ValueError:
            valido = False
        if not valido:
            raise ErroDeColeta("URL inválida. Exemplo: https://exemplo.com")
        return url

    def _abrir(self, url: str):
        requisicao = Request(url, headers={"User-Agent": self.AGENTE})
        try:
            return urlopen(requisicao, timeout=self._tempo_limite, context=self._tls)
        except HTTPError as erro:
            return erro  # páginas 4xx e 5xx também têm cabeçalhos para analisar

    def _validade_certificado(self, url: str) -> datetime | None:
        partes = urlsplit(url)
        try:
            with socket.create_connection((partes.hostname, partes.port or 443),
                                          self._tempo_limite) as conexao:
                with self._tls.wrap_socket(conexao, server_hostname=partes.hostname) as tls:
                    expira = ssl.cert_time_to_seconds(tls.getpeercert()["notAfter"])
            return datetime.fromtimestamp(expira, timezone.utc)
        except (OSError, KeyError, ValueError):
            return None

    def _testar_redirecionamento(self, url: str) -> bool | None:
        partes = urlsplit(url)
        if partes.port not in (None, 443):
            return None
        try:
            with self._abrir(f"http://{partes.hostname}/") as resposta:
                return urlsplit(resposta.url).scheme == "https"
        except (OSError, HTTPException, ValueError):
            return None  # porta 80 fechada, por exemplo
