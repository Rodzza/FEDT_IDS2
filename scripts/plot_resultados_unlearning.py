#!/usr/bin/env python3
"""Gráficos dos resultados do FedT com unlearning (dataset KuHAR, cliente dominante 0).

Lê os JSONs de clientes gerados por fedt/client.py em:
    results/best_trees/kuhar_preprocessed_fft/dominant_client/client-id-<ID>/best_trees_client-id-<ID>_<RUN>.json

Grupos de runs:
  - PRE_FIX: executados antes da correção de validação do unlearning (2026-12-17)
  - a run pós-correção escolhida (--run N); padrão: POST_FIX

Saída:
  figures/unlearning_validacao/                 (padrão: run 8)
  figures/unlearning_validacao/run_<N>/         (com --run N)
    f1_macro_por_round.png       F1 macro médio entre clientes ativos, por round
    mcc_por_round.png            MCC médio entre clientes ativos, por round
    f1_por_cliente_post_fix.png  F1 de cada cliente por round na run pós-correção

Uso (na raiz do projeto):
    .venv/bin/python scripts/plot_resultados_unlearning.py
    .venv/bin/python scripts/plot_resultados_unlearning.py --run 9
"""

import argparse
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PASTA = ROOT / "results" / "best_trees" / "kuhar_preprocessed_fft" / "dominant_client"
SAIDA_BASE = ROOT / "figures" / "unlearning_validacao"

ROUND_UNLEARNING = 20          # config.toml: unlearning_round
CLIENTE_DOMINANTE = 0          # config.toml: dominant_client_id
NUM_CLIENTES = 10

# Runs completos. O run 6 foi interrompido no round 4 e é excluído.
PRE_FIX = [1, 2, 3, 4, 5, 7]   # executados antes da correção de 2026-12-17
POST_FIX_PADRAO = [8]          # primeiro run feito com a correção

PADRAO = re.compile(r"client-id-(\d+)_(\d+)\.json$")


def carregar_runs():
    """Retorna {run: {cliente: {round: {'f1': x, 'mcc': y}}}}."""
    runs = {}
    for arq in PASTA.glob("client-id-*/best_trees_client-id-*_*.json"):
        m = PADRAO.search(arq.name)
        if not m:
            continue
        cliente, run = int(m.group(1)), int(m.group(2))
        dados = json.loads(arq.read_text(encoding="utf-8"))
        runs.setdefault(run, {})[cliente] = {
            int(r): {"f1": v["f1_score"], "mcc": v["mcc"]} for r, v in dados.items()
        }
    return runs


def serie_media(run_dados, metrica):
    """Média entre clientes que reportaram cada round. Retorna (rounds, valores)."""
    por_round = {}
    for cliente_dados in run_dados.values():
        for r, valores in cliente_dados.items():
            por_round.setdefault(r, []).append(valores[metrica])
    rounds = sorted(por_round)
    return np.array(rounds), np.array([np.mean(por_round[r]) for r in rounds])


def marcar_unlearning(ax):
    ax.axvline(ROUND_UNLEARNING - 0.5, color="black", linestyle="--", linewidth=1)
    ax.text(ROUND_UNLEARNING - 0.3, ax.get_ylim()[0], " unlearning\n (cliente 0 removido)",
            fontsize=8, va="bottom")


def plot_metrica_por_round(runs, pos_runs, metrica, rotulo, arquivo, saida):
    fig, ax = plt.subplots(figsize=(9, 5))

    for run in PRE_FIX:
        if run in runs:
            r, v = serie_media(runs[run], metrica)
            ax.plot(r, v, color="tab:gray", alpha=0.45, linewidth=1)

    pre = [serie_media(runs[run], metrica) for run in PRE_FIX if run in runs]
    if pre:
        r = pre[0][0]
        matriz = np.array([v for (rr, v) in pre if len(rr) == len(r)])
        ax.plot(r, matriz.mean(axis=0), color="tab:blue", linewidth=2.2,
                label=f"Antes da correção (média de {len(matriz)} runs)")
        ax.fill_between(r, matriz.min(axis=0), matriz.max(axis=0), color="tab:blue", alpha=0.12)

    for run in pos_runs:
        r, v = serie_media(runs[run], metrica)
        ax.plot(r, v, color="tab:orange", linewidth=2.2,
                label=f"Depois da correção (run {run})")

    ax.set_xlabel("Round")
    ax.set_ylabel(rotulo)
    ax.set_title(f"{rotulo} médio entre clientes ativos por round — KuHAR, unlearning no round {ROUND_UNLEARNING}")
    ax.grid(alpha=0.3)
    ax.legend(loc="lower right")
    fig.tight_layout()
    marcar_unlearning(ax)
    fig.savefig(saida / arquivo, dpi=150)
    plt.close(fig)
    print("salvo:", saida / arquivo)


def plot_f1_por_cliente(runs, run, saida):
    fig, ax = plt.subplots(figsize=(9, 5))
    cores = plt.cm.tab10(np.arange(NUM_CLIENTES))
    for cliente in range(NUM_CLIENTES):
        if cliente not in runs[run]:
            continue
        dados = runs[run][cliente]
        rounds = sorted(dados)
        f1 = [dados[r]["f1"] for r in rounds]
        rotulo = f"cliente {cliente}" + (" (dominante, removido)" if cliente == CLIENTE_DOMINANTE else "")
        ax.plot(rounds, f1, color=cores[cliente],
                linewidth=2.5 if cliente == CLIENTE_DOMINANTE else 1.2, label=rotulo)
    ax.set_xlabel("Round")
    ax.set_ylabel("F1 macro")
    ax.set_title(f"F1 macro por cliente — run {run} (pós-correção)")
    ax.grid(alpha=0.3)
    ax.legend(ncol=2, fontsize=8, loc="lower right")
    fig.tight_layout()
    marcar_unlearning(ax)
    arquivo = "f1_por_cliente_post_fix.png"
    fig.savefig(saida / arquivo, dpi=150)
    plt.close(fig)
    print("salvo:", saida / arquivo)


def main():
    parser = argparse.ArgumentParser(description="Gráficos de uma run pós-correção do unlearning.")
    parser.add_argument("--run", type=int, default=None,
                        help="número da run a plotar (ex.: 9). Sem isso, usa a run 8.")
    args = parser.parse_args()

    if args.run is None:
        pos_runs, saida = POST_FIX_PADRAO, SAIDA_BASE
    else:
        pos_runs, saida = [args.run], SAIDA_BASE / f"run_{args.run}"
    saida.mkdir(parents=True, exist_ok=True)

    runs = carregar_runs()
    print("runs encontrados:", sorted(runs))
    faltando = [r for r in pos_runs if r not in runs]
    if faltando:
        raise SystemExit(f"Run(s) {faltando} não encontrada(s) em {PASTA}")

    plot_metrica_por_round(runs, pos_runs, "f1", "F1 macro", "f1_macro_por_round.png", saida)
    plot_metrica_por_round(runs, pos_runs, "mcc", "MCC", "mcc_por_round.png", saida)
    for run in pos_runs:
        plot_f1_por_cliente(runs, run, saida)


if __name__ == "__main__":
    main()
