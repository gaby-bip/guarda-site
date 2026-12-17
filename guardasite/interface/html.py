"""Gera o relatório em um arquivo HTML único."""
from html import escape
from pathlib import Path

from guardasite.dominio.relatorio import Achado, Relatorio, Severidade

ESTILO = """
*{box-sizing:border-box}
body{margin:0;background:#f4f6f5;color:#18211d;font:16px/1.5 "Segoe UI",system-ui,sans-serif}
main{max-width:820px;margin:auto;padding:40px 20px}
header{display:flex;justify-content:space-between;align-items:end;gap:24px;flex-wrap:wrap}
h1{margin:0;font-size:30px}
.url{margin:4px 0 0;color:#55635c;overflow-wrap:anywhere}
.nota{font-size:60px;font-weight:700;line-height:1}
.nota small{font-size:20px;color:#55635c}
.resumo{display:flex;flex-wrap:wrap;gap:8px 24px;padding:16px 0;margin-top:24px;border-top:2px solid #18211d}
ul{list-style:none;margin:0;padding:0;background:#fff;border:1px solid #d8dfdb;border-radius:8px}
li{display:grid;grid-template-columns:56px 1fr;gap:16px;padding:16px 20px}
li+li{border-top:1px solid #e6ebe8}
h2{font-size:17px;margin:0;overflow-wrap:anywhere}
p{margin:2px 0 0}
.tag{font-weight:600;font-size:14px;line-height:26px}
.alta{color:#b3261e}.media{color:#8a5300}.baixa{color:#1f5fa8}.info{color:#55635c}.ok{color:#1b7340}
footer{margin-top:20px;font-size:14px;color:#55635c}
"""


class RelatorioHtml:
    def salvar(self, relatorio: Relatorio, destino: Path) -> Path:
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(self.gerar(relatorio), encoding="utf-8")
        return destino

    def gerar(self, relatorio: Relatorio) -> str:
        # escape() em tudo que vem do site: o próprio relatório não pode ter XSS.
        resumo = "".join(f'<span class="{s.name.lower()}"><b>{relatorio.contar(s)}</b> {s.rotulo}</span>'
                         for s in Severidade)
        itens = "".join(self._item(a) for a in relatorio.ordenados)
        return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Relatório GuardaSite</title><style>{ESTILO}</style></head><body><main>
<header><div><h1>GuardaSite</h1><p class="url">{escape(relatorio.url)}</p></div>
<div class="nota">{relatorio.nota}<small>/100</small></div></header>
<div class="resumo">{resumo}</div><ul>{itens}</ul>
<footer>Nota didática baseada em uma análise passiva. Não substitui um teste de segurança profissional.</footer>
</main></body></html>"""

    @staticmethod
    def _item(achado: Achado) -> str:
        correcao = f"<p><b>Correção:</b> {escape(achado.correcao)}</p>" if achado.correcao else ""
        return (f'<li><span class="tag {achado.severidade.name.lower()}">{achado.severidade.rotulo}</span>'
                f"<div><h2>{escape(achado.titulo)}</h2><p>{escape(achado.explicacao)}</p>{correcao}</div></li>")
