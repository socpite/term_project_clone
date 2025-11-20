import dataclasses
from dataclasses import dataclass
import math
from classes import Image, Anchor, getTime, Vec
from animation import LinearAnimation

@dataclass
class UnitStats:
    health: int = 10
    attack: int = 1
    defence: int = 0
    rebound: int = 0
    cost: int = 3
    dex: int = 1

    def takeDamage(self, attack):
        return dataclasses.replace(self, health = self.health - max(0, self.defence - attack))
    

class Unit(Image):
    DEFAULT_Z_LAYER = 3
    def __init__(self, 
        unitType = "sword",
        stats = UnitStats(), 
        anchor: Anchor = Anchor(),
        zLayer: int = DEFAULT_Z_LAYER,
        team: int = 0,
        direction: int = 1,
    ):
        super().__init__(f"assests/{unitType}_{team}_{direction}.png", anchor = anchor, zLayer=zLayer)
        self.name = unitType
        self.unitType = unitType
        self.team = team
        self.direction = direction
        self.stats = stats

    def getSprite(self):
        return f"assests/{self.unitType}_{self.team}_{self.direction}.png" 
    
    def setDirection(self, direction: int):
        self.direction = direction
        self.url = self.getSprite()

    def _draw(self, anchor = Anchor()):
        self.url = self.getSprite()
        super()._draw(anchor)

    def changeDirection(self, direction: Vec):
        ang = direction.getAngle()
        if ang < math.pi / 2:
            self.direction = 0
        elif ang < math.pi:
            self.direction = 1
        elif ang < 3 * math.pi / 2:
            self.direction = 2
        else:
            self.direction = 3

    def attackAnimation(self, direction: Vec):
        self.changeDirection(direction)
        LinearAnimation(self, getTime(), getTime() + 0.1, direction)
        LinearAnimation(self, getTime() + 0.1, getTime() + 0.2, direction*-1)

