"""A conexão entre o visitante e o site é criptografada?"""
import re
from datetime import datetime, timezone

from guardasite.dominio.pagina import Pagina
from guardasite.dominio.relatorio import Achado, Severidade
from guardasite.verificadores.base import Verificador


class VerificadorConexao(Verificador):
    DIAS_DE_ALERTA = 15

    def verificar(self, pagina: Pagina) -> list[Achado]:
        if not pagina.usa_https:
            if pagina.eh_local:
                return [Achado("HTTPS não avaliado", Severidade.INFO,
                               "Endereço local: o tráfego não sai do computador.")]
            return [Achado("Site sem HTTPS", Severidade.ALTA,
                           "Os dados trafegam em texto puro e podem ser lidos ou alterados no caminho.",
                           "Instale um certificado TLS e redirecione todo o HTTP para HTTPS.")]

        achados = [self.ok("HTTPS ativo", "A conexão é criptografada e o certificado é válido.")]
        if pagina.http_redireciona_para_https is False:
            achados.append(Achado("HTTP não redireciona para HTTPS", Severidade.MEDIA,
                                  "Quem acessa pelo endereço http:// continua sem criptografia.",
                                  "Configure um redirecionamento 301 de HTTP para HTTPS."))
        achados += self._validade(pagina)
        achados.append(self._hsts(pagina))
        return achados

    def _validade(self, pagina: Pagina) -> list[Achado]:
        if pagina.certificado_expira_em is None:
            return []
        dias = (pagina.certificado_expira_em - datetime.now(timezone.utc)).days
        if dias >= self.DIAS_DE_ALERTA:
            return []
        return [Achado("Certificado perto de expirar", Severidade.MEDIA,
                       f"Restam {dias} dia(s) de validade.",
                       "Renove o certificado e automatize a renovação.")]

    def _hsts(self, pagina: Pagina) -> Achado:
        valor = pagina.cabecalho("Strict-Transport-Security")
        max_age = re.search(r'(?:^|;)\s*max-age\s*=\s*"?(\d+)', valor, re.IGNORECASE)
        if max_age and int(max_age.group(1)) > 0:
            return self.ok("HSTS ativo", "O navegador passa a usar somente HTTPS neste site.")
        return Achado("HSTS ausente", Severidade.MEDIA,
                      "Sem HSTS, um atacante na rede pode tentar manter o visitante em HTTP.",
                      "Envie Strict-Transport-Security. Comece com um max-age curto e aumente aos poucos.")
