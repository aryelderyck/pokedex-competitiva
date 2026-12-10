import pytest

from servico_times.dominio.tipos import (
    ErroTipoDesconhecido,
    Tipo,
    interpretar_tipo,
    todos_os_tipos,
)


@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("normal", Tipo.NORMAL),
        ("fighting", Tipo.LUTADOR),
        ("flying", Tipo.VOADOR),
        ("poison", Tipo.VENENO),
        ("ground", Tipo.TERRA),
        ("rock", Tipo.PEDRA),
        ("bug", Tipo.INSETO),
        ("ghost", Tipo.FANTASMA),
        ("steel", Tipo.ACO),
        ("electric", Tipo.ELETRICO),
        ("fire", Tipo.FOGO),
        ("Fire", Tipo.FOGO),
        ("  WATER\n", Tipo.AGUA),
        ("Fairy", Tipo.FADA),
    ],
)
def test_interpretar_tipo_valido(texto, esperado):
    assert interpretar_tipo(texto) == esperado


@pytest.mark.parametrize(
    "texto",
    [
        "",
        "   ",
        "agua",
        "fíre",
        "fire water",
        "fire; DROP TABLE types",
        None,
        123,
    ],
)
def test_interpretar_tipo_invalido(texto):
    with pytest.raises(ErroTipoDesconhecido):
        interpretar_tipo(texto)


def test_todos_os_tipos():
    tipos = todos_os_tipos()

    assert isinstance(tipos, tuple)
    assert len(tipos) == 18
    assert len(set(tipos)) == len(tipos)  # Verifica se não há duplicatas
    assert tipos[0] == Tipo.NORMAL
    assert tipos[-1] == Tipo.FADA
