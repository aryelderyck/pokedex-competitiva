from servico_times.dominio.tabela import TABELA_DE_TIPOS
from servico_times.dominio.tipos import ErroTipoDesconhecido, Tipo, todos_os_tipos


class ErroDefesaInvalida(Exception):
    """O tipo de defesa recebido não é válido."""


def multiplicador(ataque, defesa):
    if not isinstance(ataque, Tipo):
        raise ErroTipoDesconhecido("O tipo de ataque recebido não é válido.")

    if not isinstance(defesa, (list, tuple)) or len(defesa) == 0 or len(defesa) > 2:
        raise ErroDefesaInvalida("A defesa deve conter entre 1 e 2 tipos.")

    for tipo_defensor in defesa:
        if not isinstance(tipo_defensor, Tipo):
            raise ErroTipoDesconhecido("O tipo de defesa recebido não é válido.")

    if len(set(defesa)) != len(defesa):
        raise ErroDefesaInvalida("A defesa não pode conter tipos duplicados.")

    resultado = 1.0
    for tipo_defensor in defesa:
        resultado = resultado * TABELA_DE_TIPOS[ataque].get(tipo_defensor, 1)
    return resultado


def perfil_de_defesa(defesa):
    return {ataque: multiplicador(ataque, defesa) for ataque in todos_os_tipos()}
