# G1_Programacao_Dinamica_PA_26.2

Sistema de apoio a um entregador autônomo, com 3 algoritmos de Programação Dinâmica em sequência:

1. **Alinhamento** corrige o endereço digitado à mão (iterativo).
2. **Interval scheduling com peso** escolhe os pedidos a aceitar (iterativo e recursivo).
3. **Bellman-Ford** traça a rota de menor custo, com cashback como aresta negativa (iterativo).

**Equipe:** Maria e Anaju

## Como rodar

```bash
pip install -r requirements.txt
pytest
```

## Assinaturas combinadas

Todas as funções ficam em `src/`. Pedidos são `Pedido(id, inicio, fim, valor)`, com horários em minutos.

| Módulo | Função | Retorno |
|---|---|---|
| `interval_scheduling.py` | `resolver_iterativo(pedidos)` | `(valor_total, [Pedido])` |
| `interval_scheduling.py` | `resolver_recursivo(pedidos)` | `(valor_total, [Pedido])` |
| `alinhamento.py` | `alinhar(x, y)` | `(custo, alinhamento)` |
| `alinhamento.py` | `corrigir_endereco(digitado, cadastro)` | `(endereco_do_cadastro, custo)` |
| `bellman_ford.py` | `bellman_ford(nos, arestas, destino)` | `(dist, rota_por_no, ciclo_negativo)` |

`dados.py` fornece `gerar_pedidos`, `gerar_cadastro`, `gerar_enderecos_digitados` e `gerar_grafo`, que devolve `(nos, arestas, destino)` com `arestas = [(u, v, custo)]`. A semente é fixa, então os resultados são reprodutíveis.

## Interval scheduling com peso

**Problema.** Cada pedido é um intervalo `[início, fim)` com um valor de frete, e o entregador faz um por vez. Queremos o subconjunto sem sobreposição de maior valor total. Pedidos que se encostam (`fim_i == início_j`) são compatíveis.

**Por que PD.** O guloso "pegar o que termina primeiro" ignora o valor. No exemplo do enunciado ele escolhe A + C = 70, enquanto a PD acha B + D = 75.

| Pedido | Janela | Valor |
|---|---|---|
| A | 9h–11h | 30 |
| B | 10h–12h | 50 |
| C | 11h–13h | 40 |
| D | 12h–14h | 25 |

**Estratégia.**
1. Ordenar os pedidos por horário de fim.
2. Calcular `p(j)`, o maior `i < j` com `fim_i <= início_j` (ou 0), por busca binária.
3. Preencher `M[j]`, o valor ótimo usando só os `j` primeiros pedidos.
4. Recuperar a solução percorrendo `M` de trás para frente (`Find-Solution`).

**Recorrência.**

```
OPT(0) = 0
OPT(j) = max( v_j + OPT(p(j)),  OPT(j-1) )
```

**Duas versões** (`src/interval_scheduling.py`):
- `resolver_iterativo` preenche `M[1..n]` em um laço.
- `resolver_recursivo` implementa `M-Compute-Opt` com memoização. Ela não altera o limite de recursão do Python, então levanta `RecursionError` quando n é grande (o teste usa n = 5000).
- `resolver_recursivo_sem_memo` e `guloso_termina_primeiro` existem só para as demonstrações: recursão exponencial e falha do guloso.

**Complexidade.**

| Etapa | Tempo | Espaço |
|---|---|---|
| Ordenar + calcular `p(j)` | O(n log n) | O(n) |
| Preencher `M` (iterativo ou recursivo memoizado) | O(n) | O(n) |
| `Find-Solution` | O(n) | O(n) |

O total é O(n log n), dominado pela ordenação. A versão recursiva tem o mesmo custo assintótico, mas usa pilha de profundidade até n. A iterativa não tem esse limite. A comparação medida fica na seção de resultados.

## Alinhamento

**Problema.** Um endereco digitado pode conter abreviacoes ou erros. O alinhamento
mede o custo de transformar esse texto em cada endereco cadastrado, permitindo
escolher o de menor custo.

**Estrategia.** O algoritmo iterativo preenche uma tabela `M` de dimensoes
`(m + 1) x (n + 1)`. Cada celula guarda o menor custo para alinhar os prefixos
`x[0:i]` e `y[0:j]`. Depois, percorre a tabela do fim para o inicio para recuperar
as duas sequencias alinhadas, usando `-` para representar gaps. Na correcao de
enderecos, a comparacao ignora diferencas entre maiusculas e minusculas, mas o
texto devolvido e exatamente o que esta no cadastro.

**Recorrencia.** Com `delta = 1` para gap e `alpha = 1` para caracteres diferentes:

```
M(i, 0) = i * delta
M(0, j) = j * delta
M(i, j) = min(
    M(i-1, j-1) + (0 se x[i] == y[j], senao alpha),
    M(i-1, j) + delta,
    M(i, j-1) + delta
)
```

**Complexidade.** Para textos de tamanhos `m` e `n`, o preenchimento e a
recuperacao usam tempo O(mn) e a tabela usa espaco O(mn). Para um cadastro com
`k` enderecos de tamanho maximo `n`, a busca custa O(kmn).

Exemplo:

```python
from alinhamento import corrigir_endereco

endereco, custo = corrigir_endereco(
    "Qd 5 Cj B",
    ["Rua das Flores 25", "Quadra 5 Conjunto B"],
)
# endereco == "Quadra 5 Conjunto B"
```

## Bellman-Ford

_A cargo da Maria (dia 3)._
