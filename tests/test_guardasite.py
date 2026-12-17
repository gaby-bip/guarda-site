import unittest
from datetime import datetime, timedelta, timezone

from demo.site_demo import ServidorDemo, SiteInseguro, SiteSeguro
from guardasite.analisador import Analisador
from guardasite.dominio.pagina import Pagina
from guardasite.dominio.relatorio import Achado, Relatorio, Severidade
from guardasite.infra.coletor import Coletor, ErroDeColeta
from guardasite.interface.html import RelatorioHtml
from guardasite.verificadores import (VerificadorCabecalhos, VerificadorConexao,
                                      VerificadorConteudo, VerificadorCookies)

URL = "https://exemplo.com/"


def titulos(verificador, **dados):
    dados.setdefault("url", URL)
    return {a.titulo for a in verificador.verificar(Pagina(**dados))}


class TesteConexao(unittest.TestCase):
    def test_http_publico_e_grave_mas_local_nao(self):
        self.assertIn("Site sem HTTPS", titulos(VerificadorConexao(), url="http://exemplo.com"))
        self.assertIn("HTTPS não avaliado", titulos(VerificadorConexao(), url="http://127.0.0.1:80"))

    def test_hsts(self):
        for valor, esperado in (("max-age=31536000; includeSubDomains", "HSTS ativo"),
                                ("max-age=0", "HSTS ausente"), ("", "HSTS ausente")):
            with self.subTest(valor):
                self.assertIn(esperado, titulos(VerificadorConexao(),
                                                cabecalhos={"strict-transport-security": valor}))

    def test_certificado_expirando_e_sem_redirecionamento(self):
        resultado = titulos(VerificadorConexao(), http_redireciona_para_https=False,
                            certificado_expira_em=datetime.now(timezone.utc) + timedelta(days=3))
        self.assertIn("Certificado perto de expirar", resultado)
        self.assertIn("HTTP não redireciona para HTTPS", resultado)


class TesteCabecalhos(unittest.TestCase):
    def test_csp(self):
        casos = {"": "CSP ausente",
                 "img-src 'self'": "CSP não restringe scripts",
                 "script-src 'self' 'unsafe-inline'": "CSP permite scripts inline",
                 "script-src 'nonce-abc' 'unsafe-inline'": "CSP definida",
                 "default-src 'self'": "CSP definida"}
        for valor, esperado in casos.items():
            with self.subTest(valor):
                self.assertIn(esperado, titulos(VerificadorCabecalhos(),
                                                cabecalhos={"content-security-policy": valor}))

    def test_versao_exposta(self):
        self.assertIn("Versão do servidor exposta",
                      titulos(VerificadorCabecalhos(), cabecalhos={"server": "nginx/1.18.0"}))
        self.assertNotIn("Versão do servidor exposta",
                         titulos(VerificadorCabecalhos(), cabecalhos={"server": "cloudflare"}))


class TesteCookiesEConteudo(unittest.TestCase):
    def test_cookies(self):
        seguro = "a=segredo1; secure; HttpOnly; SameSite=Lax"
        self.assertEqual({"Cookies protegidos"}, titulos(VerificadorCookies(), cookies=(seguro,)))
        [achado] = VerificadorCookies().verificar(Pagina(URL, cookies=(seguro, "b=segredo2; HttpOnly")))
        self.assertIn("Falta em b: Secure, SameSite.", achado.explicacao)
        self.assertNotIn("segredo", achado.explicacao)

    def test_formularios_e_conteudo_misto(self):
        html = ('<form action="http://x.com"><input type="password"></form>'
                '<script src="http://x.com/a.js"></script>')
        self.assertEqual({"Formulário de senha usa GET", "Formulário enviado por HTTP", "Conteúdo misto"},
                         titulos(VerificadorConteudo(), html=html))

    def test_html_seguro(self):
        html = '<form method="POST"><input type="password"></form><script src="/a.js"></script>'
        self.assertEqual({"HTML sem problemas visíveis"}, titulos(VerificadorConteudo(), html=html))


class TesteRelatorio(unittest.TestCase):
    def test_nota_nunca_fica_negativa(self):
        self.assertEqual(0, Relatorio(URL, [Achado("x", Severidade.ALTA, "")] * 9).nota)

    def test_relatorio_escapa_html_do_site(self):
        html = RelatorioHtml().gerar(Relatorio(URL, [Achado("<script>", Severidade.INFO, "")]))
        self.assertNotIn("<script>", html)


class TesteIntegracao(unittest.TestCase):
    def test_site_corrigido_tem_nota_maior(self):
        with ServidorDemo(SiteInseguro) as url:
            antes = Analisador().analisar(url)
        with ServidorDemo(SiteSeguro) as url:
            depois = Analisador().analisar(url)
        self.assertLess(antes.nota, depois.nota)
        self.assertEqual(100, depois.nota)

    def test_urls_invalidas(self):
        for url in ("file:///etc/passwd", "ftp://x.com", "https://", "http://x:abc"):
            with self.subTest(url), self.assertRaises(ErroDeColeta):
                Coletor().coletar(url)


if __name__ == "__main__":
    unittest.main()
