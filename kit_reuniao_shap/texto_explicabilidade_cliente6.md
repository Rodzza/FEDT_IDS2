# Análise do gráfico de explicabilidade (SHAP) — melhor cliente

## Quem é o melhor cliente

Olhando os dois critérios sugeridos (F1 e matriz de confusão), o melhor cliente
**com explicabilidade** é o **cliente 6**:

- **F1-score:** 0,764 — o maior entre os clientes ativos.
- **Matriz de confusão:** acerto médio na diagonal de 0,799, com **13 das 18
  atividades** bem reconhecidas (≥ 80%) — também o melhor desempenho.

Obs.: o cliente 0 tem F1 ainda maior (0,870), mas ele é o **cliente dominante que
foi esquecido (unlearning) no round 20**; por isso ele não participa do último
round e **não gera gráfico SHAP**. Logo, o melhor cliente que de fato tem
explicabilidade é o cliente 6.

## O que o gráfico mostra (em palavras minhas)

O gráfico de barras do SHAP é, basicamente, um **ranking de importância**: quanto
maior a barra, mais aquela feature pesou nas decisões da floresta do cliente 6.
O valor de cada barra é a média do impacto absoluto (|SHAP|) daquela feature ao
longo de todas as 18 atividades.

As features que mais aparecem no topo são:
`fft_602`, `fft_1201`, `fft_294`, `fft_7`, `fft_4`, `fft_6`, `fft_896`, `fft_1499`,
`fft_295`, `fft_604`, `fft_1202`, `fft_1498`, `fft_3`...

## O detalhe do Fourier (importante)

Aqui está o ponto que muda a leitura: **essas features não são sensores físicos
diretos** (não é "aceleração no eixo X"). Como o sinal passou por uma transformada
de Fourier (FFT), cada `fft_i` é a **energia de uma faixa de frequência** do sinal.
São 1800 features no total e, pela nossa hipótese, elas se organizam em **6 canais
de sensor** (acelerômetro x/y/z + giroscópio x/y/z), com cerca de **300 bins de
frequência por canal**. Assim:

- índice **baixo** dentro de um canal = **baixa frequência** → movimentos lentos
  ou posturas estáticas (sentar, ficar em pé, deitar);
- índice **alto** = **alta frequência** → movimentos rápidos e repetitivos
  (andar, correr, subir escada).

## Em quais features a floresta está se baseando

Reorganizando as features mais importantes por canal, dá pra ver um padrão claro:

- **Canal 1** aparece bastante e em dois grupos: um cluster de **baixa frequência**
  (`fft_3`, `fft_4`, `fft_6`, `fft_7`) e um cluster perto de **fft_293–297**. Ou
  seja, esse sensor contribui tanto com a parte "lenta/postural" quanto com uma
  faixa mais alta.
- **Canal 3** (`fft_602`, `fft_604`, `fft_896`, `fft_897`, `fft_898`, `fft_900`):
  é o segundo mais usado, com bins na faixa média-alta.
- **Canal 5** (`fft_1201`, `fft_1202`, `fft_1498`, `fft_1499`): bins de alta
  frequência, ligados às atividades mais dinâmicas.

Somando a importância por canal, o cliente 6 fica assim:
**Ch1 = 0,032 (líder)**, Ch3 = 0,029, Ch2 = 0,027, Ch5 = 0,027, Ch4 = 0,024,
Ch6 = 0,021.

## Conclusão (a mensagem principal)

A floresta do cliente 6 **não decide com base em um único sensor nem em uma única
frequência**. Ela combina:

1. **energia de baixa frequência do canal 1** (que ajuda a separar posturas e
   movimentos lentos), e
2. **bins de frequência média e alta de vários canais** (3 e 5 principalmente),
   que ajudam a distinguir as atividades dinâmicas.

Isso faz sentido para reconhecimento de atividades humanas: distinguir "sentado"
de "em pé" depende de componentes lentos, enquanto separar "andar" de "correr"
depende de componentes rápidos. O modelo aprendeu a usar as duas coisas, em
sensores diferentes.

> Limitação a registrar: o mapeamento "6 canais × 300 bins" é uma **hipótese**
> baseada em 1800/6. Vale confirmar a ordem exata das colunas no script de
> pré-processamento FFT do KuHAR para nomear os canais com certeza.

---

*Figuras de apoio:*
- *bar plot real:* `results/.../client-id-6/shap/client_6_shap_summary_bar.png`
- *versão IEEE:* `figures/shap_real_ieee/client_6_importance.png`
- *importância por canal:* `figures/shap_real_ieee/client_6_channels.png`
