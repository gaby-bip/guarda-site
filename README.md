# GuardaSite

Analisador passivo de segurança de sites, feito em Python para estudar Programação Orientada a Objetos e segurança web. Ele acessa uma página, verifica proteções básicas e gera um relatório com explicações e correções.

Requer Python 3.10 ou superior.

## Como usar

```bash
pip install -r requirements.txt         # instala o certifi, única dependência
python main.py --demo                  # compara um site local antes e depois das correções
python main.py --sites                 # abre os sites de teste nas portas 8001 e 8002
python main.py http://127.0.0.1:8001   # analisa um site (use outro terminal)
python -m unittest                     # roda os testes
```

O relatório em HTML fica na pasta `relatorios/`.

## O que ele verifica

| Classe | Verificações |
|---|---|
| `VerificadorConexao` | HTTPS, validade do certificado, redirecionamento e HSTS |
| `VerificadorCabecalhos` | CSP, clickjacking, MIME sniffing, Referrer-Policy e versão exposta |
| `VerificadorCookies` | Secure, HttpOnly e SameSite |
| `VerificadorConteudo` | Senha em formulário GET, envio por HTTP e conteúdo misto |

## Arquitetura

```text
main.py                  entrada do programa
guardasite/
  analisador.py          coordena a análise
  infra/coletor.py       única parte que acessa a rede
  dominio/               Pagina, Achado, Severidade e Relatorio
  verificadores/         regras de segurança
  interface/             relatórios no terminal e em HTML
demo/site_demo.py        sites locais usados na demonstração
```

Conceitos de POO aplicados:

- **Abstração:** `Verificador` define o contrato com o método `verificar()`.
- **Herança:** cada verificador estende essa classe base.
- **Polimorfismo:** o `Analisador` chama `verificar()` sem saber qual verificador está usando.
- **Encapsulamento:** detalhes de rede ficam dentro do `Coletor`.
- **Composição:** o `Analisador` recebe um coletor e uma lista de verificadores.

Para criar uma nova regra, estenda `Verificador` e inclua a classe em `verificadores_padrao()`.

## Limites

- Analisa só a resposta de uma página. Não executa JavaScript, não faz login e não lê a CSP definida por `<meta>`.
- Não explora falhas e não detecta problemas como SQL injection ou controle de acesso.
- A nota é didática, não um padrão de mercado. Nota 100 não significa que o site é seguro.

Use em sites seus ou que você tenha autorização para analisar.

## Licença

Distribuído sob a licença [MIT](LICENSE).
