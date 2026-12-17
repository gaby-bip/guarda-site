"""Uso: python main.py URL | --demo | --sites"""
import argparse
import os
import sys
import time
from pathlib import Path

from demo.site_demo import ServidorDemo, SiteInseguro, SiteSeguro
from guardasite.analisador import Analisador
from guardasite.infra.coletor import ErroDeColeta
from guardasite.interface.html import RelatorioHtml
from guardasite.interface.terminal import RelatorioTerminal

PASTA = Path(__file__).parent / "relatorios"


def analisar(url: str, arquivo: str) -> None:
    relatorio = Analisador().analisar(url)
    RelatorioTerminal(colorido=sys.stdout.isatty()).exibir(relatorio)
    RelatorioHtml().salvar(relatorio, PASTA / arquivo)
    print(f"\nRelatório salvo em relatorios/{arquivo}")


def manter_sites_abertos() -> None:
    with ServidorDemo(SiteInseguro, 8001) as inseguro, ServidorDemo(SiteSeguro, 8002) as seguro:
        print(f"Site inseguro: {inseguro}\nSite seguro:   {seguro}\n\nCtrl+C para encerrar.", flush=True)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("Sites encerrados.")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if os.name == "nt":
        os.system("")  # ativa as cores no terminal do Windows

    parser = argparse.ArgumentParser(description="Analisador passivo de segurança de sites.")
    opcoes = parser.add_mutually_exclusive_group(required=True)
    opcoes.add_argument("url", nargs="?", help="site seu ou que você tem autorização para analisar")
    opcoes.add_argument("--demo", action="store_true", help="compara dois sites locais: antes e depois")
    opcoes.add_argument("--sites", action="store_true", help="mantém os dois sites locais abertos")
    args = parser.parse_args()

    try:
        if args.sites:
            manter_sites_abertos()
        elif args.demo:
            for nome, site in (("antes", SiteInseguro), ("depois", SiteSeguro)):
                print(f"\n===== {nome.upper()} DAS CORREÇÕES =====")
                with ServidorDemo(site) as url:
                    analisar(url, f"demo-{nome}.html")
        else:
            analisar(args.url, "relatorio.html")
    except ErroDeColeta as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
