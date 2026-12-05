from benchmark import executar_benchmarks
from main import executar_fluxo, main


def test_fluxo_completo(capsys):
    resultado = executar_fluxo()

    assert all(correta for *_, correta in resultado["correcoes"])
    assert [pedido.id for pedido in resultado["pedidos"]] == ["B", "D"]
    assert resultado["valor_total"] == 75
    assert not resultado["ciclo_negativo"]
    assert resultado["rota"][0] == resultado["origem"]
    assert resultado["rota"][-1] == resultado["destino"]

    main()
    saida = capsys.readouterr().out
    assert "Enderecos corrigidos" in saida
    assert "Pedidos escolhidos" in saida
    assert "Rota de menor custo" in saida


def test_benchmark_gera_csvs_e_graficos(tmp_path):
    executar_benchmarks(tamanhos=(10,), diretorio=tmp_path, tamanhos_sem_memo=(10,))

    for nome in ("interval_scheduling", "sem_memoizacao", "alinhamento", "bellman_ford"):
        assert (tmp_path / f"{nome}.csv").stat().st_size > 0
        assert (tmp_path / f"{nome}.png").stat().st_size > 0
