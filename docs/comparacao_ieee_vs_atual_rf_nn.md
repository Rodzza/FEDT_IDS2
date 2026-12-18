# Comparação: figuras IEEE × resultados atuais (RF × NN, KuHAR, unlearning no round 20)

**Escrito para:** pesquisador do projeto (uso interno, base para decidir os próximos passos do RF).
**Dados:** `results/best_trees/kuhar_preprocessed_fft/dominant_client/` (RF) e `neural_network_training/results/` (NN).
**Figuras IEEE:** `figures/ieee_comparison/` (gerada por `scripts/ieee_comparison.py`).
**Figura atual:** `figures/comparacao_rf_nn_2026-12-17/` (gerada por `scripts/comparar_rf_nn_seeds.py`).
**Mudanças de código:** ver [mudancas_codigo_testes_rf_nn.md](mudancas_codigo_testes_rf_nn.md).

---

## 1. Resumo

1. **As figuras IEEE não comparam o mesmo intervalo de rounds.** O RF é média dos rounds 1–20 (antes) e 21–40 (depois). A NN é média de **todos os 40 rounds** das runs 36 e 37. Como a NN melhora ao longo dos rounds, isso favorece a NN em comparação com o RF.
2. **A NN das figuras IEEE usa F1 ponderado; o RF usa F1 macro.** No código antigo, o campo `f1_score` da NN guardava o F1 ponderado. Com as mesmas 40 rodadas, o F1 ponderado da NN fica cerca de 3,4 pontos acima do macro (0,865 × 0,831 na seed 42).
3. **O RF da figura IEEE é a run 5, anterior à correção de vazamento do unlearning.** Os números de "depois" (rounds 21–40) da run 5 usam dados do cliente removido para escolher árvores. A run 9 é a versão corrigida, e a diferença é pequena nas métricas agregadas (F1 0,647 → 0,657).
4. **A comparação atual é mais justa**: mesma métrica (macro), mesma janela de rounds (0–19 e 20–39) e média de 3 seeds da NN. Ainda há diferenças de desenho, listadas na seção 4.

Conclusão prática: a distância real entre RF e NN, na janela 1–20 com F1 macro, é de cerca de **0,10 de F1** (RF 0,70 vs NN 0,80). A figura IEEE sugere uma distância maior, de cerca de 0,16 (RF 0,700 vs NN 0,865), porque mistura métrica e janela.

---

## 2. Números lado a lado

### 2.1 Antes do unlearning (rounds 1–20 para o RF; NN conforme indicado)

| Fonte | Modelo | Janela | Acurácia | F1 | Precisão | Recall | Observação |
|---|---|---|---|---|---|---|---|
| IEEE (`table_rf_vs_nn.tex`) | RF (run 5) | r1–20 | 0,820 | 0,700 | 0,710 | 0,761 | F1 macro |
| IEEE | NN (run 36) | **r1–40** | 0,862 | **0,865** | 0,903 | 0,862 | **F1 ponderado**, 40 rounds |
| Atual (`tabela_comparacao.md`) | RF (run 9) | r0–19 | 0,820 | 0,702 | — | — | F1 macro |
| Atual | NN (seeds 1–3, runs 42/44/46) | r0–19 | 0,831 ± 0,005 | 0,803 ± 0,006 | — | — | F1 macro |
| Medido agora (seeds 1–3, runs 42/44/46, média) | NN | r0–39 (40 rounds, como na IEEE) | 0,863 | 0,832 | 0,907 | 0,863 | macro; ver seção 3 |

### 2.2 Depois do unlearning (RF continua; NN re-treinada sem o cliente 0)

