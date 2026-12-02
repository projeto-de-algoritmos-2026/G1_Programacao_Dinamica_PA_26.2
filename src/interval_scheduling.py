"""Interval scheduling com peso: versoes iterativa e recursiva (memoizada).

Recorrencia: OPT(j) = max(v_j + OPT(p(j)), OPT(j-1)), com OPT(0) = 0,
onde p(j) e o maior indice i < j com fim_i <= inicio_j (0 se nao houver).

Convencao: dois pedidos sao compativeis se fim_i <= inicio_j (encostar vale).
Todas as funcoes de resolucao retornam (valor_total, [pedidos escolhidos]).
"""
from bisect import bisect_right


def preparar(pedidos):
    """Ordena por fim e calcula p(j). Custo O(n log n).

    Retorna (ordenados, p), com ordenados 1-indexado (posicao 0 = None)
    e p[0] = 0.
    """
    ordenados = [None] + sorted(pedidos, key=lambda x: (x.fim, x.inicio, x.id))
    fins = [x.fim for x in ordenados[1:]]
    p = [0] * len(ordenados)
    for j in range(1, len(ordenados)):
        # quantos pedidos (entre os j-1 anteriores) terminam ate o inicio de j
        p[j] = bisect_right(fins, ordenados[j].inicio, 0, j - 1)
    return ordenados, p


def encontrar_solucao(M, ordenados, p):
    """Find-Solution: percorre M de tras para frente. O(n)."""
    escolhidos = []
    j = len(ordenados) - 1
    while j > 0:
        if ordenados[j].valor + M[p[j]] >= M[j - 1]:
            escolhidos.append(ordenados[j])
            j = p[j]
        else:
            j -= 1
    escolhidos.reverse()
    return escolhidos


def resolver_iterativo(pedidos):
    """M[j] = max(v_j + M[p(j)], M[j-1]) preenchida de 1 a n. O(n) apos ordenar."""
    ordenados, p = preparar(pedidos)
    n = len(ordenados) - 1
    M = [0] * (n + 1)
    for j in range(1, n + 1):
        M[j] = max(ordenados[j].valor + M[p[j]], M[j - 1])
    return M[n], encontrar_solucao(M, ordenados, p)


def resolver_recursivo(pedidos):
    """M-Compute-Opt com memoizacao. O(n) apos ordenar, pilha ate n.

    Nao altera o limite de recursao do Python de proposito: com n grande
    levanta RecursionError (ponto de falha medido no benchmark).
    """
    ordenados, p = preparar(pedidos)
    n = len(ordenados) - 1
    M = [None] * (n + 1)
    M[0] = 0

    def m_compute_opt(j):
        if M[j] is None:
            M[j] = max(ordenados[j].valor + m_compute_opt(p[j]), m_compute_opt(j - 1))
        return M[j]

    valor = m_compute_opt(n)
    return valor, encontrar_solucao(M, ordenados, p)


def resolver_recursivo_sem_memo(pedidos):
    """Recursao pura (sem memoizacao): exponencial. So para n pequeno (demonstracao)."""
    ordenados, p = preparar(pedidos)

    def opt(j):
        if j == 0:
            return 0
        return max(ordenados[j].valor + opt(p[j]), opt(j - 1))

    return opt(len(ordenados) - 1)


def guloso_termina_primeiro(pedidos):
    """Guloso ignorando pesos (para mostrar que falha). Retorna (valor, escolhidos)."""
    escolhidos, ultimo_fim = [], None
    for x in sorted(pedidos, key=lambda x: (x.fim, x.inicio, x.id)):
        if ultimo_fim is None or x.inicio >= ultimo_fim:
            escolhidos.append(x)
            ultimo_fim = x.fim
    return sum(x.valor for x in escolhidos), escolhidos
