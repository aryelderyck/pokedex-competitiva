from servico_times.dominio.tabela import TABELA_DE_TIPOS
from servico_times.dominio.tipos import Tipo


def test_tabela_de_tipos():
    valores = []

    for ataque, defesas in TABELA_DE_TIPOS.items():
        assert isinstance(ataque, Tipo)
        for defesa, valor in defesas.items():
            assert isinstance(defesa, Tipo)
            assert valor in (0, 0.5, 2)
            valores.append(valor)

    assert valores.count(2) == 51
    assert valores.count(0.5) == 61
    assert valores.count(0) == 8
