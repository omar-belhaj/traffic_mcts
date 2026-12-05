"""Modèle interne des planificateurs et politiques de rollout.

Le planificateur ne voit pas le futur réel : il échantillonne des futurs possibles
avec SON modèle de demande (éventuellement faux, via `demand_error`).
"""
from __future__ import annotations

import random

import numpy as np

from .core import KEEP, SWITCH, Params, TrafficState, legal_actions, phase_loads, simulate
from .scenarios import Scenario


class PlannerModel:
    def __init__(self, params: Params, scenario: Scenario, demand_error: float = 0.0, seed: int = 0):
        self.params = params
        self.scenario = scenario
        self.scale = 1.0 + demand_error
        self.rng = np.random.default_rng(seed)
        self._cache_key = None
        self._cache_rates = None

    def _rates(self, t0: int, H: int) -> np.ndarray:
        key = (None if self.scenario.stationary else t0, H)
        if key != self._cache_key:
            self._cache_rates = self.scenario.rates_matrix(self.params, t0, H) * self.scale
            self._cache_key = key
        return self._cache_rates

    def sample(self, t0: int, H: int):
        """Un futur possible sur H secondes : (arrivées, tirages de départ), indexés de 0 à H-1."""
        rates = self._rates(t0, H)
        return self.rng.poisson(rates).tolist(), self.rng.random(rates.shape).tolist()


# --- Politiques (utilisées comme contrôleurs de référence ET comme rollouts) -------------

def greedy_action(s: TrafficState, p: Params, legal, threshold: float = 0.0) -> int:
    """File la plus longue : passer au vert la phase qui a le plus de véhicules en attente."""
    if len(legal) == 1:
        return legal[0]
    g, r = phase_loads(s, p)
    return SWITCH if r > g + threshold else KEEP


def make_rollout_policy(name: str, p: Params, prng: random.Random):
    """Retourne une fonction (état, actions_légales) -> action."""
    if name == "random":
        def pol(s, legal):
            return legal[0] if len(legal) == 1 else (KEEP if prng.random() < 0.5 else SWITCH)
    elif name == "greedy":
        def pol(s, legal):
            return greedy_action(s, p, legal)
    elif name == "fixed":
        green = 30
        def pol(s, legal):
            if len(legal) == 1:
                return legal[0]
            return SWITCH if s.tip >= green else KEEP
    else:
        raise ValueError(f"Politique de rollout inconnue : {name}")
    return pol


def play_policy(s: TrafficState, k: int, H: int, arr, u, p: Params, policy, gamma: float = 1.0,
                disc: float = 1.0, actions_out: list | None = None) -> tuple:
    """Joue `policy` de la seconde k jusqu'à l'horizon H. Retourne (coût actualisé, disc final)."""
    cost = 0.0
    dI = p.decision_interval
    while k < H:
        legal = legal_actions(s, p)
        a = policy(s, legal)
        if actions_out is not None:
            actions_out.append(a)
        cost += disc * simulate(s, a, dI, arr, u, k, p)
        disc *= gamma
        k += dI
    return cost, disc