| Fonte | Modelo | Janela | Acurácia | F1 | Precisão | Recall | Observação |
|---|---|---|---|---|---|---|---|
| IEEE | RF (run 5) | r21–40 | 0,782 | 0,647 | 0,655 | 0,722 | **run pré-correção (vazamento)** |
| IEEE | NN sem cliente 0 (run 37) | r1–40 | 0,667 | 0,642 | 0,704 | 0,667 | F1 ponderado; re-treino do zero |
| Atual | RF (run 9) | r20–39 | 0,788 | 0,657 | — | — | corrigido, F1 macro |
| Atual | NN sem cliente 0 (seeds 1–3, runs 43/45/47) | r20–39 | 0,709 ± 0,015 | 0,665 ± 0,015 | — | — | F1 macro; re-treino do zero |

Observações:

- **RF run 5 (IEEE) × RF run 9 (atual):** no período "antes" são praticamente iguais (o código de unlearning só altera os rounds após o 20). No período "depois" a run 9 é um pouco melhor (cerca de 0,01 em F1). Não dá para atribuir essa diferença só à correção do vazamento, porque há uma única execução de cada.
- **NN re-treino (IEEE × atual):** os valores atuais de acurácia e F1 da NN re-treinada são um pouco mais altos na janela 20–39 do que a média de 40 rounds da IEEE. Isso é esperado, pois as janelas são diferentes.
- **"Depois" não é o mesmo experimento para RF e NN.** O RF continua a mesma execução depois de remover o cliente 0. A NN é treinada do zero sem o cliente 0. Comparar as duas curvas mostra "continuar com o RF" versus "treinar de novo sem o cliente 0", não uma comparação do mesmo processo de unlearning.

---

## 3. Efeito de cada problema nos números

Medidos nas runs de seed 42, 44 e 46, que têm F1 macro e F1 ponderado gravados separadamente:

| Run | F1 macro r0–19 | F1 ponderado r0–19 | F1 macro r0–39 | F1 ponderado r0–39 |
|---|---|---|---|---|
| 42 | 0,800 | 0,828 | 0,831 | 0,865 |
| 44 | 0,794 | 0,825 | 0,829 | 0,865 |
| 46 | 0,806 | 0,835 | 0,834 | 0,869 |

Duas conclusões:

- **Métrica:** o F1 ponderado dá cerca de 0,03 a mais que o macro, nas duas janelas. Os valores IEEE da NN (0,865) são o ponderado.
- **Janela:** a NN melhora de r0–19 para r0–39 (acurácia 0,825 → 0,861). Usar 40 rounds para a NN e 20 para o RF dá uma vantagem artificial à NN. Os valores IEEE da NN são todos os 40 rounds, então carregam essa vantagem também.

Somando os dois efeitos, a figura IEEE aumenta a distância entre NN e RF em cerca de 0,06 de F1 em relação a uma comparação com mesma métrica e mesma janela.

---

## 4. Diferenças de desenho que continuam valendo

Estas não são erros, mas devem constar em qualquer texto comparativo:

1. **Seleção do RF:** o RF grava, por cliente, o melhor entre modelo local e global, escolhido pelo F1 no próprio teste. A NN grava só o modelo global. Isso favorece o RF.
2. **Número de execuções:** o RF tem uma execução (run 9). A NN tem três seeds. Não é possível medir a variação do RF com os dados atuais.
3. **Agregação das médias:** na figura atual, a média é feita por round entre clientes e depois entre rounds. Na figura IEEE, é uma média simples entre todos os pares (cliente, round). As duas dão valores próximos, mas não idênticos.
4. **Clientes com dados e tamanho diferentes:** o cliente 0 tem cerca de 70% dos dados. Ver seção 5.
5. **Precisão e recall na NN são ponderados; no RF são macro.** O recall ponderado é igual à acurácia, por isso as figuras IEEE mostram recall = acurácia para a NN (0,862 e 0,667). Essa linha da tabela IEEE não é comparável com a do RF. Ver [mudancas_codigo_testes_rf_nn.md](mudancas_codigo_testes_rf_nn.md), seção 3.4.

---

## 5. O que os números mostram sobre o RF

