# Mudanças de código entre os dois testes RF × NN (KuHAR, unlearning no round 20)

**Escrito para:** pesquisador do projeto (registro interno das mudanças que afetam a comparação).
**Referência de código:** commits `cd0fb8b` e `7a35fa3`; as alterações abaixo estão no working tree (ainda não commitadas).
**Comparação de resultados:** [comparacao_ieee_vs_atual_rf_nn.md](comparacao_ieee_vs_atual_rf_nn.md).

---

## 1. Os dois testes

| | Teste A: figuras IEEE | Teste B: comparação atual (seeds) |
|---|---|---|
| Figura | `figures/ieee_comparison/` | `figures/comparacao_rf_nn_2026-12-17/` |
| Script | `scripts/ieee_comparison.py` (sem alterações) | `scripts/comparar_rf_nn_seeds.py` (novo) |
| RF | run **5** (antes da correção de vazamento) | run **9** (depois da correção) |
| NN "antes" | run **36** (10 clientes, 40 rounds, sem seed) | runs **42, 44, 46** (seeds 1, 2, 3) |
| NN "depois" | run **37** (sem cliente 0, 40 rounds, sem seed) | runs **43, 45, 47** (seeds 1, 2, 3) |
| Métrica F1 da NN | **ponderada** (código antigo) | **macro** (código novo) |
| Janela de rounds | RF: 1–20 e 21–40; NN: 1–40 | RF e NN: 0–19 e 20–39 |

---

## 2. Mudanças no RF (servidor)

### 2.1 `fedt/server.py`, método `_reset_server_sync` (~linha 444)

- **Antes:** `self.strategy = FedForest(self.model)`. A exclusão do cliente esquecido era perdida no reset ao fim de cada round. A partir do round 21, a validação do servidor voltava a usar os dados do cliente 0 para escolher árvores.
- **Depois:** `FedForest(self.model, excluded_clients=self.blocked_clients if self.blocked_clients else None)`.
- **Efeito nos testes:** a run 5 (teste A) tem o vazamento nos rounds 21–40. A run 9 (teste B) não tem. Os rounds 1–20 são idênticos nas duas.
- **Documentação:** [correcao_unlearning_validacao.md](correcao_unlearning_validacao.md) e `tests/test_unlearning_validacao.py` (3/3 testes passando).

Nenhuma alteração no código de métricas do RF. O RF já usava F1, precisão e recall **macro** em `fedt/client_utils.py` (linhas 78–91) desde o commit inicial, e o mesmo vale para o teste A e o teste B.

---

## 3. Mudanças na NN (`neural_network_training/`)

Alterações em `train_federated_nn_8layers_all_clients.py` e `train_federated_nn_8layers_without_client0.py`. As duas têm o mesmo conjunto de alterações (25 linhas em cada arquivo no `git diff`).

### 3.1 Seeds (novo)

| Onde | O que foi adicionado |
|---|---|
| `main()` | argumento `--seed` (padrão 0) e chamada `_seed_everything(args.seed)` |
| `_seed_everything(seed)` (nova função) | fixa `random`, `numpy` e `torch` |
| `FlowerClient.__init__` | `self.seed = seed` e `_seed_everything(seed + client_id)` |
| `FlowerClient.fit` | `torch.manual_seed(seed * 1000003 + client_id * 1009 + server_round)` antes do `DataLoader`, para que o embaralhamento de cada round seja reprodutível |
| `_build_client_fn` e `main()` | repassam `seed` até o cliente |
| `_write_run_meta` | grava `"seed"` no `_run_meta.json` |

O que a seed controla: inicialização dos pesos e ordem dos lotes. Não controla a divisão dos dados entre clientes, que usa `partition_seed = 42` em `fedt/config.toml`.

**Efeito nos resultados:** as runs 36 e 37 não têm seed. As runs 42–47 têm. Por isso só as runs 42–47 entram na comparação com faixa de variação.

### 3.2 Métrica F1 (corrigida)

| Campo em `nn_client-id-X.json` | Antes (teste A) | Depois (teste B) |
|---|---|---|
| `f1_score` | **ponderado** (`f1w`) | **macro** (`f1m`) |
| `f1_weighted` | não existia | ponderado (`f1w`), gravado à parte |
| retorno de `evaluate` (`"f1_score"`) | `f1w` | `f1m` |

