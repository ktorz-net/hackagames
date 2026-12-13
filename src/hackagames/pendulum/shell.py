"""
HackaGame player interface : jouer au pendule dans le terminal.

Le pendule est dessiné avec les demi-blocs de bi421.d6.shell (deux pixels par caractère).
Avec un `bot`, le joueur regarde ce bot jouer au lieu de saisir le couple.
"""
import os, math, time
import hacka as hk
from ..bi421 import d6

def image(theta, size=21):
    img = [[0] * size for _ in range(size)]
    c = size // 2
    r = c - 3
    x1, y1 = round(c + r * math.sin(theta)), round(c - r * math.cos(theta))
    line(img, c, c, x1, y1)
    for j in range(-1, 2):                      # la masse au bout : un carré 3x3
        for i in range(-1, 2):
            put(img, x1 + i, y1 + j)
    put(img, c, 0)                              # un repère en haut : c'est là qu'il faut l'amener
    return img


def put(img, x, y):
    if 0 <= y < len(img) and 0 <= x < len(img[0]):
        img[y][x] = 1


def line(img, x0, y0, x1, y1):
    """Droite de Bresenham."""
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        put(img, x0, y0)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


class PlayerShell(hk.Player):

    def __init__(self, bot=None, delay=0.05):
        super().__init__()
        self._bot = bot
        self._delay = delay
        self._horizon = 200
        self._maxTorque = 2.0
        self._torque = 0.0

    # Player interface :
    def wakeUp(self, playerId, numberOfPlayers, gameContextTree):
        self._horizon = gameContextTree.digit(1)
        self._maxTorque = gameContextTree.value(1)
        self._torque = 0.0
        if self._bot:
            self._bot.wakeUp(playerId, numberOfPlayers, gameContextTree)
        # Reports:
        print(f'---\nWake-up pendulum')

    def perceive(self, gameState):
        step = gameState.digit(1)
        theta, speed, reward, score = gameState.values()
        # Reports:
        os.system("clear")
        print(d6.shell(image(theta)))
        print(f"Step: {step}/{self._horizon}\t| Angle: {theta:+.2f} rad\t| Speed: {speed:+.2f} rad/s")
        print(f"Torque: {self._torque:+.2f}\t| Reward: {reward:+.2f}\t| Score: {score:+.1f}")
        if self._bot:
            self._bot.perceive(gameState)

    def decide(self):
        if self._bot:
            time.sleep(self._delay)
            action = self._bot.decide()
            self._torque = action.value(1)
            return action
        m = self._maxTorque
        text = input(f"Torque in [-{m}, {m}] (Enter: 0, '-' or '+': maximum, 'q': quit): ").strip()
        if text == 'q':
            exit()
        try:
            self._torque = {'': 0.0, '-': -m, '+': m}.get(text, None)
            if self._torque is None:
                self._torque = float(text)
        except ValueError:
            self._torque = 0.0
        return hk.DataTree("torque", [], [self._torque])

    def sleep(self, result):
        print(f'---\ngame end\nresult: {result:.1f}')
