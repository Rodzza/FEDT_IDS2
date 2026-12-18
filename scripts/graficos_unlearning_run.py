#!/usr/bin/env python3
"""Gera os gráficos antigos de unlearning (scripts/graficos_unlearning.py) para uma run específica.

O script original tem caminhos fixos para a run 5. Este wrapper importa o módulo,
troca os caminhos pelos da run pedida e chama o main() original. Assim os gráficos
têm exatamente o mesmo formato dos antigos.

Saída: figures/best_trees_run<N>/ (não sobrescreve figures/best_trees/).

Uso (na raiz do projeto):
    .venv/bin/python scripts/graficos_unlearning_run.py --run 9
"""

import argparse
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PASTA_KUHAR = "results/best_trees/kuhar_preprocessed_fft/dominant_client"


def carregar_modulo_original():
    caminho = ROOT / "scripts" / "graficos_unlearning.py"
    spec = importlib.util.spec_from_file_location("graficos_unlearning", caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)  # o bloco __main__ não roda aqui
    return modulo


def main():
    parser = argparse.ArgumentParser(description="Gráficos antigos de unlearning para uma run.")
    parser.add_argument("--run", type=int, required=True, help="número da run (ex.: 9)")
    args = parser.parse_args()
    n = args.run

    clientes = [ROOT / PASTA_KUHAR / f"client-id-{c}" / f"best_trees_client-id-{c}_{n}.json"
                for c in range(10)]
    faltando = [str(c) for c in clientes if not c.exists()]
    servidor = ROOT / PASTA_KUHAR / "server" / f"best_trees_server_{n}.json"
    if faltando or not servidor.exists():
        raise SystemExit(f"Arquivos da run {n} incompletos: {faltando or servidor}")

    modulo = carregar_modulo_original()

    # Os caminhos do módulo são relativos ao ROOT do projeto, como no script original.
    modulo.CLIENT_FILES = [c.relative_to(ROOT) for c in clientes]
    modulo.SERVER_FILE = servidor.relative_to(ROOT)
    modulo.FIG_DIR = ROOT / "figures" / f"best_trees_run{n}"
    modulo.FIG_DIR.mkdir(parents=True, exist_ok=True)

    # Não há monitoramento de CPU/RAM para esta run: aponta para um arquivo inexistente
    # para que as figuras de CPU/memória não usem dados de outra run.
    modulo.CPU_FILE = ROOT / "logs" / "cpu_ram" / f"_sem_monitoramento_run_{n}.json"

    print(f"[RUN {n}] Figuras em: {modulo.FIG_DIR}")
    modulo.main()


if __name__ == "__main__":
    main()
