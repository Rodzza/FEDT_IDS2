# Correção: exclusão do cliente esquecido na validação do servidor (unlearning)

**Data:** 2026-12-17
**Arquivo alterado:** `fedt/server.py`, método `_reset_server_sync` (linha ~444)
**Testes:** `tests/test_unlearning_validacao.py`

## Contexto

Com `unlearning_enabled = true` e `unlearning_round = 20` (ver `fedt/config.toml`), o cliente
dominante (`dominant_client_id = 0`) é esquecido ao fim do round 20:

- suas árvores são removidas da agregação (`FedT.aggregate_strategy`, `fedt/server.py`);
- o cliente é adicionado a `blocked_clients`;
- a estratégia de seleção (`FedForest`) recebe `excluded_clients = blocked_clients`, para que a
  validação do servidor também deixe de usar os dados do cliente esquecido.

## Problema encontrado

Ao fim de **cada** round, `_reset_server_sync` recria o modelo e a estratégia. A linha que criava a
estratégia era:

```python
self.strategy = FedForest(self.model)
```

Essa chamada não repassa `excluded_clients`. Como o bloqueio só era aplicado à estratégia uma vez,
no round 20, o reset do fim do round 20 zerava a exclusão. A partir do **round 21**:

1. `FedForest.excluded_clients` voltava a `None`;
2. `utils.load_server_side_validation_data(excluded_clients=None)` caía no ramo de **dataset completo**
   (`fedt/utils.py`, ~linha 600), que faz um `train_test_split` estratificado sobre todo o CSV e usa as
   últimas 1000 amostras de validação;
3. como o cliente 0 concentra ~70% dos dados, boa parte dessa validação vinha dele;
4. as estratégias de seleção (ex.: `best_trees`, `fedt/fedforest.py`) escolhiam as árvores dos clientes
   1–9 com base nesse conjunto.

Consequência: o treino do cliente 0 estava de fato excluído, mas os dados dele continuavam
influenciando **quais árvores eram mantidas** nos rounds 21–40.

## Correção

```python
# fedt/server.py, _reset_server_sync
self.strategy = FedForest(self.model, excluded_clients=self.blocked_clients if self.blocked_clients else None)
```

O reset passa a manter a exclusão enquanto `blocked_clients` não estiver vazio. Antes do bloqueio
(rounds 0–19) o comportamento é idêntico ao anterior, pois `blocked_clients` está vazio e `None` é passado.

## O que não foi corrigido

Há um resíduo menor no round 20, não tratado nesta mudança. O reset do fim do round 19 acontece **antes**
do bloqueio, então o modelo inicial servido aos clientes no round 20 (`get_server_model`, e usado na
avaliação "Modelo Inicial") é treinado com o dataset completo (`load_dataset_for_server` sem exclusão).
Se esse modelo inicial vencer a comparação local/global (`client_utils.py`, `evaluate`), suas árvores
podem ser reenviadas. O impacto esperado é pequeno (poucas amostras por classe), mas não foi medido.

## Testes

```
.venv/bin/python -m unittest tests.test_unlearning_validacao -v
```

| Caso | Esperado |
|---|---|
| Round 21, `blocked_clients = {0}` | estratégia e validação com exclusão `{0}` |
| Round 5, `blocked_clients = {}` | sem exclusão (`None`), como antes |
| Resets nos rounds 21 e 22 | exclusão `{0}` persiste |

Resultado com a correção: 3/3 OK. Com o bug reintroduzido em uma cópia temporária: 2 falhas
(`AssertionError: None != {0}`).

Os testes verificam a lógica do servidor, não os números finais de um run completo.

## Impacto nos resultados

Runs de unlearning feitos **antes** desta correção usaram o código com o vazamento. Os rounds 21–40
desses runs não são comparáveis aos rounds 21–40 de runs feitos depois. O round 1–20 não é afetado.
Para comparação justa, refazer os runs de unlearning com o código corrigido.
