"""Bellman-Ford iterativo (programacao dinamica) com deteccao de ciclo negativo.

Calcula, para cada no v, o menor custo de v ate o destino t, aceitando arestas
de custo negativo (cashback).

Recorrencia: OPT(i, v) = min( OPT(i-1, v), min_{(v,w) em E} { c_vw + OPT(i-1, w) } )
com OPT(0, t) = 0 e OPT(0, v) = infinito para v != t.

Implementacao como no slide: um vetor M[v] atualizado no lugar, com
sucessor[v] para reconstruir a rota. Sem ciclo negativo, n-1 iteracoes bastam
(n = numero de nos); se a n-esima ainda alterar algum M[v], ha ciclo negativo
alcancando o destino. Se uma iteracao nao altera nada, para antes.

Arestas: lista de (u, v, custo), dirigidas de u para v.
"""

INF = float("inf")


def bellman_ford_iteracoes(nos, arestas, destino, parada_antecipada=True):
    """Versao com estatistica: retorna (dist, sucessor, ciclo_negativo, iteracoes).

    `iteracoes` conta as passagens completas sobre as arestas que foram feitas.
    """
    if destino not in nos:
        raise ValueError("o destino precisa estar na lista de nos")

    n = len(nos)
    M = {v: INF for v in nos}
    M[destino] = 0
    sucessor = {v: None for v in nos}

    ciclo_negativo = False
    iteracoes = 0
    for i in range(1, n + 1):
        iteracoes = i
        mudou = False
        for v, w, c in arestas:
            if M[w] != INF and M[w] + c < M[v]:
                M[v] = M[w] + c
                sucessor[v] = w
                mudou = True
        if parada_antecipada and not mudou:
            break
        if i == n and mudou:
            ciclo_negativo = True
    return M, sucessor, ciclo_negativo, iteracoes


def bellman_ford(nos, arestas, destino, parada_antecipada=True):
    """Retorna (dist, sucessor, ciclo_negativo).

    dist[v]: menor custo de v ate o destino (inf se nao alcanca).
    sucessor[v]: proximo no na melhor rota de v (None no destino/inalcancavel).
    ciclo_negativo: True se ha ciclo de custo negativo que alcanca o destino
    (nesse caso dist e sucessor nao sao confiaveis).

    Tempo O(m*n), espaco O(m + n).
    """
    dist, sucessor, ciclo, _ = bellman_ford_iteracoes(
        nos, arestas, destino, parada_antecipada
    )
    return dist, sucessor, ciclo


def reconstruir_rota(sucessor, origem, destino):
    """Segue os sucessores de `origem` ate `destino`. None se nao ha rota."""
    rota = [origem]
    atual = origem
    while atual != destino:
        atual = sucessor.get(atual)
        # None: inalcancavel; tamanho maior que o numero de nos: laco (ciclo)
        if atual is None or len(rota) > len(sucessor):
            return None
        rota.append(atual)
    return rota
