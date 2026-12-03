import heapq

import pytest

from bellman_ford import INF, bellman_ford, bellman_ford_iteracoes, reconstruir_rota
from dados import gerar_grafo, grafo_com_ciclo_negativo, grafo_exemplo_negativo


def grafo_a_mao():
    # Distancias ate t, conferidas a mao:
    #   t=0; B=3; D=1; C=min(-3+3, 5+1)=0; A=min(4+3, 2+0)=2
    nos = ["A", "B", "C", "D", "t"]
    arestas = [
        ("A", "B", 4), ("A", "C", 2), ("B", "t", 3),
        ("C", "B", -3), ("C", "D", 5), ("D", "t", 1),
    ]
    return nos, arestas, "t"


def dijkstra_ingenuo(nos, arestas, origem, destino):
    """Dijkstra classico (um no fechado nao e reaberto): erra com custo negativo."""
    adj = {v: [] for v in nos}
    for u, v, c in arestas:
        adj[u].append((v, c))
    dist = {v: INF for v in nos}
    dist[origem] = 0
    fechados = set()
    fila = [(0, origem)]
    while fila:
        d, u = heapq.heappop(fila)
        if u in fechados:
            continue
        fechados.add(u)
        for v, c in adj[u]:
            if v not in fechados and d + c < dist[v]:
                dist[v] = d + c
                heapq.heappush(fila, (dist[v], v))
    return dist[destino]


def test_grafo_a_mao():
    nos, arestas, t = grafo_a_mao()
    dist, suc, ciclo = bellman_ford(nos, arestas, t)
    assert not ciclo
    assert dist == {"A": 2, "B": 3, "C": 0, "D": 1, "t": 0}
    assert reconstruir_rota(suc, "A", t) == ["A", "C", "B", "t"]


def test_sem_aresta_negativa():
    nos = ["s", "a", "b", "t"]
    arestas = [("s", "a", 1), ("s", "b", 4), ("a", "b", 2), ("a", "t", 6), ("b", "t", 1)]
    dist, suc, ciclo = bellman_ford(nos, arestas, "t")
    assert not ciclo
    assert dist["s"] == 4  # s->a->b->t = 1+2+1
    assert reconstruir_rota(suc, "s", "t") == ["s", "a", "b", "t"]


def test_ciclo_negativo_detectado():
    nos, arestas, t = grafo_com_ciclo_negativo()
    _, _, ciclo = bellman_ford(nos, arestas, t)
    assert ciclo
    _, _, ciclo_sem_parada = bellman_ford(nos, arestas, t, parada_antecipada=False)
    assert ciclo_sem_parada


def test_ciclo_nao_alcanca_destino_nao_atrapalha():
    nos = ["s", "x", "y", "t"]
    arestas = [("s", "t", 5), ("x", "y", -2), ("y", "x", 1)]  # ciclo -1 isolado
    dist, _, ciclo = bellman_ford(nos, arestas, "t")
    assert not ciclo
    assert dist["s"] == 5


def test_dijkstra_erra_e_bellman_ford_acerta():
    nos, arestas, t = grafo_exemplo_negativo()
    assert dijkstra_ingenuo(nos, arestas, "s", t) == 1  # errado
    dist, suc, ciclo = bellman_ford(nos, arestas, t)
    assert not ciclo
    assert dist["s"] == 0
    assert reconstruir_rota(suc, "s", t) == ["s", "a", "b", "t"]


def test_no_inalcancavel():
    nos = ["s", "t", "z"]
    dist, suc, ciclo = bellman_ford(nos, [("s", "t", 1)], "t")
    assert dist["z"] == INF and not ciclo
    assert reconstruir_rota(suc, "z", "t") is None


def test_destino_invalido():
    with pytest.raises(ValueError):
        bellman_ford(["a"], [], "t")


def test_parada_antecipada_economiza_iteracoes():
    n = 50
    nos = [f"v{i}" for i in range(n - 1)] + ["t"]
    # arestas listadas do destino para a origem: converge em poucas passagens
    arestas = [(nos[i], nos[i + 1], 1) for i in range(n - 2, -1, -1)]
    d1, _, _, it_com = bellman_ford_iteracoes(nos, arestas, "t", True)
    d2, _, _, it_sem = bellman_ford_iteracoes(nos, arestas, "t", False)
    assert d1 == d2
    assert it_sem == n
    assert it_com < n - 1


def melhor_custo_dag(nos, arestas, destino):
    """Referencia independente para DAGs (arestas vao de indice menor p/ maior)."""
    pos = {v: i for i, v in enumerate(nos)}
    dist = {v: INF for v in nos}
    dist[destino] = 0
    for v in sorted(nos, key=lambda x: -pos[x]):
        for u, w, c in arestas:
            if u == v and dist[w] != INF:
                dist[v] = min(dist[v], c + dist[w])
    return dist


@pytest.mark.parametrize("semente", range(30))
def test_grafo_aleatorio_igual_referencia(semente):
    nos, arestas, t = gerar_grafo(n_nos=12, semente=semente)
    dist, suc, ciclo = bellman_ford(nos, arestas, t)
    assert not ciclo
    assert dist == melhor_custo_dag(nos, arestas, t)
    rota = reconstruir_rota(suc, nos[0], t)
    custos = {(u, v): c for u, v, c in arestas}
    assert sum(custos[a, b] for a, b in zip(rota, rota[1:])) == dist[nos[0]]
