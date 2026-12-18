#!/usr/bin/env bash
# Espera o fim de todos os treinos, gera a comparação, cria atalhos na área de trabalho e desliga.
cd /home/rodzza/Downloads/FEDT_IDS2-main || exit 1
LOG=logs/vigia_desligar.log
until grep -q "TODAS AS EXECUCOES TERMINARAM" logs/nn_seeds_controle.txt; do sleep 60; done
echo "[$(date +%T)] treinos terminaram; gerando comparacao" >> "$LOG"
.venv/bin/python scripts/comparar_rf_nn_seeds.py > logs/comparacao_final.txt 2>&1
echo "[$(date +%T)] comparacao exit=$?" >> "$LOG"

DESK="/home/rodzza/Área de trabalho"
PASTA="figures/comparacao_rf_nn_2026-12-17"
mkdir -p "$DESK"
ln -sfn "$PWD/$PASTA/comparacao_rf_nn.png" "$DESK/RF x NN - grafico comparacao.png"
ln -sfn "$PWD/$PASTA/tabela_comparacao.md" "$DESK/RF x NN - tabela comparacao.md"
ln -sfn "$PWD/$PASTA" "$DESK/RF x NN - pasta de figuras"
echo "[$(date +%T)] atalhos criados em $DESK" >> "$LOG"

sync
echo "[$(date +%T)] tentando desligar" >> "$LOG"
systemctl poweroff >> "$LOG" 2>&1
echo "[$(date +%T)] desligamento recusado (exit=$?)" >> "$LOG"
