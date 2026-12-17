from guardasite.verificadores.base import Verificador
from guardasite.verificadores.cabecalhos import VerificadorCabecalhos
from guardasite.verificadores.conexao import VerificadorConexao
from guardasite.verificadores.conteudo import VerificadorConteudo
from guardasite.verificadores.cookies import VerificadorCookies


def verificadores_padrao() -> list[Verificador]:
    return [VerificadorConexao(), VerificadorCabecalhos(),
            VerificadorCookies(), VerificadorConteudo()]
