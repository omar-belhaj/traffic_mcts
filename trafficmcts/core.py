"""Dynamique de base de l'intersection : paramètres, état, actions légales, simulation.

Ce module est partagé par le simulateur « monde réel » (env.py) et par les
planificateurs Monte Carlo (uct.py, nrpa.py, ...). Il n'y a donc qu'une seule
définition des règles du jeu.

Conventions
-----------
- Temps discret, pas de 1 seconde.
- Voies (4 branches) : 0 = Nord, 1 = Sud, 2 = Est, 3 = Ouest.
- Phase 0 = Nord-Sud au vert, phase 1 = Est-Ouest au vert.
- Une décision est prise toutes les `decision_interval` secondes.
- Ordre des événements à chaque seconde :
    1. arrivées (ajoutées aux files) ;
    2. si on est en transition (jaune + rouge intégral) : personne ne passe ;
       sinon, chaque voie au vert laisse partir au plus 1 véhicule
       avec probabilité `sat_flow` ;
    3. le coût de la seconde = nombre total de véhicules en attente.
  La somme des coûts = retard total en véhicules·secondes.
"""
from __future__ import annotations

from dataclasses import dataclass

KEEP, SWITCH = 0, 1
ACTION_NAMES = {KEEP: "garder", SWITCH: "changer"}


@dataclass(frozen=True)
class Params:
    """Paramètres physiques et règles de l'intersection."""

    phases: tuple = ((0, 1), (2, 3))  # voies servies par chaque phase
    sat_flow: float = 0.5  # proba qu'un véhicule parte par seconde de vert (≈1800 véh/h/voie)
    yellow: int = 4  # temps perdu à chaque changement (s), aucun départ
    min_green: int = 10  # vert minimum avant de pouvoir changer (s)
    max_green: int | None = None  # vert maximum (changement forcé), None = pas de limite
    decision_interval: int = 5  # une décision toutes les k secondes

    def __post_init__(self):
        if self.decision_interval <= self.yellow:
            raise ValueError("decision_interval doit être > yellow (une décision ne tombe jamais pendant le jaune)")
        if len(self.phases) != 2:
            raise ValueError("Le modèle suppose exactement 2 phases")

    @property
    def n_lanes(self) -> int:
        return sum(len(p) for p in self.phases)

    @staticmethod
    def reduced(**kw) -> "Params":
        """Modèle réduit : une file agrégée par phase (utilisé pour la programmation dynamique)."""
        return Params(phases=((0,), (1,)), **kw)


class TrafficState:
    """État de l'intersection. `t` est le temps absolu (secondes depuis le début)."""

    __slots__ = ("q", "phase", "tip", "yellow", "t")

    def __init__(self, q, phase=0, tip=0, yellow=0, t=0):
        self.q = list(q)  # longueur de file par voie
        self.phase = phase  # phase courante (0 ou 1)
        self.tip = tip  # secondes de vert écoulées dans la phase courante
        self.yellow = yellow  # secondes de transition restantes (0 = pas en transition)
        self.t = t

    def copy(self) -> "TrafficState":
        return TrafficState(self.q, self.phase, self.tip, self.yellow, self.t)

    def __repr__(self):
        return f"TrafficState(t={self.t}, q={self.q}, phase={self.phase}, tip={self.tip}, yellow={self.yellow})"


def legal_actions(s: TrafficState, p: Params) -> tuple:
    """Actions autorisées au moment d'une décision.

    La légalité ne dépend que du calendrier des phases (pas des files) : elle est
    donc entièrement déterminée par la séquence d'actions passées. C'est ce qui
    rend l'arbre « boucle ouverte » d'UCT et le codage par position de NRPA cohérents.
    """
    if s.yellow > 0 or s.tip < p.min_green:
        return (KEEP,)
    if p.max_green is not None and s.tip >= p.max_green:
        return (SWITCH,)
    return (KEEP, SWITCH)


def simulate(s: TrafficState, action: int, n_sec: int, arr, u, k0: int, p: Params, tracker=None) -> int:
    """Applique `action` puis simule `n_sec` secondes. Modifie `s` en place.

    arr[k][i] : nombre d'arrivées sur la voie i à la seconde d'indice k
    u[k][i]   : tirage uniforme utilisé pour décider d'un départ (départ si u < sat_flow)
    k0        : indice de la première seconde dans arr / u
    Retourne le coût (somme des files sur les n_sec secondes).
    """
    if action == SWITCH and s.yellow == 0:
        if p.yellow > 0:
            s.yellow = p.yellow
        else:  # pas de temps perdu : bascule immédiate
            s.phase = 1 - s.phase
            s.tip = 0

    q = s.q
    n = len(q)
    sat = p.sat_flow
    green = p.phases[s.phase]
    cost = 0
    for k in range(k0, k0 + n_sec):
        a_row = arr[k]
        for i in range(n):
            a = a_row[i]
            if a:
                q[i] += a
                if tracker is not None:
                    tracker.arrive(i, a, s.t)
        if s.yellow > 0:
            s.yellow -= 1
            if s.yellow == 0:
                s.phase = 1 - s.phase
                s.tip = 0
                green = p.phases[s.phase]
        else:
            u_row = u[k]
            for i in green:
                if q[i] > 0 and u_row[i] < sat:
                    q[i] -= 1
                    if tracker is not None:
                        tracker.depart(i, s.t)
            s.tip += 1
        cost += sum(q)
        if tracker is not None:
            tracker.second(s)
        s.t += 1
    return cost


def phase_loads(s: TrafficState, p: Params) -> tuple:
    """(véhicules en attente sur la phase au vert, véhicules en attente sur la phase au rouge)."""
    g = sum(s.q[i] for i in p.phases[s.phase])
    r = sum(s.q[i] for i in p.phases[1 - s.phase])
    return g, r
