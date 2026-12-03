from enum import Enum


class Tipo(Enum):
    NORMAL = "normal"
    FOGO = "fire"
    AGUA = "water"
    ELETRICO = "electric"
    PLANTA = "grass"
    GELO = "ice"
    LUTADOR = "fighting"
    VENENO = "poison"
    TERRA = "ground"
    VOADOR = "flying"
    PSIQUICO = "psychic"
    INSETO = "bug"
    PEDRA = "rock"
    FANTASMA = "ghost"
    DRAGAO = "dragon"
    SOMBRIO = "dark"
    ACO = "steel"
    FADA = "fairy"


def todos_os_tipos():
    return tuple(Tipo)


class ErroTipoDesconhecido(Exception):
    """O texto recebido não corresponde a nenhum dos 18 tipos."""


def interpretar_tipo(texto):
    if not isinstance(texto, str):
        raise ErroTipoDesconhecido("O texto deve ser uma string.")

    texto = texto.strip().lower()

    for tipo in Tipo:
        if tipo.value == texto:
            return tipo

    raise ErroTipoDesconhecido("Tipo desconhecido.")
