# Métricas da execução COM XAI/SHAP (fedt run, 40 rounds)

> xai_enabled=true. O SHAP é pós-hoc: estas métricas são o desempenho do modelo,
> idênticas a uma execução sem SHAP (SHAP não altera o modelo).

| Cliente | Rounds | F1 | Accuracy | Precision | Recall | MCC | Obs |
|---|---|---|---|---|---|---|---|
| 0 | 20 | 0.8696 | 0.8966 | 0.9065 | 0.8553 | 0.8886 | esquecido R20 |
| 1 | 40 | 0.6178 | 0.7079 | 0.6258 | 0.747 | 0.6845 | ativo |
| 2 | 40 | 0.5826 | 0.8287 | 0.6001 | 0.6014 | 0.7996 | ativo |
| 3 | 40 | 0.5389 | 0.7432 | 0.6459 | 0.6113 | 0.7098 | ativo |
| 4 | 40 | 0.6198 | 0.8047 | 0.6086 | 0.7108 | 0.7704 | ativo |
| 5 | 40 | 0.6472 | 0.7077 | 0.6545 | 0.7319 | 0.684 | ativo |
| 6 | 40 | 0.7644 | 0.7762 | 0.7559 | 0.7993 | 0.7198 | ativo |
| 7 | 40 | 0.7368 | 0.8387 | 0.7159 | 0.7959 | 0.8045 | ativo |
| 8 | 40 | 0.6832 | 0.7215 | 0.6785 | 0.8072 | 0.7098 | ativo |
| 9 | 40 | 0.6154 | 0.8692 | 0.5913 | 0.6789 | 0.8392 | ativo |
| **Média (1–9)** | — | **0.6451** | **0.7775** | **0.6529** | **0.7204** | **0.7468** | ativos |
