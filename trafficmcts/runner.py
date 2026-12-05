"""Lance un épisode complet et renvoie les métriques."""
from __future__ import annotations

import time

import numpy as np

from .controllers import make_controller
from .core import Params
from .env import TrafficEnv
from .scenarios import Scenario


def run_episode(controller_name: str, params: Params, scenario: Scenario, seed: int,
                duration: int = 1800, warmup: int = 300, record: bool = False, **ctrl_kw) -> dict:
    env = TrafficEnv(params, scenario, seed, duration=duration, warmup=warmup, record=record)
    ctrl = make_controller(controller_name, params, scenario, seed, duration=duration, **ctrl_kw)
    times = []
    while not env.done:
        n_legal = len(env.legal_actions())
        t0 = time.perf_counter()
        a = ctrl.act(env)
        dt = time.perf_counter() - t0
        if n_legal > 1:  # on ne mesure que les vraies décisions (pas les décisions forcées)
            times.append(dt)
        env.step(a)
    m = env.metrics()
    m["decision_ms_mean"] = 1000 * float(np.mean(times)) if times else 0.0
    m["decision_ms_max"] = 1000 * float(np.max(times)) if times else 0.0
    m["n_decisions"] = len(times)
    if record:
        m["history"] = env.tracker.history
    return m
