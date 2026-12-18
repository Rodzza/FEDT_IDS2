"""Ablação RF (bagging) x XGBoost (boosting) num round do FedT, sem gRPC.

Mesmas partições e hiperparâmetros do config.toml. Separa dois efeitos:
  - unidade trocada: árvore profunda (RF) x booster (XGBoost)
  - regra de voto: maioria (hard) x média das probabilidades (soft)
Uso: python ablacao_rf_xgb.py <pasta_particoes> <saida.json> [seeds...]
"""
import json, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
from sklearn.utils.class_weight import compute_sample_weight

PART = Path(sys.argv[1]); OUT = Path(sys.argv[2])
SEEDS = [int(s) for s in sys.argv[3:]] or [0, 1, 2]
LABELS = list(range(18)); NC = 18
RF_TREES = 200          # round 19: 10 + 10 x 19
XGB_BOOSTERS = 5
XGB = dict(objective="multi:softprob", num_class=NC, max_depth=4, eta=0.3, subsample=0.8,
           colsample_bytree=0.3, min_child_weight=1.0, tree_method="hist", max_bin=64,
           nthread=8, verbosity=0)
XGB["lambda"] = 1.0

def load(c, split):
    df = pd.read_csv(PART / f"client_{c}" / f"{split}.csv")
    return df.drop(columns="activity").to_numpy(np.float32), df["activity"].to_numpy()

data = {c: (load(c, "train"), load(c, "test")) for c in range(10)}
f1m = lambda y, p: f1_score(y, p, labels=LABELS, average="macro", zero_division=0)

def hard(probas):   # cada unidade vota na classe de maior probabilidade
    votes = np.argmax(probas, axis=2)                       # (unidades, n)
    counts = np.apply_along_axis(lambda v: np.bincount(v, minlength=NC), 0, votes)
    return np.argmax(counts, axis=0)

def soft(probas):
    return np.argmax(probas.mean(axis=0), axis=1)

results = []
for seed in SEEDS:
    rng = np.random.default_rng(seed)
    # test de cada cliente dividido ao meio: metade A = pool de validação do servidor, metade B = avaliação
    A, B = {}, {}
    for c in range(10):
        X, y = data[c][1]
        idx = rng.permutation(len(y)); h = len(y) // 2
        A[c] = (X[idx[:h]], y[idx[:h]]); B[c] = (X[idx[h:]], y[idx[h:]])

    def val_set(clients):
        X = np.vstack([A[c][0] for c in clients]); y = np.concatenate([A[c][1] for c in clients])
        i = rng.choice(len(y), size=min(1000, len(y)), replace=False)
        return X[i], y[i]

    units = {}  # (modelo, cliente) -> lista de funções predict_proba
    t_fit = {}
    for c in range(10):
        Xtr, ytr = data[c][0]
        t = time.time()
        rf = RandomForestClassifier(n_estimators=RF_TREES, max_depth=20, max_features="sqrt",
                                    class_weight="balanced_subsample", n_jobs=8,
                                    random_state=int(rng.integers(1 << 30))).fit(Xtr, ytr)
        t_fit[("rf", c)] = time.time() - t
        units[("rf", c)] = rf.estimators_
        t = time.time()
        base_w = compute_sample_weight("balanced", ytr); boosters = []
        for _ in range(XGB_BOOSTERS):
            w = base_w * rng.poisson(1.0, size=len(ytr))
            d = xgb.QuantileDMatrix(Xtr, label=ytr, weight=w, max_bin=64)
            boosters.append(xgb.train({**XGB, "seed": int(rng.integers(1 << 30))}, d, num_boost_round=20))
        t_fit[("xgb", c)] = time.time() - t
        units[("xgb", c)] = boosters
        print(f"seed {seed} cliente {c}: rf {t_fit[('rf', c)]:.1f}s xgb {t_fit[('xgb', c)]:.1f}s", flush=True)

    def proba(model, u, X):
        if model == "rf":
            return u.predict_proba(X)
        return u.inplace_predict(X).reshape(-1, NC)

    for scen, clients in [("com_cliente_0", list(range(10))), ("sem_cliente_0", list(range(1, 10)))]:
        Xv, yv = val_set(clients)
        rec = {"seed": seed, "cenario": scen}
        for model in ["rf", "xgb"]:
            # best_trees: as 50% melhores unidades de cada cliente por F1 macro na validação
            sel, unit_f1 = [], {}
            for c in clients:
                us = units[(model, c)]
                f = [f1m(yv, np.argmax(proba(model, u, Xv), 1)) for u in us]
                unit_f1[c] = f
                order = np.argsort(f)[::-1][: len(us) // 2]
                sel += [us[i] for i in order]
            rec[f"{model}_unit_f1"] = {str(c): [float(np.mean(v)), float(np.min(v)), float(np.max(v))] for c, v in unit_f1.items()}
            rec[f"{model}_n_sel"] = len(sel)
            # avaliação: F1 macro sobre a metade B agrupada dos clientes 1-9 (evita classes sem suporte)
            XB = np.vstack([B[c][0] for c in range(1, 10)]); yB = np.concatenate([B[c][1] for c in range(1, 10)])
            P = np.stack([proba(model, u, XB) for u in sel])
            rec[f"{model}_onehot"] = float(np.mean(P.max(axis=2) > 0.999))
            rec[f"{model}_maxprob_medio"] = float(P.max(axis=2).mean())
            for vote, fn in [("hard", hard), ("soft", soft)]:
                rec[f"{model}_{vote}_global"] = f1m(yB, fn(P))
            # modelo só local (cada cliente pequeno sozinho, todas as suas unidades), predições agrupadas
            if scen == "com_cliente_0":
                preds = []
                for c in range(1, 10):
                    Pc = np.stack([proba(model, u, B[c][0]) for u in units[(model, c)]])
                    preds.append((hard if model == "rf" else soft)(Pc))
                rec[f"{model}_local"] = f1m(yB, np.concatenate(preds))
        rec["fit_time"] = {f"{m}_{c}": v for (m, c), v in t_fit.items()}
        results.append(rec)
        print(json.dumps({k: v for k, v in rec.items() if not isinstance(v, (dict, list))}), flush=True)

OUT.write_text(json.dumps(results, indent=1))
