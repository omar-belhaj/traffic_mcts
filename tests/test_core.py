"""Tests de cohérence du simulateur et des contrôleurs.  Lancer : python -m pytest -q"""
import numpy as np
import pytest

from trafficmcts import KEEP, SWITCH, Params, TrafficEnv, TrafficState, get_scenario, legal_actions, run_episode, simulate
from trafficmcts.controllers import make_controller
from trafficmcts.dp import DPSolver


def test_conservation_of_vehicles():
    p = Params()
    env = TrafficEnv(p, get_scenario("asymmetric"), seed=3, duration=600, warmup=0)
    ctrl = make_controller("greedy", p, get_scenario("asymmetric"), 3)
    while not env.done:
        env.step(ctrl.act(env))
    arrived = sum(sum(row) for row in env._arr[:600])
    departed = env.tracker.n_departed
    assert arrived == departed + sum(env.state.q)


def test_no_departure_during_transition():
    p = Params()
    s = TrafficState([5, 5, 5, 5], phase=0, tip=20)
    arr = [[0] * 4] * 10
    u = [[0.0] * 4] * 10  # u=0 : tout véhicule au vert partirait
    simulate(s, SWITCH, p.yellow, arr, u, 0, p)  # les 4 secondes de jaune
    assert s.q == [5, 5, 5, 5]
    assert s.phase == 1 and s.tip == 0
    simulate(s, KEEP, 1, arr, u, 0, p)
    assert s.q == [5, 5, 4, 4]  # c'est maintenant Est-Ouest qui passe


def test_min_green_enforced():
    p = Params()
    s = TrafficState([0] * 4, phase=0, tip=p.min_green - 1)
    assert legal_actions(s, p) == (KEEP,)
    s.tip = p.min_green
    assert legal_actions(s, p) == (KEEP, SWITCH)


def test_common_random_numbers():
    p = Params()
    a = TrafficEnv(p, get_scenario("peak"), seed=7)
    b = TrafficEnv(p, get_scenario("peak"), seed=7)
    assert a._arr == b._arr and a._u == b._u


def test_planner_does_not_touch_world():
    p, sc = Params(), get_scenario("balanced")
    env = TrafficEnv(p, sc, seed=1, duration=300, warmup=0)
    for _ in range(4):
        env.step(KEEP)
    before = (list(env.state.q), env.state.phase, env.state.tip, env.state.t)
    ctrl = make_controller("uct_greedy", p, sc, 1, budget=30)
    ctrl.act(env)
    assert before == (list(env.state.q), env.state.phase, env.state.tip, env.state.t)


def test_dp_kernels_are_stochastic():
    sol = DPSolver(Params.reduced(), get_scenario("balanced"), q_max=30)
    for lane in sol.K:
        for M in lane.values():
            assert np.allclose(M.sum(axis=1), 1.0)


@pytest.mark.parametrize("name", ["fixed", "random", "greedy", "uct_random", "uct_greedy",
                                  "uct_greedy_rave", "sh", "nrpa", "nrpa_oracle"])
def test_controllers_run(name):
    m = run_episode(name, Params(), get_scenario("balanced"), seed=0, duration=300, warmup=60, budget=20)
    assert m["avg_wait"] >= 0 and m["n_arrived"] > 0


def test_dp_controller_runs():
    m = run_episode("dp", Params.reduced(), get_scenario("asymmetric"), seed=0, duration=300, warmup=60)
    assert m["avg_wait"] >= 0
