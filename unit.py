import dataclasses
from dataclasses import dataclass
import math
from classes import Image, Anchor, getTime, Vec, DrawObject, Label
from animation import LinearAnimation

@dataclass
class UnitStats:
    health: int = 10
    attack: int = 1
    defence: int = 0
    rebound: int = 0
    cost: int = 3
    dex: int = 1
    isMelee: bool = False

    def takeDamage(self, damage: int):
        self.health -= max(0, damage - self.defence)

    @staticmethod
    def getStat(unitType: str):
        match unitType:
            case "sword":
                return UnitStats(15, 5, 2, 5, 5, 1, True)
            case _:
                assert False, "Unknown unit"
    

class Unit(DrawObject):
    DEFAULT_Z_LAYER = 3
    def __init__(self, 
        unitType = "sword",
        stats: UnitStats | None = None,
        anchor: Anchor = Anchor(),
        zLayer: int = DEFAULT_Z_LAYER,
        team: int = 0,
        direction: int = 1,
    ):
        self.sprite = Image(f"assests/{unitType}_{team}_{direction}.png", anchor = anchor, zLayer=zLayer)
        self.name = unitType
        self.unitType = unitType
        self.team = team
        self.direction = direction
        self.stats = stats if stats != None else UnitStats.getStat(unitType)
        self.healthText = Label(str(self.stats.health), color = "black", size = 20, anchor = Anchor(1, Vec(135, -25)))
        super().__init__([self.sprite, self.healthText])
        self.setZLayer(zLayer)
        self.healthText.zLayer = 10

    def getUrl(self):
        return f"assests/{self.unitType}_{self.team}_{self.direction}.png"  
    
    def setDirection(self, direction: int):
        self.direction = direction

    def takeDamage(self, damage: int):
        self.stats.takeDamage(damage)

    def draw(self, anchor = Anchor(), isRoot = False):
        self.sprite.url = self.getUrl()
        self.healthText.text = str(self.stats.health)
        return super().draw(anchor, isRoot)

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

    def isDead(self) -> bool:
        return self.stats.health <= 0

    def attackAnimation(self, direction: Vec, duration = 0.1):
        self.changeDirection(direction)
        LinearAnimation(self, getTime(), getTime() + duration, direction)
        LinearAnimation(self, getTime() + duration, getTime() + duration*2, direction*-1)
        return duration * 2

