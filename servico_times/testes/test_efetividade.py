import pytest

from servico_times.dominio.efetividade import (
    ErroDefesaInvalida,
    multiplicador,
    perfil_de_defesa,
)
from servico_times.dominio.tipos import ErroTipoDesconhecido, Tipo


@pytest.mark.parametrize(
    "ataque, defesa, esperado",
    [
        (Tipo.AGUA, [Tipo.FOGO], 2),
        (Tipo.FOGO, [Tipo.AGUA], 0.5),
        (Tipo.NORMAL, [Tipo.FANTASMA], 0),
        (Tipo.ELETRICO, [Tipo.TERRA], 0),
        (Tipo.NORMAL, [Tipo.NORMAL], 1),
        (Tipo.FADA, [Tipo.DRAGAO], 2),
        (Tipo.DRAGAO, [Tipo.FADA], 0),
        (Tipo.TERRA, [Tipo.VOADOR], 0),
    ],
)
def test_multiplicador_tipo_unico(ataque, defesa, esperado):
    assert multiplicador(ataque, defesa) == esperado


@pytest.mark.parametrize(
    "ataque, defesa, esperado",
    [
        (Tipo.GELO, [Tipo.DRAGAO, Tipo.VOADOR], 4),
        (Tipo.PEDRA, [Tipo.FOGO, Tipo.VOADOR], 4),
        (Tipo.FOGO, [Tipo.AGUA, Tipo.PEDRA], 0.25),
        (Tipo.TERRA, [Tipo.FOGO, Tipo.VOADOR], 0),
        (Tipo.LUTADOR, [Tipo.NORMAL, Tipo.FANTASMA], 0),
        (Tipo.ELETRICO, [Tipo.AGUA, Tipo.TERRA], 0),
        (Tipo.PLANTA, [Tipo.AGUA, Tipo.TERRA], 4),
    ],
)
def test_multiplicador_tipo_duplo(ataque, defesa, esperado):
    assert multiplicador(ataque, defesa) == esperado


@pytest.mark.parametrize(
    "defesa",
    [
        None,
        [],
        [Tipo.FOGO, Tipo.AGUA, Tipo.PLANTA],
        [Tipo.FOGO, Tipo.FOGO],
        123,
    ],
)
def test_multiplicador_defesa_invalida(defesa):
    with pytest.raises(ErroDefesaInvalida):
        multiplicador(Tipo.AGUA, defesa)


@pytest.mark.parametrize(
    "ataque, defesa",
    [
        ("fire", [Tipo.AGUA]),
        (Tipo.AGUA, ["fire"]),
    ],
)
def test_multiplicador_tipo_desconhecido(ataque, defesa):
    with pytest.raises(ErroTipoDesconhecido):
        multiplicador(ataque, defesa)


def test_perfil_de_defesa_agua_terra():
    perfil = perfil_de_defesa([Tipo.AGUA, Tipo.TERRA])

    assert len(perfil) == 18
    assert perfil[Tipo.PLANTA] == 4
    assert perfil[Tipo.ELETRICO] == 0
    assert perfil[Tipo.FOGO] == 0.5
    assert perfil[Tipo.NORMAL] == 1


def test_perfil_de_defesa_devolve_dicionario_novo():
    perfil = perfil_de_defesa([Tipo.AGUA, Tipo.TERRA])
    perfil[Tipo.FOGO] = 99

    outro_perfil = perfil_de_defesa([Tipo.AGUA, Tipo.TERRA])
    assert outro_perfil[Tipo.FOGO] == 0.5


@pytest.mark.parametrize(
    "defesa",
    [None, [Tipo.FOGO, Tipo.AGUA, Tipo.PLANTA]],  # e a lista com 3 tipos
)
def test_perfil_de_defesa_defesa_invalida(defesa):
    with pytest.raises(ErroDefesaInvalida):
        perfil_de_defesa(defesa)
