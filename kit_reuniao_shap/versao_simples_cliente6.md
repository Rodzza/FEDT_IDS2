# Versão simples para falar na reunião (cliente 6)

## A ideia em 3 frases

1. O **cliente 6** foi o que melhor aprendeu (entre os que podemos analisar).
2. O **SHAP** é um "raio-X" que mostra **em que o modelo presta atenção** para decidir.
3. Ele presta atenção em **vários sensores e em ritmos diferentes de movimento** —
   não depende de um só.

## Quem é o melhor cliente (e por quê)

- Escolhi o **cliente 6** porque ele teve a **melhor nota (F1 = 0,76)** e a melhor
  **matriz de confusão** (acertou bem 13 das 18 atividades).
- *(Se perguntarem do cliente 0:)* o cliente 0 tem nota maior, mas ele é o que foi
  **"esquecido"** pelo sistema (unlearning), então não temos o raio-X dele.

## O que é o gráfico (analogia)

O gráfico é um **ranking**: cada barra é uma "pista" que o modelo usa, e **quanto
maior a barra, mais importante é aquela pista** para o modelo decidir qual
atividade a pessoa está fazendo.

## Por que os nomes são estranhos (fft_602, fft_1201...)

Antes de treinar, o sinal dos sensores foi transformado em **frequências**
(como as barrinhas de um **equalizador de som**). Então cada `fft_...` não é
"o sensor tal", e sim **uma frequência específica** do movimento:

- frequência **baixa** = movimento **lento** (ficar parado, sentar, deitar);
- frequência **alta** = movimento **rápido** (andar, correr, pular).

São 6 sensores no total, e cada um ocupa uma faixa desses nomes.

## O que o modelo está olhando (a parte central)

Juntando as pistas mais importantes, o modelo do cliente 6 olha para:

- **movimentos lentos de um sensor** (para diferenciar posturas, tipo sentado x em pé);
- **movimentos mais rápidos de outros sensores** (para diferenciar andar x correr).

Ou seja: ele **mistura pistas de sensores diferentes e de ritmos diferentes**.

## A frase de ouro para a reunião

> "O SHAP mostrou que o modelo não depende de um único sensor: ele combina
> movimentos lentos e rápidos de vários sensores para reconhecer as atividades —
> que é justamente o que faz sentido para distinguir, por exemplo, 'sentado' de
> 'correndo'."

## Se travar, fale só isto (versão 15 segundos)

> "Esse gráfico mostra em que o modelo presta atenção. As features são frequências
> do movimento, não sensores diretos. E a conclusão é: ele usa vários sensores e
> vários ritmos juntos — não depende de um só."

## Cuidado (uma ressalva honesta)

Se alguém perguntar o nome exato de cada sensor: dizer que o agrupamento
"6 sensores" é uma **suposição** e que falta confirmar no código de
pré-processamento — mas isso **não muda** a conclusão principal.
