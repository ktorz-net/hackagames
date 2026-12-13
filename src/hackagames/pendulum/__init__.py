#!env python3
"""
HackaGames - Game - Pendulum (un joueur, état et action continus)
"""
import hacka as hk
from . import engine, firstBot, refBot, shell


class Game(hk.AbsGame):

    # Constructor :
    def __init__(self, horizon=200, seed=None):
        self.engine = engine.EnginePendulum(horizon, seed)
        self.score = 0.0
        self.reward = 0.0

    # Game interface :
    def initialize(self):
        # Nouvelle partie. Retourne la configuration, donnée à wakeUp : [horizon], [couple max]
        self.engine.initialize()
        self.score = 0.0
        self.reward = 0.0
        return hk.DataTree("Pendulum", [self.engine.horizon], [self.engine.MAX_TORQUE])

    def playerHand(self, iPlayer):
        # Ce que le joueur perçoit : [numéro du pas], [angle, vitesse, dernier gain, score]
        s = self.engine.stateDico()
        return hk.DataTree("Pendulum", [s["T"]], [s["theta"], s["speed"], self.reward, self.score])

    def applyAction(self, iPlayer, actionTree):
        # L'action est un arbre dont la première valeur est le couple (rien : couple nul).
        torque = actionTree.value(1) if actionTree.numberOfValues() > 0 else 0.0
        self.reward = self.engine.step(torque)
        self.score += self.reward
        return True

    def isEnded(self):
        return self.engine.isEnded()

    def playerScore(self, iPlayer):
        return self.score


class GameMaster(hk.SequentialGameMaster):
    def __init__(self, horizon=200, seed=None):
        super().__init__(Game(horizon, seed), 1)
        self.horizon = horizon


def command():
    from hacka.command import Command, Option

    cmd = Command("play",
        [
            Option("number", "n", 1, "number of games"),
            Option("seed", "s", 0, "random seed (0: no seed)"),
            Option("watch", "w", False, "watch the reference bot play instead of playing")
        ],
        "Play to hackagames pendulum (No argument)")

    # Process the command line :
    cmd.process()
    if not cmd.ready():
        print(cmd.help())
        return False
    return cmd


def play():
    # Process the command line :
    cmd = command()
    if not cmd:
        exit()

    # Start the player :
    seed = cmd.option("seed") if cmd.option("seed") != 0 else None
    gameMaster = GameMaster(200, seed)
    player = shell.PlayerShell(refBot.Bot() if cmd.option("watch") else None)
    gameMaster.launchLocal([player], cmd.option("number"), maxTurn=gameMaster.horizon + 1)
