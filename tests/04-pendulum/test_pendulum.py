"""
Tests du jeu Pendulum :  pytest tests/test_pendulum.py
"""
import math
import pytest

from hackagames import pendulum
from hackagames.pendulum import engine, firstBot, refBot, shell


def test_oscillation_autour_du_bas():
    # Sans couple, près du bas, la période doit valoir 2*pi/sqrt(3g/2l) = 1,62 s = 32 pas.
    e = engine.EnginePendulum()
    e.initialize(theta=math.pi - 0.1, speed=0.0)
    for _ in range(32):
        e.step(0.0)
    ecart = engine.angle(e.stateDico()["theta"] - math.pi)      # écart au point bas
    assert ecart == pytest.approx(-0.1, abs=0.01)               # presque revenu au départ


def test_couple():
    e = engine.EnginePendulum()
    e.initialize(theta=0.0, speed=0.0)
    e.step(2.0)
    assert e.stateDico()["speed"] == pytest.approx(0.3)         # 3 * 2 * 0.05
    e.initialize(theta=0.0, speed=0.0)
    e.step(100.0)                                               # couple limité à 2
    assert e.stateDico()["speed"] == pytest.approx(0.3)


def test_partie_complete_avec_le_bot_aleatoire():
    master = pendulum.GameMaster(200, seed=1)
    results = master.launchLocal([firstBot.Bot()], 2, maxTurn=201)
    assert len(results[0]) == 2
    assert all(-3500 < score < 0 for score in results[0])


def test_le_bot_de_reference_redresse_le_pendule():
    master = pendulum.GameMaster(200, seed=3)
    results = master.launchLocal([refBot.Bot()], 5, maxTurn=201)
    assert sum(results[0]) / 5 > -250                           # environ -150 en moyenne


def test_dessin():
    assert "█" in shell.d6.shell(shell.image(0.7))
