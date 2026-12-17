"""Dois sites locais iguais na aparência: um sem proteções e outro corrigido."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

HTML = """<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width"><title>Loja Demo</title>
<link rel="stylesheet" href="/estilo.css"></head><body><main><h1>Loja Demo</h1>
<p>{mensagem}</p><form method="{metodo}" action="/entrar">
<label>Usuário<input name="usuario" autocomplete="off"></label>
<label>Senha<input name="senha" type="password" autocomplete="off"></label>
<button>Entrar</button></form><small>Site fictício para estudo. Não use uma senha real.</small>
</main></body></html>"""

CSS = """*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;
background:#e9efec;color:#18211d;font:18px/1.5 "Segoe UI",system-ui,sans-serif}
main{width:min(420px,92vw);padding:36px;background:#fff;border-radius:12px}
h1{margin:0}p{margin:4px 0 20px}label{display:block;margin-bottom:16px;font-weight:600}
input,button{width:100%;padding:12px;font:inherit;border-radius:6px}
input{margin-top:4px;border:1px solid #87958e}button{border:0;background:#1b6b45;color:#fff;cursor:pointer}
small{display:block;margin-top:16px;color:#55635c}"""


class SiteInseguro(BaseHTTPRequestHandler):
    metodo = "get"
    cabecalhos = {
        "Server": "Apache/2.4.1",
        "Set-Cookie": "sessao=valor-ficticio",
    }

    def do_GET(self):
        if self.path == "/estilo.css":
            self._responder(CSS, "text/css")
        else:
            enviado = self.path.startswith("/entrar")
            self._pagina("Dados enviados (nada foi salvo)." if enviado else "Entre na sua conta")

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))  # lê e descarta
        self._pagina("Dados enviados (nada foi salvo).")

    def _pagina(self, mensagem: str):
        self._responder(HTML.format(metodo=self.metodo, mensagem=mensagem), "text/html")

    def _responder(self, texto: str, tipo: str):
        corpo = texto.encode()
        self.send_response_only(200)
        self.send_header("Content-Type", f"{tipo}; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        for nome, valor in self.cabecalhos.items():
            self.send_header(nome, valor)
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *args):
        pass


class SiteSeguro(SiteInseguro):
    metodo = "post"
    cabecalhos = {
        "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "strict-origin-when-cross-origin",
        "Set-Cookie": "sessao=valor-ficticio; Secure; HttpOnly; SameSite=Lax",
    }


class ServidorDemo:
    """Uso: with ServidorDemo(SiteSeguro) as url: ..."""

    def __init__(self, site: type[SiteInseguro], porta: int = 0):
        # 127.0.0.1 = só este computador acessa; porta 0 = o sistema escolhe uma livre.
        self._servidor = ThreadingHTTPServer(("127.0.0.1", porta), site)

    def __enter__(self) -> str:
        Thread(target=self._servidor.serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{self._servidor.server_port}/"

    def __exit__(self, *args):
        self._servidor.shutdown()
        self._servidor.server_close()
