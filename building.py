from dataclasses import dataclass
from classes import TEAM_COLORS
from abc import ABC, abstractmethod
from classes import (
    Image,
    Button,
    Oval,
    Anchor,
    DrawObject,
    Vec,
    Polygon,
    Shape,
    getTime,
)


@dataclass
class BuildingStats:
    health: int = 7
    level: int = 1
    income: int = 2
    cost: int = 10

    def levelUp(self):
        self.health += 1
        self.level += 1
        self.income += 1


class BuildingHealthBarBlock(Polygon):
    def __init__(
        self,
        team: int,
        width: float,
        height: float,
        borderWidth: float,
        anchor: Anchor,
    ):
        self.team = team
        super().__init__(
            [Vec(0, 0), Vec(width, 0), Vec(width, height), Vec(0, height)],
            color=TEAM_COLORS[team],
            borderWidth=borderWidth,
            anchor=anchor,
        )

    def changeTeam(self, team: int):
        self.team = team
        self.color = TEAM_COLORS[team]


class BuildingHealthBar(DrawObject):
    def __init__(
        self,
        team: int,
        count: int,
        width: float,
        height: float,
        anchor: Anchor,
        borderWidth: float = 1,
    ):
        self.blocks: list[BuildingHealthBarBlock] = [
            BuildingHealthBarBlock(
                team,
                width / count,
                height,
                borderWidth,
                anchor=Anchor(1, Vec(width / count * i, 0)),
            )
            for i in range(count)
        ]
        super().__init__(self.blocks, anchor)

    def changeTeam(self, team: int):
        for obj in self.blocks:
            assert isinstance(obj, BuildingHealthBarBlock)
            obj.changeTeam(team)

    def takeDamage(self, damage: int, team: int) -> bool:
        for block in self.blocks:
            if damage == 0:
                break
            if block.team != team:
                block.changeTeam(team)
                damage -= 1
        return self.blocks[-1].team == team


class Building(DrawObject, ABC):
    BUILDING_ZLAYER = 4

    def __init__(
        self,
        buildingType="building",
        team: int = 0,
        anchor: Anchor | None = None,
    ):
        self.team = team
        self.stats = self.getDefaultStat()
        self.buildingType = buildingType
        self.healthBar = BuildingHealthBar(
            team, self.stats.health, 70, 10, anchor=Anchor(1, Vec(60, -40))
        )
        self.sprite = Image(self.getUrl())
        super().__init__([self.sprite, self.healthBar], anchor=anchor)
        self.setZLayer(self.BUILDING_ZLAYER)
        self.healthBar.setZLayer(4)

    @abstractmethod
    def getDefaultStat(self) -> BuildingStats:
        pass

    def assign(self, other: "Building"):
        self.buildingType = other.buildingType
        self.stats = other.stats
        self.healthBar = BuildingHealthBar(
            self.team, self.stats.health, 70, 10, anchor=Anchor(1, Vec(60, -40))
        )
        self.popType(BuildingHealthBar)
        self.addObj(self.healthBar)
        self.changeTeam(other.team)
        self.setZLayer(self.BUILDING_ZLAYER)
        self.healthBar.setZLayer(4)
        self.hidden = False

    def getUrl(self):
        return f"assests/{self.buildingType}_{self.team}_{self.stats.level}.png"

    def changeTeam(self, team):
        self.healthBar.changeTeam(team)
        self.team = team
        self.sprite.url = self.getUrl()

    def takeDamage(self, damage, team):
        if self.healthBar.takeDamage(damage, team):
            self.changeTeam(team)


class Tower(Building):
    def __init__(self, **kwargs):
        super().__init__("building", **kwargs)

    def getDefaultStat(self):
        return BuildingStats(20, 1, 5, 30)


class Mine(Building):
    def __init__(self, **kwargs):
        super().__init__("mine", **kwargs)

    def getDefaultStat(self):
        return BuildingStats(10, 1, 5, 15)


class Farm(Building):
    def __init__(self, **kwargs):
        super().__init__("farm", **kwargs)

    def getDefaultStat(self):
        return BuildingStats(5, 1, 1, 5)


class Lumberhut(Building):
    def __init__(self, **kwargs):
        super().__init__("lumberhut", **kwargs)

    def getDefaultStat(self):
        return BuildingStats(7, 1, 3, 8)
