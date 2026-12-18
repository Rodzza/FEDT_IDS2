# Prompt para o Claude: gerar apresentação didática

> **Cole este arquivo inteiro no Claude e peça:**
> *"Com base no conteúdo abaixo, crie uma apresentação didática (slides) explicando o tema
> para uma plateia técnica de iniciantes/intermediários. Use linguagem simples, analogias,
> um slide por ideia, com título + bullets curtos + 'nota do apresentador'. Sugira onde
> encaixar cada figura citada. Idioma: português."*

---

## Contexto do projeto

Estamos desenvolvendo um sistema de **Aprendizado Federado (Federated Learning)** que usa
**Random Forest** com **Machine Unlearning** (esquecimento de máquina), avaliado no dataset
**KuHAR** (reconhecimento de atividades humanas a partir de sensores inerciais — acelerômetro
e giroscópio). Há um artigo IEEE (conferência NCA) sendo escrito a partir destes resultados.
Este material trata da **explicabilidade (XAI) via SHAP** dessa solução.

## Conceitos-base (explicar de forma didática)

1. **Aprendizado Federado (FL):** vários clientes treinam um modelo localmente, sem enviar
   seus dados brutos para um servidor central. Só os *modelos* (aqui, árvores de decisão) são
   compartilhados. Preserva privacidade. Analogia: vários hospitais colaboram num modelo sem
   trocar prontuários.

2. **Random Forest + Bagging:** uma "floresta" = conjunto de árvores de decisão independentes,
   treinadas em amostras diferentes (Bagging = Bootstrap Aggregating). A predição final é por
   votação. Como as árvores são independentes, é fácil agregar no FL e fácil remover árvores.

3. **Bagging vs Boosting (XGBoost):** no Boosting cada árvore corrige o erro da anterior
   (são *dependentes* em sequência) — remover dados exige re-treinar em cascata. No Bagging as
   árvores são *independentes* — pode-se remover árvores de um cliente sem afetar as outras.
   Essa é a vantagem-chave da nossa solução.

4. **Machine Unlearning (esquecimento):** o "direito de ser esquecido" (LGPD/GDPR) exige
   remover a influência de um participante. Na nossa solução: o **cliente dominante (cliente 0,
   com 70% dos dados)** é "esquecido" no round 20 via **tree purging** (todas as árvores dele
   são removidas da floresta global) — esquecimento *exato* e com custo zero de re-treino.

5. **Explicabilidade / XAI / SHAP:** modelos de ML são "caixas-pretas". O **SHAP** atribui a
   cada feature um valor de contribuição para a predição (baseado na teoria de jogos —
   valores de Shapley). Para árvores usa-se o `TreeExplainer` (exato e rápido). Saídas:
   - **bar plot** = ranking de importância global das features;
   - **beeswarm** = mostra, por amostra, como o valor de cada feature empurra a predição.

6. **O detalhe do Fourier (FFT):** os sinais dos sensores foram transformados para o domínio
   da frequência (FFT). As 1800 features são `fft_0 ... fft_1799` = **magnitudes de bins de
   frequência** (não são sensores físicos diretos). Hipótese: 6 canais (accel x/y/z + giro
   x/y/z) × 300 bins cada. Índice **baixo** = baixa frequência (posturas/movimentos lentos:
   sentar, deitar); índice **alto** = alta frequência (movimentos rápidos: correr, pular).

## Metodologia da explicabilidade (como foi feito)

- A simulação federada **completa** foi executada (`fedt run`): **40 rounds, 10 clientes**,
  cliente 0 esquecido no round 20.
- No **último round**, o SHAP (`TreeExplainer`) foi calculado:
  - **por cliente** (cada cliente explica seu modelo local sobre seu conjunto de teste);
  - **no servidor** (explica o modelo GLOBAL agregado, usando dados de validação dos clientes
    ainda ativos — respeitando o unlearning).
- Para cada um: 1 bar plot + 5 beeswarms (uma por atividade) + um JSON com os SHAP values.

## Resultados REAIS (números para os slides)

**Ranking dos clientes (F1 macro), run real:**
- Cliente 0: F1 = 0,870 (melhor, MAS é o dominante esquecido → sem explicabilidade)
- **Cliente 6: F1 = 0,764 (melhor cliente ATIVO, com SHAP)**
- Cliente 7: 0,737 | Cliente 8: 0,683 | Cliente 5: 0,647 | ... | Cliente 3: 0,539

**Modelo GLOBAL agregado (9 clientes, pós-unlearning) — top features:**
- `fft_1201`, `fft_1499`, `fft_1202`, `fft_1498` (canal 5)
- `fft_900` (canal 4), `fft_294`, `fft_6` (canal 1), `fft_602` (canal 3)
- Importância por canal (Ch1..Ch6): 0,028 / 0,025 / 0,026 / 0,023 / **0,029** / 0,019
- **Mensagem:** a floresta NÃO depende de um único sensor — combina energia espectral de
  todos os eixos; canal 5 lidera, mas canais 1, 3 e 2 contribuem de forma parecida.

**Melhor cliente ativo (cliente 6) — top features:**
- `fft_602` (canal 3), `fft_1201` (canal 5), e cluster de baixa frequência do canal 1
  (`fft_4`, `fft_6`, `fft_7`, `fft_294`)
- Canal dominante: **Ch1** (0,032).

**Confirmação do unlearning:** o cliente 0 (esquecido) **não gera nenhum gráfico SHAP** —
prova visual, em nível de modelo, de que o esquecimento removeu o participante do modelo
explicável. Só os clientes 1–9 e o servidor têm explicabilidade.

## Figuras disponíveis (sugerir onde usar nos slides)

Estilo IEEE (em `figures/shap_real_ieee/`):
- `server_importance.png` — importância global do modelo agregado (slide do "modelo global")
- `server_channels.png` — importância por canal (slide "a floresta usa todos os sensores")
- `client_6_importance.png` — importância do melhor cliente
- `client_6_channels.png` — canais do melhor cliente
- `client_1..9_importance.png` — um por cliente (apêndice/comparação)

Saídas nativas do framework (em `results/.../dominant_client/`):
- `shap/server_shap_summary_beeswarm_class_*.png` — beeswarm do modelo global por atividade
- `client-id-<N>/shap/client_<N>_shap_summary_beeswarm_class_*.png` — beeswarm por cliente

PDF consolidado: `figures/shap_real_ieee/explicabilidade_REAL_fedtrun.pdf`

## Roteiro sugerido de slides (o Claude deve expandir)

1. Título + objetivo (explicar o que o modelo "olha")
2. O problema: caixa-preta + direito de ser esquecido
3. FL + Random Forest + Bagging (com analogia)
4. Bagging vs Boosting (por que Bagging facilita unlearning)
5. Machine Unlearning por tree purging (cliente 0)
6. O que é SHAP (bar vs beeswarm), de forma intuitiva
7. O detalhe do Fourier (features de frequência, não sensores diretos)
8. Metodologia (SHAP no último round, por cliente e global)
9. Resultado 1: importância global (figura server_importance)
10. Resultado 2: a floresta usa todos os canais (figura server_channels)
11. Resultado 3: melhor cliente ativo (cliente 6)
12. Resultado 4: unlearning confirmado (cliente 0 sem SHAP)
13. Conclusão + limitações (hipótese dos 6 canais; confirmar pré-processamento FFT)
