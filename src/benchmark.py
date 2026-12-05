"""Gera CSVs e graficos dos tres algoritmos em ``data/``."""

import csv
import math
import sys
import time
import tracemalloc
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from alinhamento import alinhar
from bellman_ford import bellman_ford_iteracoes
from dados import Pedido
from interval_scheduling import (
    resolver_iterativo,
    resolver_recursivo,
    resolver_recursivo_sem_memo,
)


TAMANHOS = (10, 100, 1_000, 10_000)
TAMANHOS_SEM_MEMO = (10, 15, 20, 25, 30)
DIRETORIO_DADOS = Path(__file__).resolve().parent.parent / "data"


def medir(funcao, *args, medir_memoria=False, medir_recursao=False):
    """Mede uma execucao e captura RecursionError sem interromper o benchmark."""
    profundidade = 0
    profundidade_maxima = 0

    def observar_pilha(frame, evento, _arg):
        nonlocal profundidade, profundidade_maxima
        if frame.f_code.co_name == "m_compute_opt":
            if evento == "call":
                profundidade += 1
                profundidade_maxima = max(profundidade_maxima, profundidade)
            elif evento == "return":
                profundidade -= 1

    if medir_memoria:
        tracemalloc.start()
    if medir_recursao:
        sys.setprofile(observar_pilha)

    inicio = time.perf_counter()
    status = "ok"
    resultado = None
    try:
        resultado = funcao(*args)
    except RecursionError:
        status = "RecursionError"
    finally:
        tempo = time.perf_counter() - inicio
        if medir_recursao:
            sys.setprofile(None)
        if medir_memoria:
            _, memoria_pico = tracemalloc.get_traced_memory()
            tracemalloc.stop()
        else:
            memoria_pico = 0

    return resultado, tempo, memoria_pico / 1024, profundidade_maxima, status


def salvar_csv(caminho, linhas):
    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=linhas[0].keys())
        escritor.writeheader()
        escritor.writerows(linhas)


def grafico_intervalos(linhas, caminho):
    plt.figure(figsize=(7, 5))
    for versao in ("iterativo", "recursivo"):
        pontos = [x for x in linhas if x["versao"] == versao and x["status"] == "ok"]
        plt.loglog(
            [x["n"] for x in pontos],
            [x["tempo_s"] for x in pontos],
            "o-",
            label=versao,
        )
    iterativos = [x for x in linhas if x["versao"] == "iterativo"]
    base = iterativos[0]
    fator = base["tempo_s"] / (base["n"] * math.log2(base["n"]))
    plt.loglog(
        [x["n"] for x in iterativos],
        [fator * x["n"] * math.log2(x["n"]) for x in iterativos],
        "--",
        label="referencia O(n log n)",
    )
    finalizar_grafico("Interval scheduling", "n", caminho)


def grafico_alinhamento(linhas, caminho):
    trabalhos = [x["m"] * x["n"] for x in linhas]
    fator = linhas[0]["tempo_s"] / trabalhos[0]
    plt.figure(figsize=(7, 5))
    plt.loglog(trabalhos, [x["tempo_s"] for x in linhas], "o-", label="medido")
    plt.loglog(trabalhos, [fator * x for x in trabalhos], "--", label="referencia O(mn)")
    finalizar_grafico("Alinhamento", "m x n", caminho)


def grafico_bellman_ford(linhas, caminho):
    plt.figure(figsize=(7, 5))
    for parada in ("sim", "nao"):
        pontos = [x for x in linhas if x["parada_antecipada"] == parada]
        plt.loglog(
            [x["n"] for x in pontos],
            [x["tempo_s"] for x in pontos],
            "o-",
            label=f"parada: {parada}",
        )
    sem_parada = [x for x in linhas if x["parada_antecipada"] == "nao"]
    base = sem_parada[0]
    fator = base["tempo_s"] / (base["n"] * base["m"])
    plt.loglog(
        [x["n"] for x in sem_parada],
        [fator * x["n"] * x["m"] for x in sem_parada],
        "--",
        label="referencia O(nm)",
    )
    finalizar_grafico("Bellman-Ford", "n", caminho)


def finalizar_grafico(titulo, eixo_x, caminho):
    plt.title(titulo)
    plt.xlabel(eixo_x)
    plt.ylabel("tempo (s)")
    plt.grid(True, which="both", linestyle=":")
    plt.legend()
    plt.tight_layout()
    plt.savefig(caminho, dpi=150)
    plt.close()


