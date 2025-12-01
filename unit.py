import dataclasses
from cmu_graphics import Sound
from dataclasses import dataclass
import math
from classes import Image, Anchor, getTime, Vec, DrawObject, Label
from animation import LinearAnimation, destroyAnimation
from abc import ABC, abstractmethod


@dataclass
class UnitStats:
    health: int = 10
    attack: int = 1
    defence: int = 0
    rebound: int = 0
    cost: int = 3
    dex: int = 1
    turnCount: int = 2
    attackRange: int = 1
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


class Unit(DrawObject, ABC):
    DEFAULT_Z_LAYER = 3

    def __init__(
        self,
        unitType: str,
        anchor: Anchor | None = None,
        zLayer: int = DEFAULT_Z_LAYER,
        team: int = 0,
        direction: int = 0,
    ):
        self.sprite = Image(f"assests/{unitType}_{team}_{direction}.png", zLayer=zLayer)
        self.unitType = unitType
        self.team = team
        self.direction = direction
        self.stats: UnitStats = self.defaultStat()
        self.healthText = Label(
            str(self.stats.health),
            color="Red",
            size=30,
            anchor=Anchor(1, Vec(135, -25)),
        )
        super().__init__([self.sprite, self.healthText], name=unitType, anchor=anchor)
        self.setZLayer(zLayer)
        self.healthText.zLayer = 10
        self.turnLeft = 0
        if self.name == "faisal":
            self.sprite.anchor.scale *= 0.2
            self.sprite.anchor.center += Vec(0, 0)

    @abstractmethod
    def defaultStat(self) -> UnitStats:
        pass

    def getUrl(self):
        return f"assests/{self.unitType}_{self.team}_{self.direction}.png"

    def setDirection(self, direction: int):
        self.direction = direction

    def takeDamage(self, damage: int):
        self.stats.takeDamage(damage)

    def draw(self, anchor: Anchor, isRoot=False):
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

    def takeTurn(self):
        assert self.turnLeft >= 1
        self.setTurnLeft(self.turnLeft - 1)

    def setTurnLeft(self, turn: int):
        self.turnLeft = turn
        if self.turnLeft == 0:
            self.sprite.anchor.opacity = 0.6
        else:
            self.sprite.anchor.opacity = 1

    def resetTurnLeft(self):
        self.setTurnLeft(self.stats.turnCount)

    @abstractmethod
    def attackAnimation(self, direction: Vec, duration=0.2):
        pass


def meleeAttack(unit: Unit, direction: Vec, duration=0.1):
    sound = Sound("assests/hit.mp3")
    sound.play()
    LinearAnimation(unit, getTime(), getTime() + duration, direction)
    LinearAnimation(
        unit, getTime() + duration, getTime() + duration * 2, direction * -1
    )


class SwordUnit(Unit):
    def __init__(self, **kwargs):
        super().__init__("sword", **kwargs)

    def defaultStat(self) -> UnitStats:
        return UnitStats(15, 5, 2, 5, 5, 1, 2, 1, True)

    def attackAnimation(self, direction: Vec, duration=0.1):
        meleeAttack(self, direction, duration)


class ManUnit(Unit):
    def __init__(self, **kwargs):
        super().__init__("man", **kwargs)

    def defaultStat(self) -> UnitStats:
        return UnitStats(10, 3, 0, 0, 2, 1, 2, 1, True)

    def attackAnimation(self, direction: Vec, duration=0.1):
        meleeAttack(self, direction, duration)


class FaisalUnit(Unit):
    def __init__(self, **kwargs):
        super().__init__("faisal", **kwargs)

    def defaultStat(self) -> UnitStats:
        return UnitStats(30, 15, 4, 0, 20, 2, 2, 2, True)

    def attackAnimation(self, direction: Vec, duration=0.1):
        meleeAttack(self, direction, duration)


class Archer(Unit):
    def __init__(self, **kwargs):
        super().__init__("archer", **kwargs)

    def defaultStat(self) -> UnitStats:
        return UnitStats(10, 4, 1, 0, 5, 1, 2, 3, False)

    def attackAnimation(self, direction: Vec, duration=0.1):
        self.changeDirection(direction)
        arrow = Image(
            "assests/arrow.png",
            position=Vec(0, 0),
            zLayer=10,
            anchor=Anchor(1, Vec(50, 50), rotation=(direction * (1)).getAngle()),
        )
        LinearAnimation(
            arrow, getTime(), getTime() + duration, direction / self.anchor.scale
        )
        destroyAnimation(arrow, getTime(), getTime() + duration)
        self.addObj(arrow)


class CamelRider(Unit):
    def __init__(self, **kwargs):
        super().__init__("camel_rider", **kwargs)

    def defaultStat(self) -> UnitStats:
        return UnitStats(10, 5, 1, 0, 4, 3, 2, 1, True)

    def attackAnimation(self, direction: Vec, duration=0.1):
        meleeAttack(self, direction, duration)


class Engineer(Unit):
    def __init__(self, **kwargs):
        super().__init__("engineer", **kwargs)

    def defaultStat(self) -> UnitStats:
        return UnitStats(5, 1, 1, 0, 10, 1, 3, 1, True)

    def attackAnimation(self, direction: Vec, duration=0.1):
        meleeAttack(self, direction, duration)


class RoadMachine(Unit):
    def __init__(self, **kwargs):
        super().__init__("road_machine", **kwargs)

    def defaultStat(self) -> UnitStats:
        return UnitStats(15, 1, 1, 0, 10, 1, 2, 1, True)

    def attackAnimation(self, direction: Vec, duration=0.1):
        meleeAttack(self, direction, duration)


class Catapult(Unit):
    def __init__(self, **kwargs):
        super().__init__("catapult", **kwargs)

    def defaultStat(self) -> UnitStats:
        return UnitStats(5, 10, 0, 0, 10, 1, 1, 4, False)

    def attackAnimation(self, direction: Vec, duration=0.3):
        self.changeDirection(direction)
        arrow = Image(
            "assests/catapult_rock.png",
            position=Vec(0, 0),
            zLayer=10,
            anchor=Anchor(1, Vec(50, 50), rotation=(direction * (1)).getAngle()),
        )
        LinearAnimation(
            arrow, getTime(), getTime() + duration, direction / self.anchor.scale
        )
        destroyAnimation(arrow, getTime(), getTime() + duration)
        self.addObj(arrow)
