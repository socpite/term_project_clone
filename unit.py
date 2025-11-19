from dataclasses import dataclass
from classes import Image, Anchor

@dataclass
class UnitStats:
    health: int = 10
    attack: int = 1
    defence: int = 0
    rebound: int = 0
    cost: int = 3
    dex: int = 1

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
        return f"assests/{self.unitType}_{self.team}_{self.direction}.png", 
    
    def setDirection(self, direction: int):
        self.direction = direction
        self.url = self.getSprite()

