"""Gerador de dados do sistema de apoio ao entregador (semente fixa).

Fornece:
  - pedidos (id, inicio, fim, valor)        -> interval scheduling
  - cadastro de enderecos + digitados       -> alinhamento
  - grafo de rotas com custos negativos     -> Bellman-Ford
"""
import random
from collections import namedtuple

SEMENTE_PADRAO = 42

# Horarios em minutos desde 00:00 (ex.: 9h = 540).
Pedido = namedtuple("Pedido", ["id", "inicio", "fim", "valor"])


# ---------------------------------------------------------------- pedidos

def pedidos_exemplo():
    """Exemplo do enunciado: guloso (termina primeiro) = A+C = 70, PD = B+D = 75."""
    h = 60
    return [
        Pedido("A", 9 * h, 11 * h, 30),
        Pedido("B", 10 * h, 12 * h, 50),
        Pedido("C", 11 * h, 13 * h, 40),
        Pedido("D", 12 * h, 14 * h, 25),
    ]


def gerar_pedidos(n, semente=SEMENTE_PADRAO, jornada=24 * 60, duracao_max=240):
    """n pedidos aleatorios com janela dentro da jornada e frete de 5 a 100."""
    rng = random.Random(semente)
    pedidos = []
    for i in range(1, n + 1):
        dur = rng.randint(15, duracao_max)
        inicio = rng.randint(0, jornada - dur)
        pedidos.append(Pedido(f"P{i}", inicio, inicio + dur, rng.randint(5, 100)))
    return pedidos


# --------------------------------------------------------------- enderecos

CADASTRO = [
    "Quadra 5 Conjunto B",
    "Quadra 7 Conjunto A",
    "Quadra 12 Conjunto C",
    "Avenida das Palmeiras 100",
    "Rua das Flores 25",
    "Rua do Comercio 310",
    "Alameda dos Ipes 48",
    "Travessa da Paz 9",
]

# (digitado, indice esperado no CADASTRO): erros de digitacao e abreviacoes.
DIGITADOS = [
    ("Qd 5 Cj B", 0),
    ("quadra 7 conj a", 1),
    ("Qd 12 Cj C", 2),
    ("Av das Palmeiras 100", 3),
    ("Av. Palmeiras 100", 3),
    ("R das Flores 25", 4),
    ("Rua do Comercio 301", 5),
    ("Al dos Ipes 48", 6),
    ("Trav da Paz 9", 7),
]


def gerar_cadastro():
    return list(CADASTRO)


def gerar_enderecos_digitados():
    """Lista de (texto_digitado, endereco_correto_do_cadastro)."""
    return [(txt, CADASTRO[i]) for txt, i in DIGITADOS]


# ------------------------------------------------------------------- grafo

def gerar_grafo(n_nos=8, semente=SEMENTE_PADRAO, destino="t"):
    """Grafo dirigido de rotas, com algumas arestas negativas (cashback).

    Retorna (nos, arestas, destino); arestas = [(u, v, custo)].
    Todas as arestas vao de um no de indice menor para um maior, entao nao
    ha ciclo (e, portanto, nao ha ciclo negativo). O ultimo no e o destino.
    """
    rng = random.Random(semente)
    nos = [f"N{i}" for i in range(n_nos - 1)] + [destino]
    arestas = []
    for i in range(n_nos - 1):
        # garante caminho ate o destino
        arestas.append((nos[i], nos[i + 1], rng.randint(2, 10)))
        for j in range(i + 2, n_nos):
            if rng.random() < 0.35:
                # ~25% das arestas extras sao cashback (custo negativo)
                custo = -rng.randint(1, 5) if rng.random() < 0.25 else rng.randint(2, 15)
                arestas.append((nos[i], nos[j], custo))
    return nos, arestas, destino


def grafo_exemplo_negativo():
    """Caso em que o Dijkstra erra e o Bellman-Ford acerta.

    Dijkstra fecha t com custo 1 (s->t) antes de ver o cashback; o menor custo
    real e s->a->b->t = 2 + (-4) + 2 = 0.
    """
    nos = ["s", "a", "b", "t"]
    arestas = [("s", "t", 1), ("s", "a", 2), ("a", "b", -4), ("b", "t", 2)]
    return nos, arestas, "t"


def grafo_com_ciclo_negativo():
    """a -> b -> c -> a soma -1: loop de cashback infinito (dado inconsistente)."""
    nos = ["s", "a", "b", "c", "t"]
    arestas = [
        ("s", "a", 1),
        ("a", "b", 2),
        ("b", "c", -5),
        ("c", "a", 2),
        ("c", "t", 3),
    ]
    return nos, arestas, "t"
