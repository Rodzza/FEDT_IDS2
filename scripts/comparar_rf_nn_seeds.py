#!/usr/bin/env python3
"""Compara RF (FedT, best_trees) e NN (DeepMLP8) com as mesmas métricas.

Métricas usadas (as mesmas nos dois lados): acurácia, F1 macro e MCC.
- RF: campos f1_score (macro), accuracy e mcc dos JSONs de clientes.
- NN: só os runs com a chave "seed" em _run_meta.json (feitos após a correção do F1 macro).
  Os runs antigos da NN gravaram F1 ponderado e não entram nesta comparação.

Antes do unlearning = rounds 0-19 (10 clientes). Depois = rounds 20-39 (sem o cliente 0).
Para cada run: média entre os clientes ativos em cada round. Entre sementes: média e desvio.

Saída: figures/comparacao_rf_nn_2026-12-17/ (tabela .md e gráfico .png).

Uso (raiz do projeto):  .venv/bin/python scripts/comparar_rf_nn_seeds.py [--rf-run 9]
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
RF_PASTA = ROOT / "results" / "best_trees" / "kuhar_preprocessed_fft" / "dominant_client"
NN_PASTA = ROOT / "neural_network_training" / "results"
SAIDA = ROOT / "figures" / "comparacao_rf_nn_2026-12-17"

ROUND_UNL = 20
METRICAS = [("accuracy", "Acurácia"), ("f1_score", "F1 macro"), ("mcc", "MCC")]


def serie_rf(run):
    """{metrica: {round(0-based): média entre clientes}} para uma run do RF."""
    dados = {m: {} for m, _ in METRICAS}
    for c in range(10):
        arq = RF_PASTA / f"client-id-{c}" / f"best_trees_client-id-{c}_{run}.json"
        d = json.loads(arq.read_text(encoding="utf-8"))
        for r, v in d.items():
            for m, _ in METRICAS:
                dados[m].setdefault(int(r), []).append(v[m])
    return {m: {r: float(np.mean(v)) for r, v in sorted(dados[m].items())} for m, _ in METRICAS}


def serie_nn(pasta):
    """Mesmo formato do serie_rf, para uma pasta de run da NN (rounds 1-based -> 0-based)."""
    dados = {m: {} for m, _ in METRICAS}
    clientes = sorted(p for p in (pasta / "dominant_client").iterdir() if p.is_dir())
    for pc in clientes:
        for arq in pc.glob("nn_client-id-*.json"):
            d = json.loads(arq.read_text(encoding="utf-8"))
            for r, v in d.items():
                for m, _ in METRICAS:
                    dados[m].setdefault(int(r) - 1, []).append(v[m])
    return {m: {r: float(np.mean(v)) for r, v in sorted(dados[m].items())} for m, _ in METRICAS}


def runs_nn_novas():
    """Retorna {'antes': [pastas], 'depois': [pastas]} só para runs com seed registrada."""
    grupos = {"antes": [], "depois": []}
    for pasta in sorted(NN_PASTA.glob("kuhar_preprocessed_fft-*")):
        meta_arq = pasta / "_run_meta.json"
        if not meta_arq.exists():
            continue
        meta = json.loads(meta_arq.read_text(encoding="utf-8"))
        if "seed" not in meta:
            continue
        chave = "depois" if meta.get("excluded_client_ids") else "antes"
        grupos[chave].append((meta["seed"], pasta))
    return grupos


def desvio(valores_por_seed):
    """Desvio padrão amostral entre sementes (0 se houver só uma)."""
    return float(np.std(valores_por_seed, ddof=1)) if len(valores_por_seed) > 1 else 0.0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rf-run", type=int, default=9, help="run do RF pós-correção a comparar")
    args = parser.parse_args()
    SAIDA.mkdir(parents=True, exist_ok=True)

    rf = serie_rf(args.rf_run)
    grupos = runs_nn_novas()
    nn = {g: [serie_nn(p) for _, p in grupos[g]] for g in ("antes", "depois")}
    seeds = {g: [s for s, _ in grupos[g]] for g in grupos}
    for g in nn:
        if not nn[g]:
            raise SystemExit(f"Nenhuma run NN com seed encontrada para o grupo '{g}'.")

    linhas = []
    linhas.append(f"# Comparação RF (run {args.rf_run}) x NN (DeepMLP8)\n")
    linhas.append(f"NN: sementes antes={seeds['antes']}, depois={seeds['depois']}. "
                  "Valores: média entre clientes por round, depois média entre rounds do período. "
                  "NN depois = mean ± desvio entre sementes.\n")
    linhas.append("| Métrica | Período | RF (run {}) | NN (antes do unlearning) | NN (depois, re-treino sem cliente 0) |".format(args.rf_run))
    linhas.append("|---|---|---|---|---|")
    for m, nome in METRICAS:
        for periodo, rng in [("rounds 0–19 (antes)", range(0, 20)), ("rounds 20–39 (depois)", range(20, 40))]:
            v_rf = np.mean([rf[m][r] for r in rng])
            # Uma média por seed (sobre o período); média e desvio entre seeds.
            por_seed_a = [np.mean([s[m][r] for r in rng]) for s in nn["antes"]]
            por_seed_d = [np.mean([s[m][r] for r in rng]) for s in nn["depois"]]
            linhas.append(f"| {nome} | {periodo} | {v_rf:.4f} | {np.mean(por_seed_a):.4f} ± {desvio(por_seed_a):.4f} "
                          f"| {np.mean(por_seed_d):.4f} ± {desvio(por_seed_d):.4f} |")
        v_rf39 = rf[m][39]
        ma = [s[m][39] for s in nn["antes"]]
        md = [s[m][39] for s in nn["depois"]]
        linhas.append(f"| {nome} | round 39 (final) | {v_rf39:.4f} | {np.mean(ma):.4f} ± {np.std(ma, ddof=1) if len(ma)>1 else 0:.4f} | {np.mean(md):.4f} ± {np.std(md, ddof=1) if len(md)>1 else 0:.4f} |")
    linhas.append("\nRessalva: o RF grava, por cliente, o melhor entre modelo local e global (escolhido pelo F1 no próprio teste); "
                  "a NN grava só o modelo global. Isso favorece o RF.")
    md_texto = "\n".join(linhas) + "\n"
    (SAIDA / "tabela_comparacao.md").write_text(md_texto, encoding="utf-8")
    print(md_texto)

    fig, eixos = plt.subplots(1, 3, figsize=(16, 5))
    for ax, (m, nome) in zip(eixos, METRICAS):
        rounds = np.arange(40)
        ax.plot(rounds, [rf[m][r] for r in rounds], color="tab:green", linewidth=2, label=f"RF (run {args.rf_run})")
        for g, cor, rot in [("antes", "tab:blue", "NN antes do unlearning"), ("depois", "tab:orange", "NN re-treino sem cliente 0")]:
            curvas = np.array([[s[m][r] for r in rounds] for s in nn[g]])
            ax.plot(rounds, curvas.mean(axis=0), color=cor, linewidth=2, label=f"{rot} (média de {len(curvas)} sementes)")
            ax.fill_between(rounds, curvas.min(axis=0), curvas.max(axis=0), color=cor, alpha=0.15)
        ax.axvline(ROUND_UNL - 0.5, color="black", linestyle="--", linewidth=1)
        ax.set_xlabel("Round (0–39)")
        ax.set_ylabel(nome)
        ax.set_title(nome)
        ax.grid(alpha=0.3)
    eixos[0].legend(fontsize=8, loc="lower right")
    fig.suptitle("RF x NN — KuHAR, unlearning do cliente 0 no round 20 (faixa = mín–máx entre sementes)")
    fig.tight_layout()
    fig.savefig(SAIDA / "comparacao_rf_nn.png", dpi=150)
    print("salvo:", SAIDA / "comparacao_rf_nn.png")


if __name__ == "__main__":
    main()
