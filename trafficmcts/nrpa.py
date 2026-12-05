"""NRPA (Nested Rollout Policy Adaptation) en horizon glissant.

À chaque décision, NRPA cherche une bonne SÉQUENCE d'actions sur l'horizon, puis on
applique seulement sa première action (et on recommence 5 s plus tard).

- Politique de playout : softmax sur des poids w[code(coup)], code = (profondeur, action).
  Ce codage par position est cohérent car les actions légales à chaque profondeur ne
  dépendent que des actions précédentes (pas de l'aléa).
- Adaptation : on augmente les poids des coups de la meilleure séquence (pas alpha) et
  on diminue les coups légaux proportionnellement à leur probabilité (gradient du log-softmax).
- Niveaux imbriqués : NRPA(niveau) appelle N fois NRPA(niveau-1) ; au niveau 0, un playout.
  Budget = N^niveau playouts (× nombre de scénarios évalués par playout).

NRPA est conçu pour des problèmes déterministes. Trois façons de l'appliquer ici :
  - oracle=True       : on lui donne le VRAI futur (borne non réalisable, comme la
                        régulation de bus avec arrivées connues) ;
  - n_scenarios=1     : un seul futur tiré au hasard (risque de sur-apprendre ce futur) ;
  - n_scenarios=K > 1 : on optimise le coût moyen sur K futurs tirés (approximation par
                        moyenne d'échantillon), fixés pendant toute la recherche.
"""
from __future__ import annotations

import math
import random

from .core import Params, legal_actions, simulate
from .model import PlannerModel


class NRPAController:
    def __init__(self, params: Params, model: PlannerModel, level: int = 2, iterations: int = 10,
                 horizon: int = 60, alpha: float = 1.0, n_scenarios: int = 1, oracle: bool = False,
                 gamma: float = 1.0, seed: int = 0):
        self.params = params
        self.model = model
        self.level = level
        self.N = iterations
        dI = params.decision_interval
        self.horizon = max(dI, dI * round(horizon / dI))
        self.alpha = alpha
        self.K = 1 if oracle else n_scenarios
        self.oracle = oracle
        self.gamma = gamma
        self.prng = random.Random(seed)
        self.name = "nrpa_oracle" if oracle else f"nrpa_k{self.K}"
        self.last_stats = None

    # ------------------------------------------------------------------------------------
    def act(self, env) -> int:
        p = self.params
        s0 = env.state
        legal0 = legal_actions(s0, p)
        if len(legal0) == 1:
            return legal0[0]
        if self.oracle:
            self._scen = [env.future_exogenous(self.horizon)]
        else:
            self._scen = [self.model.sample(s0.t, self.horizon) for _ in range(self.K)]
        self._s0 = s0
        score, seq, _ = self._nrpa(self.level, {})
        self.last_stats = {"best_score": score, "best_sequence": seq}
        return seq[0]

    # ------------------------------------------------------------------------------------
    def _playout(self, policy: dict):
        p, H, dI = self.params, self.horizon, self.params.decision_interval
        states = [self._s0.copy() for _ in self._scen]
        costs = [0.0] * len(self._scen)
        seq, legals = [], []
        k, d, disc = 0, 0, 1.0
        while k < H:
            legal = legal_actions(states[0], p)  # identique pour tous les scénarios
            if len(legal) == 1:
                a = legal[0]
            else:
                w = [math.exp(policy.get((d, b), 0.0)) for b in legal]
                r = self.prng.random() * sum(w)
                a = legal[-1]
                for b, wb in zip(legal, w):
                    r -= wb
                    if r <= 0:
                        a = b
                        break
            seq.append(a)
            legals.append(legal)
            for i, (arr, u) in enumerate(self._scen):
                costs[i] += disc * simulate(states[i], a, dI, arr, u, k, p)
            disc *= self.gamma
            k += dI
            d += 1
        return -sum(costs) / len(costs), seq, legals

    def _adapt(self, policy: dict, seq, legals) -> dict:
        new = dict(policy)
        for d, (a, legal) in enumerate(zip(seq, legals)):
            if len(legal) == 1:
                continue
            exps = {b: math.exp(policy.get((d, b), 0.0)) for b in legal}
            z = sum(exps.values())
            new[(d, a)] = new.get((d, a), 0.0) + self.alpha
            for b in legal:
                new[(d, b)] = new.get((d, b), 0.0) - self.alpha * exps[b] / z
        return new

    def _nrpa(self, level: int, policy: dict):
        if level == 0:
            return self._playout(policy)
        best = (-math.inf, None, None)
        for _ in range(self.N):
            res = self._nrpa(level - 1, dict(policy))
            if res[0] >= best[0]:
                best = res
            policy = self._adapt(policy, best[1], best[2])
        return best
