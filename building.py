from dataclasses import dataclass
from classes import TEAM_COLORS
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
from animation import LinearAnimation
from unit import Unit, SwordUnit


@dataclass
class BuildingStats:
    health: int = 7
    level: int = 1
    income: int = 2

    def levelUp(self):
        self.health += 1
        self.level += 1
        self.income += 1


class BuildingChoiceButton(Button):
    def __init__(self, unit: Unit, **kwargs):
        self.backgound = Oval(Vec(0, 0), 60, 60, color="purple")
        unit.anchor = Anchor(0.5, Vec(-50, 0))
        self.unit = unit
        super().__init__([self.backgound, self.unit], **kwargs)

    def callSignalRelease(self, x, y):
        assert isinstance(self.parent, DrawObject), (
            "BuildingChoiceButton's parent is not DrawObject"
        )
        self.parent.callSignalAny("summon", unit=self.unit)


class BuildingMenu(DrawObject):
    def __init__(
        self,
        unitsAvailable: list[Unit],
        anchor: Anchor = Anchor(),
        name="DrawObject",
        hidden: bool = False,
        parent: "DrawObject | None" = None,
    ):
        self.background = Polygon(
            [Vec(0, 0), Vec(3200, 0), Vec(3200, 100), Vec(0, 100)], Anchor(), color="black"
        )
        self.buttons: list[DrawObject | Shape] = []
        for i in range(len(unitsAvailable)):
            self.buttons.append(
                BuildingChoiceButton(
                    unitsAvailable[i], anchor=Anchor(1, Vec(100 * (i + 1), 50))
                )
            )
        super().__init__([self.background] + self.buttons, anchor, name, hidden, parent)
        self.setZLayer(6)

    def callSignalAny(self, signalName: str, **kwargs):
        match signalName:
            case "summon":
                assert isinstance(self.parent, DrawObject), (
                    "Parent of BuildingMenu is not DrawObject"
                )
                assert "unit" in kwargs, "Summon without unit defined"
                self.parent.callSignalAny("summon", unit=kwargs["unit"])
            case _:
                assert False, "Unknown signal"


def showMenu(menu: BuildingMenu):
    menu.anchor.center -= Vec(0, 100)
    LinearAnimation(menu, getTime(), getTime() + 0.3, Vec(0, 100))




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
        borderWidth: float = 2,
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

class Building(DrawObject):
    BUILDING_ZLAYER = 2

    def __init__(
        self,
        team,
        buildingType="building",
        stats=BuildingStats(),
        anchor: Anchor | None = None,
    ):
        self.team = team
        self.stats = stats
        self.buildingType = buildingType
        self.healthBar = BuildingHealthBar(
            team, stats.health, 70, 10, anchor=Anchor(1, Vec(60, -40))
        )
        self.sprite = Image(self.getUrl())
        super().__init__([self.sprite, self.healthBar], anchor=anchor)
        self.setZLayer(self.BUILDING_ZLAYER)

    def getMenu(self):
        return BuildingMenu([SwordUnit()])

    def getUrl(self):
        return f"assests/{self.buildingType}_{self.team}_{self.stats.level}.png"

    def changeTeam(self, team):
        self.healthBar.changeTeam(team)
        self.team = team
        self.sprite.url = self.getUrl()

    def takeDamage(self, damage, team):
        if self.healthBar.takeDamage(damage, team):
            self.changeTeam(team)
