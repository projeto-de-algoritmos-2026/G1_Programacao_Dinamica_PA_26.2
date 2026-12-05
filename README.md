# G1_Programacao_Dinamica_PA_26.2

Sistema de apoio a um entregador autônomo, com 3 algoritmos de Programação Dinâmica em sequência:

1. **Alinhamento** corrige o endereço digitado à mão (iterativo).
2. **Interval scheduling com peso** escolhe os pedidos a aceitar (iterativo e recursivo).
3. **Bellman-Ford** traça a rota de menor custo, com cashback como aresta negativa (iterativo).

**Equipe:** Maria e Anaju

**Vídeo de apresentação:** _[colar o link aqui depois de subir]_

## Problema, entrada e saída

Um entregador recebe pedidos com endereço digitado à mão, janela de horário e valor de frete. O sistema responde a três perguntas, uma por algoritmo, e o `main.py` encadeia as três.

| Algoritmo | Problema real | Entrada | Saída |
|---|---|---|---|
| Alinhamento | Qual endereço do cadastro o texto digitado representa | Endereço digitado e cadastro | Endereço mais próximo e custo de edição |
| Interval scheduling com peso | Quais pedidos aceitar, se vários se sobrepõem | Pedidos (início, fim, valor) | Subconjunto compatível de maior valor |
| Bellman-Ford | Qual a rota mais barata, com cashback como custo negativo | Grafo com pesos negativos e destino | Menor custo, rota e aviso de ciclo negativo |

Fluxo: **endereços corrigidos → pedidos escolhidos → rota de menor custo.**

## Estrutura

```
src/dados.py                 gerador de pedidos, endereços e grafos (semente fixa)
src/interval_scheduling.py   iterativo + recursivo (memoizado)
src/alinhamento.py           iterativo
src/bellman_ford.py          iterativo
src/main.py                  fluxo completo
src/benchmark.py             CSVs e gráficos em data/
tests/                       pytest
```

## Como rodar

```bash
pip install -r requirements.txt
pytest
cd src && python main.py        # fluxo completo
cd src && python benchmark.py   # gera CSVs e gráficos em data/ (leva cerca de 15 s)
```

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

`src/main.py` corrige os endereços digitados, escolhe os pedidos de maior valor e reconstrói a rota de menor custo. `src/benchmark.py` mede os três algoritmos com n = 10, 100, 1.000 e 10.000 e grava CSV e gráfico log-log (com a curva teórica de referência) em `data/`.

## Comparação: interval scheduling iterativo × recursivo

As duas versões têm a mesma recorrência e o mesmo custo, O(n) depois de ordenar, e devolvem o mesmo valor e os mesmos pedidos (testado em 30 entradas aleatórias). A diferença está na pilha:

- **Recursiva:** `M-Compute-Opt` chama `j-1` e `p(j)`, então a profundidade chega a n. O Python limita a recursão a cerca de 1.000 chamadas e levanta `RecursionError`. O código não aumenta esse limite de propósito.
- **Iterativa:** um laço de 1 a n, sem pilha e sem limite de n. Foi mais rápida em todos os tamanhos medidos.
- **Sem memoização:** a recursão pura é exponencial, como no slide (`resolver_recursivo_sem_memo`, medida logo abaixo).

Medido no pior caso para a pilha (todos os pedidos se sobrepõem, então `p(j) = 0`):

| n | Iterativo (s) | Recursivo (s) | Profundidade | Pico de memória, it. / rec. (KiB) | Status da recursiva |
|---|---|---|---|---|---|
| 10 | 0,00008 | 0,00024 | 11 | 0,9 / 4,5 | ok |
| 100 | 0,00035 | 0,0010 | 101 | 8,2 / 26,1 | ok |
| 1.000 | 0,0038 | 0,050 | 994 | 80,6 / 327,7 | **RecursionError** |
| 10.000 | 0,056 | 0,098 | 994 | 719,0 / 657,6 | **RecursionError** |

Onde a recursiva falha, o tempo e a memória são os de uma execução interrompida, então não comparam com o iterativo. O que vale é o ponto de falha: entre n = 100 e n = 1.000. No gráfico, a curva laranja termina em n = 100.

![Interval scheduling](data/interval_scheduling.png)

**Por que a memoização importa.** A recursão pura chama `OPT(j-1)` e `OPT(p(j))` sem guardar resultados. Quando `p(j) = j-2`, o número de chamadas segue Fibonacci, crescendo cerca de 1,618 vezes a cada pedido a mais. Instância usada: pedidos `[i, i+2)`, com `p(j) = j-2`.

| n | Sem memoização (s) | Iterativo (s) |
|---|---|---|
| 10 | 0,0001 | 0,00002 |
| 15 | 0,0009 | 0,00003 |
| 20 | 0,0086 | 0,00004 |
| 25 | 0,072 | 0,00003 |
| 30 | 0,69 | 0,00004 |

