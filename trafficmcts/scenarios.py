"""Scénarios de demande : taux d'arrivée (véhicules/seconde/voie) en fonction du temps.

Un scénario donne un taux par *phase* ; chaque voie de la phase reçoit ce taux.
Il fonctionne donc aussi bien pour le modèle à 4 voies que pour le modèle réduit à 2 voies.
"""
from __future__ import annotations

import numpy as np

from .core import Params


class Scenario:
    def __init__(self, name: str, rate_fn, stationary: bool, description: str = ""):
        self.name = name
        self.rate_fn = rate_fn  # t (np.ndarray) -> (taux_phase0, taux_phase1), chacun scalaire ou tableau
        self.stationary = stationary
        self.description = description

    def phase_rates(self, t: float) -> tuple:
        r0, r1 = self.rate_fn(np.asarray(float(t)))
        return float(r0), float(r1)

    def rates_matrix(self, params: Params, t0: int, T: int) -> np.ndarray:
        """Matrice (T, n_voies) des taux d'arrivée pour les secondes t0 .. t0+T-1."""
        t = np.arange(t0, t0 + T, dtype=float)
        r0, r1 = self.rate_fn(t)
        r0 = np.broadcast_to(np.asarray(r0, dtype=float), t.shape)
        r1 = np.broadcast_to(np.asarray(r1, dtype=float), t.shape)
        out = np.empty((T, params.n_lanes))
        for lane in params.phases[0]:
            out[:, lane] = r0
        for lane in params.phases[1]:
            out[:, lane] = r1
        return out

    def scaled(self, factor: float) -> "Scenario":
        """Même scénario avec une demande multipliée (utile pour tester un modèle mal calibré)."""
        fn = self.rate_fn
        return Scenario(f"{self.name}x{factor:.2f}", lambda t: tuple(np.asarray(r) * factor for r in fn(t)),
                        self.stationary, self.description)


def constant(r0: float, r1: float, name: str = "custom") -> Scenario:
    return Scenario(name, lambda t: (r0, r1), True, f"Demande constante {r0:.3f} / {r1:.3f} véh/s/voie")


def peak(base=(0.08, 0.08), top=(0.22, 0.20), center=900.0, width=300.0, name="peak") -> Scenario:
    """Heure de pointe : la demande monte puis redescend (profil gaussien)."""
    def fn(t):
        w = np.exp(-0.5 * ((t - center) / width) ** 2)
        return base[0] + (top[0] - base[0]) * w, base[1] + (top[1] - base[1]) * w
    return Scenario(name, fn, False, "Pointe centrée sur t=900 s")


SCENARIOS = {
    "balanced": Scenario("balanced", lambda t: (0.15, 0.15), True,
                         "Équilibré : 540 véh/h/voie dans toutes les directions"),
    "asymmetric": Scenario("asymmetric", lambda t: (0.25, 0.08), True,
                           "Asymétrique : Nord-Sud 900 véh/h/voie, Est-Ouest 290 véh/h/voie"),
    "peak": peak(),
}


def get_scenario(name: str) -> Scenario:
    if name not in SCENARIOS:
        raise KeyError(f"Scénario inconnu : {name}. Disponibles : {list(SCENARIOS)}")
    return SCENARIOS[name]