def benchmark_intervalos(tamanhos, diretorio):
    linhas = []
    for n in tamanhos:
        # Todos se sobrepoem: p(j) = 0 e a chamada recursiva percorre j-1.
        # Assim o benchmark exibe de forma deterministica o limite da pilha.
        pedidos = [Pedido(f"P{i}", 0, i + 1, 1) for i in range(n)]
        for versao, funcao in (
            ("iterativo", resolver_iterativo),
            ("recursivo", resolver_recursivo),
        ):
            _, tempo, memoria, profundidade, status = medir(
                funcao,
                pedidos,
                medir_memoria=True,
                medir_recursao=versao == "recursivo",
            )
            linhas.append(
                {
                    "n": n,
                    "versao": versao,
                    "tempo_s": tempo,
                    "memoria_pico_kib": memoria,
                    "profundidade_recursao": profundidade,
                    "status": status,
                }
            )
    salvar_csv(diretorio / "interval_scheduling.csv", linhas)
    grafico_intervalos(linhas, diretorio / "interval_scheduling.png")


def benchmark_alinhamento(tamanhos, diretorio):
    linhas = []
    for n in tamanhos:
        m = min(n, 100)
        x = ("abcde" * (m // 5 + 1))[:m]
        y = ("abXde" * (n // 5 + 1))[:n]
        _, tempo, _, _, status = medir(alinhar, x, y)
        linhas.append({"m": m, "n": n, "tempo_s": tempo, "status": status})
    salvar_csv(diretorio / "alinhamento.csv", linhas)
    grafico_alinhamento(linhas, diretorio / "alinhamento.png")


def grafo_esparso(n):
    nos = [f"v{i}" for i in range(n - 1)] + ["t"]
    arestas = [(nos[i], nos[i + 1], 1) for i in range(n - 2, -1, -1)]
    return nos, arestas, "t"


def benchmark_bellman_ford(tamanhos, diretorio):
    linhas = []
    for n in tamanhos:
        nos, arestas, destino = grafo_esparso(n)
        for parada in (True, False):
            resultado, tempo, _, _, status = medir(
                bellman_ford_iteracoes, nos, arestas, destino, parada
            )
            iteracoes = resultado[3] if resultado is not None else 0
            linhas.append(
                {
                    "n": n,
                    "m": len(arestas),
                    "parada_antecipada": "sim" if parada else "nao",
                    "iteracoes": iteracoes,
                    "tempo_s": tempo,
                    "status": status,
                }
            )
    salvar_csv(diretorio / "bellman_ford.csv", linhas)
    grafico_bellman_ford(linhas, diretorio / "bellman_ford.png")


def grafico_sem_memo(linhas, caminho):
    plt.figure(figsize=(7, 5))
    for versao in ("sem_memoizacao", "iterativo"):
        pontos = [x for x in linhas if x["versao"] == versao]
        plt.semilogy(
            [x["n"] for x in pontos], [x["tempo_s"] for x in pontos], "o-", label=versao
        )
    sem_memo = [x for x in linhas if x["versao"] == "sem_memoizacao"]
    base = sem_memo[0]
    fi = (1 + math.sqrt(5)) / 2
    plt.semilogy(
        [x["n"] for x in sem_memo],
        [base["tempo_s"] * fi ** (x["n"] - base["n"]) for x in sem_memo],
        "--",
        label="referencia fibonacci (1,618^n)",
    )
    finalizar_grafico("Interval scheduling: com e sem memoizacao", "n", caminho)


def benchmark_sem_memoizacao(tamanhos, diretorio):
    """Recursao pura exige p(j) = j-2 para ser exponencial (T(j) = T(j-1) + T(j-2))."""
    linhas = []
    for n in tamanhos:
        pedidos = [Pedido(f"P{i}", i, i + 2, 1) for i in range(n)]
        for versao, funcao in (
            ("sem_memoizacao", resolver_recursivo_sem_memo),
            ("iterativo", resolver_iterativo),
        ):
            _, tempo, _, _, status = medir(funcao, pedidos)
            linhas.append({"n": n, "versao": versao, "tempo_s": tempo, "status": status})
    salvar_csv(diretorio / "sem_memoizacao.csv", linhas)
    grafico_sem_memo(linhas, diretorio / "sem_memoizacao.png")


def executar_benchmarks(
    tamanhos=TAMANHOS, diretorio=DIRETORIO_DADOS, tamanhos_sem_memo=TAMANHOS_SEM_MEMO
):
    diretorio = Path(diretorio)
    diretorio.mkdir(parents=True, exist_ok=True)
    benchmark_intervalos(tamanhos, diretorio)
    benchmark_sem_memoizacao(tamanhos_sem_memo, diretorio)
    benchmark_alinhamento(tamanhos, diretorio)
    benchmark_bellman_ford(tamanhos, diretorio)
    print(f"Resultados salvos em: {diretorio}")


if __name__ == "__main__":
    executar_benchmarks()