A cada 5 pedidos a mais o tempo sem memoização sobe cerca de 10 vezes (1,618⁵ ≈ 11), enquanto o iterativo continua em O(n). Dados em `data/sem_memoizacao.csv`.

![Sem memoização](data/sem_memoizacao.png)

## Resultados experimentais

Valores de uma execução (Python 3.12, `python benchmark.py`). Os tempos variam de máquina para máquina, mas o formato das curvas não.

**Alinhamento** (m limitado a 100; o tempo acompanha m·n):

| m | n | m·n | Tempo (s) |
|---|---|---|---|
| 10 | 10 | 100 | 0,00007 |
| 100 | 100 | 10.000 | 0,0038 |
| 100 | 1.000 | 100.000 | 0,044 |
| 100 | 10.000 | 1.000.000 | 0,62 |

Multiplicar m·n por 10 multiplica o tempo por cerca de 10, como em O(mn). O espaço também cresce com m·n, porque a tabela inteira é guardada (o algoritmo de Hirschberg reduz isso a O(m + n), mas não foi implementado).

![Alinhamento](data/alinhamento.png)

**Bellman-Ford** (grafo em cadeia, com `m = n − 1`):

| n | m | Iterações com parada antecipada | Iterações sem parada | Tempo com parada (s) | Tempo sem parada (s) |
|---|---|---|---|---|---|
| 10 | 9 | 2 | 10 | 0,00001 | 0,00003 |
| 100 | 99 | 2 | 100 | 0,00006 | 0,0010 |
| 1.000 | 999 | 2 | 1.000 | 0,0006 | 0,14 |
| 10.000 | 9.999 | 2 | 10.000 | 0,011 | 13,5 |

Sem a parada antecipada o tempo cresce como n·m (quadrático neste grafo). Com ela, neste grafo, bastam 2 iterações. **Isso é o melhor caso:** as arestas estão listadas do destino para a origem, então a informação se propaga em uma única passagem. Em um grafo com arestas em ordem ruim, a economia seria menor, e o pior caso continua O(mn).

![Bellman-Ford](data/bellman_ford.png)

## Experimentos discutidos

1. **Iterativo × recursivo e memoização:** a seção de comparação acima, incluindo o crescimento exponencial sem memoização.
2. **Guloso falha com pesos:** no exemplo A/B/C/D o guloso dá 70 e a PD dá 75. Também há o caso peso 999 × 1 em `tests/test_interval_scheduling.py`.
3. **Bellman-Ford × Dijkstra:** em `grafo_exemplo_negativo` o Dijkstra devolve 1 e o Bellman-Ford devolve 0 (`tests/test_bellman_ford.py`).
4. **Ciclo negativo:** `grafo_com_ciclo_negativo` é detectado e `main.py` avisa em vez de imprimir uma rota.
5. **Parada antecipada:** tabela do Bellman-Ford acima.

## Exemplo de execução

```
$ cd src && python main.py
=== Enderecos corrigidos ===
'Qd 5 Cj B' -> 'Quadra 5 Conjunto B' (custo 10)
'quadra 7 conj a' -> 'Quadra 7 Conjunto A' (custo 4)
'Qd 12 Cj C' -> 'Quadra 12 Conjunto C' (custo 10)
'Av das Palmeiras 100' -> 'Avenida das Palmeiras 100' (custo 5)
'Av. Palmeiras 100' -> 'Avenida das Palmeiras 100' (custo 9)
'R das Flores 25' -> 'Rua das Flores 25' (custo 2)
'Rua do Comercio 301' -> 'Rua do Comercio 310' (custo 2)
'Al dos Ipes 48' -> 'Alameda dos Ipes 48' (custo 5)
'Trav da Paz 9' -> 'Travessa da Paz 9' (custo 4)

=== Pedidos escolhidos ===
B: 10:00 - 12:00, valor R$ 50
D: 12:00 - 14:00, valor R$ 25
Valor total: R$ 75

=== Rota de menor custo ===
N0 -> N1 -> t
Custo total: 0
```

Os custos de alinhamento são altos para abreviações (`Qd`, `Cj`), mas o que decide é o custo relativo entre os candidatos do cadastro, e os 9 endereços de exemplo foram corrigidos para o endereço certo.

## Conclusão

- A PD resolve os três problemas onde a abordagem ingênua falha: o guloso perde para o interval scheduling com peso, o Dijkstra erra com cashback e o custo de comparar endereços exige a tabela de alinhamento.
- Iterativo e recursivo têm o mesmo O(n) depois de ordenar, mas só o iterativo escala. O limite de recursão do Python derruba a versão recursiva já em n = 1.000.
- Bellman-Ford é O(mn) e mais lento que o Dijkstra, mas é o que aceita arestas negativas e detecta ciclo negativo. A parada antecipada ajuda muito na prática.
- Limitações: o alinhamento guarda a tabela inteira (O(mn) de espaço) e o ciclo negativo só é detectado quando alcança o destino.

## Vídeo

[Assista à apresentação do projeto](https://youtu.be/fcRffY5gBKk)
