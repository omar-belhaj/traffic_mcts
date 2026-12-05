"""Lance les expériences du projet et enregistre les résultats dans results/<expérience>.csv.

Exemples :
    python experiments.py main                 # comparaison principale
    python experiments.py all --quick          # tout, en version rapide (pour tester)
    python experiments.py budget --seeds 30 --workers 8

Chaque ligne du CSV = un épisode (expérience, scénario, contrôleur, paramètres, graine, métriques).
Toutes les méthodes voient le même trafic pour une graine donnée (nombres aléatoires communs).
"""
from __future__ import annotations

import argparse
import os
import time
from multiprocessing import Pool

import pandas as pd

from trafficmcts import Params, get_scenario, run_episode

MC_METHODS = ["uct_random", "uct_greedy", "sh", "nrpa"]


def job(experiment, scenario, controller, seeds, params_kw=None, reduced=False, **ctrl_kw):
    return [dict(experiment=experiment, scenario=scenario, controller=controller, seed=s,
                 params_kw=params_kw or {}, reduced=reduced, ctrl_kw=ctrl_kw) for s in seeds]


def build_jobs(name: str, seeds) -> list:
    J = []
    if name == "main":
        # Q : MCTS fait-il mieux que les méthodes classiques, et dans quels scénarios ?
        for sc in ["balanced", "asymmetric", "peak"]:
            for c in ["fixed", "random", "greedy"] + MC_METHODS:
                J += job(name, sc, c, seeds, budget=200, horizon=60)
    elif name == "budget":
        # Q : effet du nombre de simulations (qualité vs temps de calcul)
        for sc in ["asymmetric", "peak"]:
            for b in [10, 25, 50, 100, 200, 500, 1000]:
                for c in MC_METHODS:
                    J += job(name, sc, c, seeds, budget=b, horizon=60)
            J += job(name, sc, "greedy", seeds)
    elif name == "uct_params":
        # Q : sensibilité d'UCT à la constante d'exploration et à l'horizon
        for c in [0.1, 0.3, 0.7, 1.4, 2.8]:
            for h in [20, 40, 60, 120]:
                J += job(name, "asymmetric", "uct_greedy", seeds, budget=200, horizon=h, c=c)
    elif name == "dp_gap":
        # Q : à quelle distance de l'optimum exact sont les méthodes ? (modèle réduit, demande stationnaire)
        for sc in ["balanced", "asymmetric"]:
            for c in ["fixed", "greedy", "dp"]:
                J += job(name, sc, c, seeds, reduced=True)
            for b in [25, 100, 400]:
                for c in MC_METHODS:
                    J += job(name, sc, c, seeds, reduced=True, budget=b, horizon=60)
    elif name == "rave":
        # Q : RAVE aide-t-il quand la valeur d'une action dépend fortement du moment ?
        for b in [25, 100, 400]:
            for c in ["uct_random", "uct_random_rave", "uct_greedy", "uct_greedy_rave"]:
                J += job(name, "asymmetric", c, seeds, budget=b, horizon=60)
    elif name == "nrpa":
        # Q : NRPA avec futur connu (oracle) vs futur tiré (1 ou K scénarios) ; même budget en simulations
        for sc in ["asymmetric", "peak"]:
            J += job(name, sc, "nrpa_oracle", seeds, budget=200, horizon=60)
            for K in [1, 4, 8]:
                J += job(name, sc, "nrpa", seeds, budget=200, horizon=60, n_scenarios=K)
            J += job(name, sc, "uct_greedy", seeds, budget=200, horizon=60)
    elif name == "lost_time":
        # Q (contrôle) : l'avantage de la planification vient-il du temps perdu au changement ?
        for y in [0, 2, 4]:
            for c in ["fixed", "greedy", "uct_greedy", "sh"]:
                J += job(name, "asymmetric", c, seeds, params_kw={"yellow": y}, budget=200, horizon=60)
    elif name == "robustness":
        # Q : que se passe-t-il si le modèle interne surestime / sous-estime la demande ?
        for err in [-0.3, -0.15, 0.0, 0.15, 0.3]:
            for c in ["uct_greedy", "sh"]:
                J += job(name, "asymmetric", c, seeds, budget=200, horizon=60, demand_error=err)
        J += job(name, "asymmetric", "greedy", seeds)
    else:
        raise ValueError(name)
    return J


EXPERIMENTS = ["main", "budget", "uct_params", "dp_gap", "rave", "nrpa", "lost_time", "robustness"]
DURATION, WARMUP = 1800, 300


def run_job(j):
    params = Params.reduced(**j["params_kw"]) if j["reduced"] else Params(**j["params_kw"])
    m = run_episode(j["controller"], params, get_scenario(j["scenario"]), j["seed"],
                    duration=DURATION, warmup=WARMUP, **j["ctrl_kw"])
    row = {k: v for k, v in j.items() if k not in ("params_kw", "ctrl_kw")}
    row.update({f"p_{k}": v for k, v in j["params_kw"].items()})
    row.update(j["ctrl_kw"])
    row.update(m)
    return row


def _init(duration, warmup):
    global DURATION, WARMUP
    DURATION, WARMUP = duration, warmup


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("experiment", choices=EXPERIMENTS + ["all"])
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--duration", type=int, default=1800)
    ap.add_argument("--warmup", type=int, default=300)
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--quick", action="store_true", help="5 graines, épisodes de 15 min (pour tester)")
    ap.add_argument("--out", default="results")
    args = ap.parse_args()
    if args.quick:
        args.seeds, args.duration, args.warmup = 5, 900, 150

    os.makedirs(args.out, exist_ok=True)
    names = EXPERIMENTS if args.experiment == "all" else [args.experiment]
    seeds = list(range(args.seeds))
    for name in names:
        jobs = build_jobs(name, seeds)
        t0 = time.time()
        print(f"[{name}] {len(jobs)} épisodes sur {args.workers} processus...", flush=True)
        rows = []
        with Pool(args.workers, initializer=_init, initargs=(args.duration, args.warmup)) as pool:
            for i, r in enumerate(pool.imap_unordered(run_job, jobs, chunksize=1), 1):
                rows.append(r)
                if i % max(1, len(jobs) // 10) == 0:
                    print(f"  {i}/{len(jobs)} ({time.time() - t0:.0f}s)", flush=True)
        df = pd.DataFrame(rows).sort_values(["scenario", "controller", "seed"])
        path = os.path.join(args.out, f"{name}.csv")
        df.to_csv(path, index=False)
        print(f"[{name}] terminé en {time.time() - t0:.0f}s -> {path}")


if __name__ == "__main__":
    main()
