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
python src/main.py
python src/benchmark.py
```

O `main.py` mostra no terminal os endereços corrigidos, os pedidos escolhidos e
a rota de menor custo. O `benchmark.py` mede os tamanhos 10, 100, 1.000 e 10.000
e grava os CSVs e gráficos em `data/`.

## Assinaturas combinadas

Todas as funções ficam em `src/`. Pedidos são `Pedido(id, inicio, fim, valor)`, com horários em minutos.

| Módulo | Função | Retorno |
|---|---|---|
| `interval_scheduling.py` | `resolver_iterativo(pedidos)` | `(valor_total, [Pedido])` |
| `interval_scheduling.py` | `resolver_recursivo(pedidos)` | `(valor_total, [Pedido])` |
| `alinhamento.py` | `alinhar(x, y)` | `(custo, alinhamento)` |
| `alinhamento.py` | `corrigir_endereco(digitado, cadastro)` | `(endereco_do_cadastro, custo)` |
| `bellman_ford.py` | `bellman_ford(nos, arestas, destino)` | `(dist, sucessor, ciclo_negativo)` |
| `bellman_ford.py` | `reconstruir_rota(sucessor, origem, destino)` | `[no, ...]` ou `None` |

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

**Problema.** Cada trecho tem um custo. Um posto parceiro com cashback vira uma aresta de custo negativo, e aí o Dijkstra erra: ele fecha um nó cedo demais e nunca revê o custo quando aparece o desconto. O Bellman-Ford aceita arestas negativas e ainda detecta ciclo negativo, que seria um loop de cashback infinito e na prática indica dado inconsistente.

**Exemplo em que o Dijkstra erra** (`grafo_exemplo_negativo`): `s→t` custa 1 e `s→a→b→t` custa 2 + (−4) + 2 = 0. O Dijkstra devolve 1, o Bellman-Ford devolve 0 (testado em `tests/test_bellman_ford.py`).

**Estratégia.** Calcula o menor custo de cada nó até o destino `t`, como no slide.
1. `M[t] = 0` e `M[v] = ∞` para os demais; `sucessor[v]` guarda o próximo nó da melhor rota.
2. Em cada iteração, para cada aresta `(v, w)` com custo `c`, se `c + M[w] < M[v]`, atualiza `M[v]` e `sucessor[v] = w`.
3. **Parada antecipada:** se uma iteração não muda nenhum `M[v]`, termina.
4. **Ciclo negativo:** sem ciclo negativo, `n − 1` iterações bastam. Se a iteração `n` ainda altera algum `M[v]`, há ciclo negativo.
5. A rota sai seguindo os sucessores de qualquer origem até `t` (`reconstruir_rota`).

**Recorrência.**

```
OPT(0, t) = 0,   OPT(0, v) = ∞  (v ≠ t)
OPT(i, v) = min( OPT(i-1, v),  min_{(v,w) ∈ E} { c_vw + OPT(i-1, w) } )
```

**Complexidade.**

| | Tempo | Espaço |
|---|---|---|
| Bellman-Ford | O(m·n) | O(m + n) |

Cada iteração percorre as `m` arestas, e há no máximo `n` iterações. O espaço é só o vetor `M` e `sucessor`, e não a tabela `n × n` da recorrência, porque cada iteração só precisa da anterior. Com a parada antecipada o pior caso continua O(m·n), mas na prática costuma terminar bem antes de `n − 1` (`bellman_ford_iteracoes` devolve a contagem, para o benchmark).

**Limitação.** O ciclo negativo só é detectado se alcançar o destino, porque o algoritmo mede custos *até* `t`. Um ciclo negativo isolado não afeta nenhuma rota e é ignorado (há teste para isso). Quando `ciclo_negativo` é `True`, `dist` e `sucessor` não são confiáveis.

**Exemplo.**

```python
from dados import grafo_exemplo_negativo
from bellman_ford import bellman_ford, reconstruir_rota

nos, arestas, t = grafo_exemplo_negativo()
dist, sucessor, ciclo = bellman_ford(nos, arestas, t)
# dist["s"] == 0, ciclo == False
# reconstruir_rota(sucessor, "s", t) == ["s", "a", "b", "t"]
```

## Integração e benchmark

O fluxo em `src/main.py` usa diretamente as APIs dos três módulos: primeiro
corrige os endereços digitados, depois seleciona o conjunto de pedidos de maior
valor e por fim reconstrói a rota de menor custo até o destino.

O `src/benchmark.py` gera estes artefatos:

| Algoritmo | CSV | Gráfico log-log |
|---|---|---|
| Interval scheduling | `data/interval_scheduling.csv` | `data/interval_scheduling.png` |
| Alinhamento | `data/alinhamento.csv` | `data/alinhamento.png` |
| Bellman-Ford | `data/bellman_ford.csv` | `data/bellman_ford.png` |

O CSV de interval scheduling compara tempo e memória das versões iterativa e
recursiva, registra a profundidade máxima observada e marca `RecursionError`
quando a pilha estoura. O alinhamento relaciona o tempo ao produto `m × n`. O
Bellman-Ford registra o número de arestas e de iterações com e sem parada
antecipada. Os gráficos incluem as curvas teóricas O(n log n), O(mn) e O(nm).
