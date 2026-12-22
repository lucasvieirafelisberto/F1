"""Ingestão: acesso HTTP à OpenF1 API e repositórios concretos."""


class OpenF1Error(Exception):
    """Falha ao consultar a OpenF1 API (rede, HTTP ou resposta inesperada).

    A mensagem é segura para exibir ao usuário: não traz detalhes internos.
    """
