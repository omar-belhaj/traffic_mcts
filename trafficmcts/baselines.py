"""Contrôleurs de référence : feu fixe (Webster), aléatoire, glouton."""
from __future__ import annotations

import random

import numpy as np

from .core import KEEP, SWITCH, Params
from .model import greedy_action
from .scenarios import Scenario


def webster_greens(params: Params, scenario: Scenario, duration: int = 1800) -> tuple:
    """Durées de vert d'un plan fixe calculé par la formule de Webster (sur la demande moyenne).

    C0 = (1.5 L + 5) / (1 - Y), avec L = temps perdu par cycle et Y = somme des taux critiques.
    Le vert effectif est réparti proportionnellement aux taux critiques.
    """
    rates = scenario.rates_matrix(params, 0, duration).mean(axis=0)
    y = [max(rates[list(lanes)]) / params.sat_flow for lanes in params.phases]
    Y = sum(y)
    L = 2 * params.yellow
    C = 120.0 if Y >= 0.95 else float(np.clip((1.5 * L + 5) / (1 - Y), 30, 120))
    g_total = C - L
    greens = []
    for yi in y:
        g = g_total * yi / Y
        g = max(params.min_green, params.decision_interval * round(g / params.decision_interval))
        greens.append(int(g))
    return tuple(greens)


class FixedTimeController:
    """Plan fixe : chaque phase reste au vert un temps prédéfini, quel que soit le trafic."""

    def __init__(self, params: Params, greens=(30, 30)):
        self.params = params
        self.greens = tuple(greens)
        self.name = f"fixed{self.greens}"

    def act(self, env) -> int:
        legal = env.legal_actions()
        if len(legal) == 1:
            return legal[0]
        return SWITCH if env.state.tip >= self.greens[env.state.phase] else KEEP


class RandomController:
    """Garde ou change au hasard (en respectant le vert minimum) : plancher de performance."""

    name = "random"

    def __init__(self, params: Params, seed: int = 0):
        self.prng = random.Random(seed)

    def act(self, env) -> int:
        legal = env.legal_actions()
        return legal[0] if len(legal) == 1 else self.prng.choice(legal)


class GreedyController:
    """File la plus longue : donne le vert à la phase la plus chargée (dès que le vert minimum est passé)."""

    name = "greedy"

    def __init__(self, params: Params, threshold: float = 0.0):
        self.params = params
        self.threshold = threshold

    def act(self, env) -> int:
        return greedy_action(env.state, self.params, env.legal_actions(), self.threshold)