Efeito medido nas runs 42, 44 e 46 (média dos clientes, 40 rounds): F1 ponderado 0,865 contra F1 macro 0,831. A diferença de cerca de 0,03 é o que o teste A carrega a mais.

### 3.3 Metadados

`_run_meta.json` ganhou `"seed"` e `"metricas": {"f1_score": "macro", "f1_weighted": "weighted"}`. Runs sem o campo `"metricas"` (como 36 e 37) são de antes da mudança e o campo `f1_score` delas é ponderado. Isso é o único jeito de distinguir as duas versões nos arquivos, por isso o script de comparação só aceita runs com `"seed"`.

### 3.4 Itens que continuam iguais nos dois testes (e geram diferença com o RF)

- **Precisão e recall da NN são ponderados** (`average="weighted"`, linhas 662–663 de `train_federated_nn_8layers_all_clients.py` e 680–681 de `train_federated_nn_8layers_without_client0.py`). O RF usa macro (`fedt/client_utils.py`). Não é um erro de código, mas é uma diferença de métrica entre os dois lados. Consequência: o recall ponderado é igual à acurácia (propriedade matemática do F1 ponderado com recall ponderado), o que se vê nas figuras IEEE, em que recall e acurácia da NN são idênticos (0,862 e 0,862; 0,667 e 0,667).
- **Matriz de confusão normalizada por linha** (`normalize="true"`). Ao recalcular F1 a partir da matriz, os valores não batem com os gravados. Quem for usar a matriz para outra análise precisa saber disso.

---

## 4. Scripts de análise

| Arquivo | Estado | Mudança relevante |
|---|---|---|
| `scripts/ieee_comparison.py` | tracked, sem diff | usa `kuhar_preprocessed_fft-36` e `-37` para a NN e `_5` para o RF. Os comentários no topo dizem "NN-33" e "NN-34", mas os caminhos apontam para 36 e 37. A legenda da tabela `table_rf_vs_nn.tex` diz "rounds 1–20" para o cenário A, mas a NN usa 40 rounds. |
| `scripts/comparar_rf_nn_seeds.py` | novo (untracked) | ver 4.1 |
| `neural_network_training/rodar_nn_seeds.sh` | novo (untracked) | roda seeds 1, 2, 3 para ANTES (10 clientes) e DEPOIS (9 clientes), 40 rounds cada |

### 4.1 Correções feitas em `comparar_rf_nn_seeds.py`

1. **Desvio sempre zero:** a função `faixa` recebia uma lista de uma linha só, então o `std` entre seeds sempre dava 0. Substituída por `desvio(valores_por_seed)`.
2. **Média do período errada:** a mesma função devolvia uma média por coluna e o código pegava só a primeira posição, ou seja, a **seed 1**. Agora a média é calculada sobre as seeds.

Efeito: as linhas de período da tabela mudaram. Exemplo, acurácia da NN antes do unlearning: era 0,8272 ± 0,0000 (seed 1), agora é 0,8313 ± 0,0050 (média das três seeds). As curvas da figura não mudaram, porque o gráfico não usava essa função.

---

## 5. Resumo do que muda em cada resultado

| Resultado | Causa da diferença entre teste A e teste B |
|---|---|
| RF "depois" (rounds 21–40) | correção de vazamento (run 5 → run 9) |
| F1 da NN | ponderado → macro (cerca de −0,03 em F1) |
| Janela da NN | 40 rounds (teste A) → 0–19 e 20–39 (teste B) |
| Desvio entre seeds | não existia (teste A) → 3 seeds (teste B) |
| Recall da NN | igual à acurácia (ponderado) em ambos; não muda com a correção |

---

## 6. Pendências

- Para uma comparação justa, a NN deveria ser reportada com F1 macro **e** recall/precisão macro, ou o RF com ponderado. Hoje o recall da NN é ponderado e o do RF é macro.
- A figura IEEE precisa ser regenerada com runs que tenham seed e F1 macro, e com janela igual para os dois modelos. Sem isso, as curvas IEEE não podem ser usadas para a conclusão de RF × NN.
- Os comentários de `ieee_comparison.py` (NN-33/34) e a legenda "rounds 1–20" precisam ser corrigidos, ou a figura regenerada.
- Não há runs de RF com seed; a variação do RF não é conhecida.
