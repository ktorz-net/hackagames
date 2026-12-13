#!env python3
"""
First Bot for Pendulum : un couple tiré au hasard à chaque pas.
"""
import random, hacka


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
        return hacka.DataTree("torque", [], [random.uniform(-self._maxTorque, self._maxTorque)])

    def sleep(self, result):
        pass
