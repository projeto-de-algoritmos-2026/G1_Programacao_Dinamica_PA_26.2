"""Executa o fluxo completo do sistema de entregas."""

from alinhamento import corrigir_endereco
from bellman_ford import bellman_ford, reconstruir_rota
from dados import (
    gerar_cadastro,
    gerar_enderecos_digitados,
    gerar_grafo,
    pedidos_exemplo,
)
from interval_scheduling import resolver_iterativo


def executar_fluxo():
    """Corrige enderecos, escolhe pedidos e calcula a rota de menor custo."""
    cadastro = gerar_cadastro()
    correcoes = []
    for digitado, esperado in gerar_enderecos_digitados():
        corrigido, custo = corrigir_endereco(digitado, cadastro)
        correcoes.append((digitado, corrigido, custo, corrigido == esperado))

    valor_total, pedidos = resolver_iterativo(pedidos_exemplo())

    nos, arestas, destino = gerar_grafo()
    origem = nos[0]
    distancias, sucessores, ciclo_negativo = bellman_ford(nos, arestas, destino)
    rota = None if ciclo_negativo else reconstruir_rota(sucessores, origem, destino)

    return {
        "correcoes": correcoes,
        "valor_total": valor_total,
        "pedidos": pedidos,
        "origem": origem,
        "destino": destino,
        "custo_rota": distancias[origem],
        "rota": rota,
        "ciclo_negativo": ciclo_negativo,
    }


def main():
    resultado = executar_fluxo()

    print("=== Enderecos corrigidos ===")
    for digitado, corrigido, custo, _ in resultado["correcoes"]:
        print(f"{digitado!r} -> {corrigido!r} (custo {custo})")

    print("\n=== Pedidos escolhidos ===")
    for pedido in resultado["pedidos"]:
        print(
            f"{pedido.id}: {pedido.inicio // 60:02d}:{pedido.inicio % 60:02d} - "
            f"{pedido.fim // 60:02d}:{pedido.fim % 60:02d}, valor R$ {pedido.valor}"
        )
    print(f"Valor total: R$ {resultado['valor_total']}")

    print("\n=== Rota de menor custo ===")
    if resultado["ciclo_negativo"]:
        print("Nao foi possivel calcular: ciclo negativo detectado.")
    elif resultado["rota"] is None:
        print("Nao existe rota ate o destino.")
    else:
        print(" -> ".join(resultado["rota"]))
        print(f"Custo total: {resultado['custo_rota']}")


if __name__ == "__main__":
    main()
