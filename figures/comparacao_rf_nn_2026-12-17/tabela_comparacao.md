# Comparação RF (run 9) x NN (DeepMLP8)

NN: sementes antes=[1, 2, 3], depois=[1, 2, 3]. Valores: média entre clientes por round, depois média entre rounds do período. NN depois = mean ± desvio entre sementes.

| Métrica | Período | RF (run 9) | NN (antes do unlearning) | NN (depois, re-treino sem cliente 0) |
|---|---|---|---|---|
| Acurácia | rounds 0–19 (antes) | 0.8202 | 0.8313 ± 0.0050 | 0.6050 ± 0.0189 |
| Acurácia | rounds 20–39 (depois) | 0.7883 | 0.8968 ± 0.0008 | 0.7094 ± 0.0149 |
| Acurácia | round 39 (final) | 0.7949 | 0.9078 ± 0.0077 | 0.7206 ± 0.0196 |
| F1 macro | rounds 0–19 (antes) | 0.7018 | 0.8026 ± 0.0058 | 0.5305 ± 0.0237 |
| F1 macro | rounds 20–39 (depois) | 0.6573 | 0.8627 ± 0.0013 | 0.6645 ± 0.0147 |
| F1 macro | round 39 (final) | 0.6696 | 0.8755 ± 0.0111 | 0.6705 ± 0.0245 |
| MCC | rounds 0–19 (antes) | 0.7950 | 0.8120 ± 0.0065 | 0.5905 ± 0.0189 |
| MCC | rounds 20–39 (depois) | 0.7600 | 0.8810 ± 0.0010 | 0.6997 ± 0.0109 |
| MCC | round 39 (final) | 0.7655 | 0.8936 ± 0.0080 | 0.7078 ± 0.0166 |

Ressalva: o RF grava, por cliente, o melhor entre modelo local e global (escolhido pelo F1 no próprio teste); a NN grava só o modelo global. Isso favorece o RF.
