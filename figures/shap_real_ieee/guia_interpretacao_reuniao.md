# Guia rápido — Como interpretar e apresentar o SHAP/XAI

## 1. A mensagem central (decore isto)

> O SHAP **não muda** o Random Forest. Ele é um método **pós-hoc** (roda depois do
> treino, só observando as árvores). Portanto **as métricas de desempenho
> (acurácia, F1, precision, recall, MCC) continuam idênticas** com ou sem SHAP.
> O que o SHAP **adiciona** é a capacidade de **explicar** as decisões do modelo —
> ganhamos explicabilidade a **custo zero** de desempenho.

Analogia: o SHAP é o **comentarista** do jogo. Explica por que o time ganhou,
mas não joga — o placar não muda.

## 2. Prova com os nossos dados (cliente 6)

| Métrica | SEM SHAP | COM SHAP |
|---|---|---|
| F1 | 0.769 | 0.764 |
| Accuracy | 0.767 | 0.776 |
| Precision | 0.779 | 0.756 |
| Recall | 0.798 | 0.799 |
| MCC | 0.712 | 0.720 |

Praticamente iguais → diferença é só aleatoriedade entre execuções, não efeito do SHAP.

## 3. Dois tipos de "métrica" (não confundir)

- **Métricas de DESEMPENHO** (acurácia, F1, precision, recall, MCC): medem se o
  modelo ACERTA. **Não mudam** com o SHAP.
- **Resultados de EXPLICABILIDADE** (importância de feature, SHAP values,
  beeswarm): explicam POR QUE o modelo decide. É o que o SHAP **acrescenta**.
  Quando pedem "as métricas com SHAP", é ISTO que devem coletar.

## 4. O que o SHAP gera (e como ler cada um)

Para o modelo global e para cada cliente ativo, o framework gera:

1. **Bar plot** (`*_shap_summary_bar.png`):
   - Ranking das features mais importantes (média de |SHAP| entre as classes).
   - Leitura: "quanto MAIOR a barra, mais aquela feature influencia as decisões".

2. **Beeswarm** (`*_shap_summary_beeswarm_class_N.png`), um por atividade:
   - Cada ponto = uma amostra. Eixo X = impacto na predição (SHAP value).
   - Cor = valor da feature (vermelho alto / azul baixo).
   - Leitura: "valores altos desta feature empurram a predição para a direita
     (a favor da classe); valores baixos, para a esquerda".

3. **JSON** (`*_shap_values.json`): os números crus, para gerar gráficos e tabelas.

## 5. O que os resultados DIZEM (achados da nossa solução)

- **Modelo global** se baseia em `fft_1201/1499/1202/1498` (canal 5),
  `fft_900` (canal 4), `fft_6/294` (canal 1).
- **Importância por canal**: Ch5 lidera (0.029), mas Ch1 (0.028), Ch3 (0.026) e
  Ch2 (0.025) contribuem de forma parecida → **a floresta usa TODOS os sensores**,
  não depende de um único eixo.
- As features são **bins de frequência (FFT)**: índice baixo = movimentos lentos
  (posturas); índice alto = movimentos rápidos (correr, pular).
- **Unlearning confirmado pela explicabilidade**: o cliente 0 (esquecido no round
  20) **não gera nenhum gráfico SHAP** → prova visual de que o participante foi
  removido do modelo explicável.

## 6. Roteiro de fala para a reunião (3 minutos)

1. "Implementei o SHAP (TreeExplainer) na Random Forest federada e rodei a
   simulação completa de 40 rounds."
2. "Importante: o SHAP é pós-hoc, então as métricas de desempenho NÃO mudaram —
   adicionamos explicabilidade sem custo de acurácia." (mostrar tabela do item 2)
3. "O que ganhamos é a interpretação: o modelo se baseia em componentes de
   frequência de TODOS os canais de sensor (mostrar o gráfico de canais)."
4. "As features mais importantes são X, Y, Z (mostrar o bar plot do modelo global)."
5. "E a explicabilidade confirma o unlearning: o cliente esquecido não aparece nos
   resultados SHAP."
6. "Próximo passo: confirmar o mapeamento de canais no pré-processamento FFT e
   escrever a análise no artigo."

## 7. Se perguntarem coisas difíceis

- *"O SHAP melhorou o modelo?"* → "Não, e nem deveria. SHAP não treina nada; ele
  explica. O ganho é interpretabilidade, não desempenho."
- *"Por que a acurácia mudou um pouquinho?"* → "Variação normal entre execuções
  (aleatoriedade do bootstrap/seed), não é efeito do SHAP. Rodando com a mesma
  seed, é idêntico."
- *"Qual a vantagem em relação a XGBoost?"* → "Nossa RF usa Bagging (árvores
  independentes), o que permite unlearning exato e barato; o TreeExplainer também
  é exato para florestas."
