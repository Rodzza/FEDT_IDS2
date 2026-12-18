# Renew_RF: resumo da sessão RF × NN (KuHAR, unlearning no round 20)

**Escrito para:** pesquisador do projeto (índice do trabalho desta branch).
**Branch:** `Renew_RF`

---

## 1. O que foi feito

1. **Auditoria das figuras IEEE** (`figures/ieee_comparison/`) contra os resultados atuais.
2. **Nova comparação RF × NN com 3 seeds** (`scripts/comparar_rf_nn_seeds.py`, `neural_network_training/rodar_nn_seeds.sh`).
3. **Correção de dois erros** no script de comparação: o desvio entre seeds sempre dava zero, e a média do período era só a seed 1.
4. **Registro das mudanças de código** entre os dois testes.
5. **Diagnóstico do F1** usado na NN: o código antigo gravava o F1 ponderado como `f1_score`.

---

## 2. Documentos desta branch

| Documento | Conteúdo |
|---|---|
| [comparacao_ieee_vs_atual_rf_nn.md](comparacao_ieee_vs_atual_rf_nn.md) | Números lado a lado, efeito de cada problema e caminhos para melhorar o RF |
| [mudancas_codigo_testes_rf_nn.md](mudancas_codigo_testes_rf_nn.md) | Mudanças de código entre o teste IEEE e o teste atual |
| [correcao_unlearning_validacao.md](correcao_unlearning_validacao.md) | Correção do vazamento de validação no unlearning (RF) |

---

## 3. Números principais

Janela 1–20 (antes do unlearning), F1 macro:

| Modelo | F1 macro | Acurácia |
|---|---|---|
| RF (run 9) | 0,702 | 0,820 |
| NN (média de 3 seeds, runs 42/44/46) | 0,803 ± 0,006 | 0,831 ± 0,005 |

Figura IEEE (para referência, não comparável diretamente): NN com F1 ponderado sobre 40 rounds = 0,865.

---

## 4. Problemas conhecidos

- A figura IEEE mistura janelas de rounds diferentes e F1 ponderado para a NN. Não deve ser usada como conclusão final.
- Precisão e recall da NN são ponderados; os do RF são macro.
- Não há runs de RF com seed; a variação do RF é desconhecida.
- A run 5 do RF (usada na figura IEEE) é anterior à correção do vazamento.

---

## 5. Próximos passos sugeridos

1. Regenerar a figura IEEE com runs que tenham seed, F1 macro e janela igual para os dois modelos.
2. Calcular o F1 por cliente da NN, para comparar o desempenho nos clientes pequenos.
3. Testar no RF folhas com probabilidades intermediárias e ajuste de hiperparâmetros com validação.
4. Decidir se o caminho é melhorar o RF em si ou o híbrido RF sobre a rede neural.
