"""
HackaGames - Game - Pendulum : le moteur (la physique, sans rien d'autre).

Un pendule, fixé par une extrémité, doit être redressé puis maintenu en haut (angle 0)
avec un couple trop faible pour le monter directement : il faut d'abord le balancer.

    état    : angle theta (rad, 0 = en haut) et vitesse angulaire speed (rad/s)  -> continu
    action  : le couple torque, un nombre entre -2 et 2                          -> continu
    gain    : - (theta² + 0.1 speed² + 0.001 torque²) à chaque pas, 200 pas par partie
"""
import math, random


def angle(x):
    """Ramène un angle dans [-pi, pi)."""
    return (x + math.pi) % (2 * math.pi) - math.pi


class EnginePendulum():

    G, M, L, DT = 10.0, 1.0, 1.0, 0.05       # gravité, masse, longueur, durée d'un pas (s)
    MAX_SPEED, MAX_TORQUE = 8.0, 2.0

    def __init__(self, horizon=200, seed=None):
        self.horizon = horizon
        self.rng = random.Random(seed)       # un hasard à lui : pas de random.setstate à faire
        self.initialize()

    def initialize(self, theta=None, speed=None):
        """Nouvelle partie. Sans argument : angle et vitesse tirés au hasard."""
        if theta is None:
            theta = self.rng.uniform(-math.pi, math.pi)
        if speed is None:
            speed = self.rng.uniform(-1.0, 1.0)
        self.state = {"T": 0, "theta": angle(theta), "speed": speed}

    def stateDico(self):
        return self.state

    def turn(self):
        return self.state["T"]

    def isEnded(self):
        return self.state["T"] >= self.horizon

    def step(self, torque):
        """Applique le couple pendant un pas. Retourne le gain de ce pas (négatif ou nul)."""
        u = max(-self.MAX_TORQUE, min(self.MAX_TORQUE, float(torque)))
        th, w = self.state["theta"], self.state["speed"]
        cost = th ** 2 + 0.1 * w ** 2 + 0.001 * u ** 2          # calculé sur l'état AVANT le pas
        w += (3 * self.G / (2 * self.L) * math.sin(th) + 3.0 / (self.M * self.L ** 2) * u) * self.DT
        w = max(-self.MAX_SPEED, min(self.MAX_SPEED, w))
        self.state = {"T": self.state["T"] + 1, "theta": angle(th + w * self.DT), "speed": w}
        return -cost
