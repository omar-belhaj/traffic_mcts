"""Sequential Halving à la racine, sur des macro-actions.

Avec seulement deux actions (garder / changer), il n'y aurait presque rien à éliminer.
On fait donc choisir SH entre des macro-actions :
    « garder encore k décisions (k × 5 s), puis changer », k = 0 .. max_wait
ensuite la politique de rollout prend le relais jusqu'à l'horizon.
La décision immédiate est CHANGER si la meilleure macro est k = 0, sinon GARDER.

Pourquoi SH : à chaque décision on veut seulement identifier la meilleure option
avec un budget fixe (regret simple), pas bien jouer pendant la recherche (regret
cumulé, ce qu'optimise UCB). SH est conçu pour ce critère.

Les macros d'un même tour sont évaluées sur les MÊMES futurs tirés (nombres aléatoires
communs), ce qui réduit la variance de la comparaison.
"""
from __future__ import annotations

import math
import random

from .core import KEEP, SWITCH, Params, legal_actions, simulate
from .model import PlannerModel, make_rollout_policy


class SequentialHalvingController:
    def __init__(self, params: Params, model: PlannerModel, budget: int = 200, horizon: int = 60,
                 max_wait: int = 4, rollout: str = "greedy", gamma: float = 1.0, seed: int = 0):
        self.params = params
        self.model = model
        self.budget = budget
        dI = params.decision_interval
        self.horizon = max(dI, dI * round(horizon / dI))
        self.arms = list(range(max_wait + 1))
        self.gamma = gamma
        self.policy = make_rollout_policy(rollout, params, random.Random(seed))
        self.name = f"sh_{rollout}"
        self.last_stats = None

    def _evaluate(self, arm: int, s0, arr, u) -> float:
        p, H, dI = self.params, self.horizon, self.params.decision_interval
        s = s0.copy()
        k, cost, disc, waited, switched = 0, 0.0, 1.0, 0, False
        while k < H:
            legal = legal_actions(s, p)
            if not switched:
                if waited >= arm and SWITCH in legal:
                    a = SWITCH
                else:
                    a = KEEP if KEEP in legal else SWITCH
                switched = a == SWITCH
                waited += 1
            else:
                a = self.policy(s, legal)
            cost += disc * simulate(s, a, dI, arr, u, k, p)
            disc *= self.gamma
            k += dI
        return cost

    def act(self, env) -> int:
        p = self.params
        s0 = env.state
        legal0 = legal_actions(s0, p)
        if len(legal0) == 1:
            return legal0[0]

        S = list(self.arms)
        sums = {a: 0.0 for a in S}
        counts = {a: 0 for a in S}
        rounds = max(1, math.ceil(math.log2(len(S))))
        for _ in range(rounds):
            per_arm = max(1, self.budget // (len(S) * rounds))
            for _ in range(per_arm):
                arr, u = self.model.sample(s0.t, self.horizon)
                for a in S:
                    sums[a] += self._evaluate(a, s0, arr, u)
                    counts[a] += 1
            S.sort(key=lambda a: sums[a] / counts[a])  # coût moyen croissant
            S = S[:max(1, math.ceil(len(S) / 2))]
            if len(S) == 1:
                break
        best = S[0]
        self.last_stats = {a: (counts[a], -sums[a] / counts[a]) for a in self.arms}
        return SWITCH if best == 0 else KEEP
