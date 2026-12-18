#!/usr/bin/env bash
# Roda as redes neurais de 8 camadas com 3 sementes, antes e depois do unlearning.
# Sequencial (um por vez), para não disputar CPU/GPU/RAM. Saída: neural_network_training/results/
# Execução a partir da raiz do projeto ou de neural_network_training/ (usa caminho absoluto).
set -u
PROJ="$(cd "$(dirname "$0")/.." && pwd)"
PY="$PROJ/.venv/bin/python"
DIR="$PROJ/neural_network_training"
PART="kuhar_preprocessed_fft/dominant_client"
LOGS="$PROJ/logs/nn_seeds_2026-12-17"
mkdir -p "$LOGS"
cd "$DIR" || exit 1

for SEED in 1 2 3; do
  echo "[$(date +%T)] inicio ANTES (10 clientes) seed=$SEED"
  "$PY" train_federated_nn_8layers_all_clients.py --partition "$PART" \
      --num-rounds 40 --num-clients 10 --epochs 5 --seed "$SEED" \
      > "$LOGS/antes_seed${SEED}.log" 2>&1
  echo "[$(date +%T)] fim ANTES seed=$SEED exit=$?"

  echo "[$(date +%T)] inicio DEPOIS (sem cliente 0, 9 clientes) seed=$SEED"
  "$PY" train_federated_nn_8layers_without_client0.py --partition "$PART" \
      --num-rounds 40 --num-clients 9 --epochs 5 --seed "$SEED" \
      > "$LOGS/depois_seed${SEED}.log" 2>&1
  echo "[$(date +%T)] fim DEPOIS seed=$SEED exit=$?"
done
echo "[$(date +%T)] TODAS AS EXECUCOES TERMINARAM"