Média por cliente, RF run 9, rounds 0–19 (F1 macro, valor por cliente, média simples):

| Cliente 0 (dominante) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| **0,860** | 0,647 | 0,631 | 0,600 | 0,684 | 0,696 | 0,780 | 0,753 | 0,716 | 0,650 |

- O RF fica bem no cliente dominante (0,86) e muito abaixo nos clientes pequenos (0,60–0,78). A média federada de 0,70 vem principalmente dos clientes pequenos.
- Isso é coerente com o unlearning: ao remover o cliente 0, o F1 do RF cai de 0,70 para 0,66, porque o cliente que concentrava o aprendizado sai.
- A NN, na mesma janela, tem F1 macro médio de 0,80. Não calculei o F1 por cliente da NN, então não é possível dizer, com estes dados, se a NN é melhor nos clientes pequenos. Esse cálculo é o próximo passo para confirmar.

---

## 6. Caminhos para melhorar o RF

Em ordem de prioridade, com a evidência que já existe no projeto:

1. **Alinhar a comparação antes de mudar o modelo.** Reportar a NN com F1 macro e janela 1–20 (ou 1–40 para os dois). Sem isso, qualquer melhora do RF é difícil de interpretar. Custo: baixo. Já está parcialmente feito em `comparar_rf_nn_seeds.py`.

2. **Trocar a agregação de votos por probabilidades de forma confiável.** A memória do projeto registra que, no RF, as folhas são quase sempre puras (cerca de 99% das saídas das árvores são one-hot), então a média de probabilidades é igual à votação por maioria. Já o booster do XGBoost tem confiança média de cerca de 0,64. Dá para testar `min_samples_leaf` maior ou limitar `max_depth` para ter folhas com probabilidade intermediária. A ablação já existe em `scripts/ablacao_rf_xgb.py`, com 3 seeds.

3. **Ajustar hiperparâmetros com validação.** Hoje `max_depth = 20`, `min_samples_leaf = 1`, `max_features = "sqrt"`, com `class_weight="balanced_subsample"` ([fedt/client_utils.py:37](fedt/client_utils.py#L37)). Não há busca sistemática registrada. Vale testar `max_depth`, `min_samples_leaf` e o número de árvores com validação cruzada dentro de cada cliente, sem usar o teste.

4. **Usar gradient boosting (XGBoost), que já existe em outro repositório.** A memória do projeto registra que, nos clientes 1–9 e com F1 macro (rounds 1–20), o XGBoost da run 3 ficou em 0,776, contra 0,683 da média do RF nas runs 1–5. Esta é a melhora mais forte já observada, mas usa código de outro repositório (`FedTreeUL-main`) e precisa ser integrada e comparada com as mesmas métricas.

5. **RF sobre representações da NN (híbrido).** Se a ideia for usar a rede neural como extratora de características e o RF como classificador, o RF passa a depender de um modelo global treinado centralmente, o que conflita com o aprendizado federado e com o unlearning, porque remover o cliente exigiria treinar a NN de novo. Esta opção só deve ser avaliada se o objetivo for um sistema híbrido.

Recomendação: começar por (1), depois (2) e (3), que são baratos e usam o código existente. Se o RF continuar abaixo da NN com comparação justa, a opção (4) tem a melhor evidência.

---

## 7. Limitações desta análise

- Uma única execução do RF atual (run 9). Os valores do RF não têm faixa de variação.
- As figuras IEEE usam runs antigas (5, 36, 37) cujos campos `f1_score` não são comparáveis com os atuais sem conversão. A seção 3 mede o efeito em runs novas; o efeito nas runs antigas foi estimado pela mesma diferença, não medido diretamente.
- A seção 2.1 e a seção 3 usam médias por round, entre clientes e entre rounds. Os números IEEE usam média simples entre pares. Diferenças da ordem de 0,001 a 0,003 são esperadas só por isso.
