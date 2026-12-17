"""Pagina: tudo o que foi coletado do site, sem nenhuma regra de segurança."""
from dataclasses import dataclass, field
from datetime import datetime
from urllib.parse import urlsplit

HOSTS_LOCAIS = {"localhost", "127.0.0.1", "::1"}


@dataclass(frozen=True)
class Pagina:
    url: str
    status: int = 200
    cabecalhos: dict[str, str] = field(default_factory=dict)  # nomes em minúsculas
    cookies: tuple[str, ...] = ()  # valores brutos de Set-Cookie
    html: str = ""
    certificado_expira_em: datetime | None = None
    # None = não foi possível (ou não fazia sentido) verificar
    http_redireciona_para_https: bool | None = None

    @property
    def usa_https(self) -> bool:
        return urlsplit(self.url).scheme == "https"

    @property
    def eh_local(self) -> bool:
        return urlsplit(self.url).hostname in HOSTS_LOCAIS

    def cabecalho(self, nome: str) -> str:
        return self.cabecalhos.get(nome.lower(), "")
