import pytest

from dados import Pedido, gerar_pedidos, pedidos_exemplo
from interval_scheduling import (
    guloso_termina_primeiro,
    preparar,
    resolver_iterativo,
    resolver_recursivo,
    resolver_recursivo_sem_memo,
)


def ids(sel):
    return [x.id for x in sel]


def compativeis(sel):
    sel = sorted(sel, key=lambda x: x.inicio)
    return all(a.fim <= b.inicio for a, b in zip(sel, sel[1:]))


def test_p_do_exemplo():
    ordenados, p = preparar(pedidos_exemplo())
    # ordem por fim: A(11h) B(12h) C(13h) D(14h)
    assert [x.id for x in ordenados[1:]] == ["A", "B", "C", "D"]
    # p conferido a mao: A->0, B->0 (A termina 11h > 10h), C->A(1), D->B(2)
    assert p == [0, 0, 0, 1, 2]


@pytest.mark.parametrize("resolver", [resolver_iterativo, resolver_recursivo])
def test_exemplo_conferido_a_mao(resolver):
    valor, sel = resolver(pedidos_exemplo())
    assert valor == 75
    assert ids(sel) == ["B", "D"]


def test_guloso_falha_e_pd_vence():
    valor_guloso, sel = guloso_termina_primeiro(pedidos_exemplo())
    assert valor_guloso == 70 and ids(sel) == ["A", "C"]
    assert resolver_iterativo(pedidos_exemplo())[0] > valor_guloso


def test_guloso_peso_999_vs_1():
    pedidos = [Pedido("grande", 0, 10, 999), Pedido("pequeno", 0, 2, 1)]
    assert guloso_termina_primeiro(pedidos)[0] == 1
    assert resolver_iterativo(pedidos)[0] == 999


def test_vazio_e_unico():
    assert resolver_iterativo([]) == (0, [])
    assert resolver_recursivo([]) == (0, [])
    unico = [Pedido("X", 0, 5, 7)]
    assert resolver_iterativo(unico)[0] == 7
    assert resolver_recursivo(unico)[0] == 7


def test_encostar_e_compativel():
    pedidos = [Pedido("a", 0, 5, 10), Pedido("b", 5, 10, 10)]
    assert resolver_iterativo(pedidos)[0] == 20


@pytest.mark.parametrize("semente", range(30))
def test_iterativo_igual_recursivo_aleatorio(semente):
    pedidos = gerar_pedidos(50, semente=semente)
    v_it, s_it = resolver_iterativo(pedidos)
    v_rec, s_rec = resolver_recursivo(pedidos)
    assert v_it == v_rec
    assert ids(s_it) == ids(s_rec)
    assert compativeis(s_it)
    assert sum(x.valor for x in s_it) == v_it


@pytest.mark.parametrize("semente", range(10))
def test_sem_memo_igual_para_n_pequeno(semente):
    pedidos = gerar_pedidos(12, semente=semente)
    assert resolver_recursivo_sem_memo(pedidos) == resolver_iterativo(pedidos)[0]


def test_forca_bruta_n_pequeno():
    from itertools import combinations

    pedidos = gerar_pedidos(10, semente=7, duracao_max=400)
    melhor = 0
    for r in range(len(pedidos) + 1):
        for sub in combinations(pedidos, r):
            if compativeis(sub):
                melhor = max(melhor, sum(x.valor for x in sub))
    assert resolver_iterativo(pedidos)[0] == melhor


def test_recursivo_estoura_pilha_com_n_grande():
    # pedidos todos sobrepostos: p(j)=0, cadeia j-1 de profundidade n
    pedidos = [Pedido(f"P{i}", 0, i + 1, 1) for i in range(5000)]
    assert resolver_iterativo(pedidos)[0] == 1
    with pytest.raises(RecursionError):
        resolver_recursivo(pedidos)
