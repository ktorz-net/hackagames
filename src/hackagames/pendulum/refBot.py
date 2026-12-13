#!env python3
"""
Reference Bot for Pendulum : un régulateur écrit à la main, sans apprentissage.

    1. loin du haut : on pompe l'énergie du pendule en poussant dans le sens où il va ;
    2. près du haut  : un correcteur proportionnel-dérivé le rattrape et le maintient.

Sert de point de comparaison pour un agent appris (score moyen d'environ -150).
"""
import math, hacka


class Bot(hacka.Player):

    def __init__(self):
        super().__init__()
        self._maxTorque = 2.0
        self._theta = 0.0
        self._speed = 0.0

    # Player interface :
    def wakeUp(self, playerId, numberOfPlayers, gameContextTree):
        self._maxTorque = gameContextTree.value(1)

    def perceive(self, gameState):
        self._theta = gameState.value(1)
        self._speed = gameState.value(2)

    def decide(self):
        return hacka.DataTree("torque", [], [self.torque(self._theta, self._speed)])

    def sleep(self, result):
        pass

    # Le régulateur :
    def torque(self, theta, speed):
        if abs(theta) < 0.35 and abs(speed) < 3:           # près du haut : rattraper
            u = -(8 * theta + 2 * speed)
        else:                                              # sinon : pomper l'énergie
            energy = speed ** 2 / 6 + 5 * math.cos(theta)  # 5 = pendule droit et immobile
            direction = speed if abs(speed) > 0.01 else -math.sin(theta)
            u = 10 * (5 - energy) * direction
        return max(-self._maxTorque, min(self._maxTorque, u))
