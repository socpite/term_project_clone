from dataclasses import dataclass
from classes import Image, Button, Oval, Anchor, DrawObject, Vec, Polygon, Shape, getTime
from animation import LinearAnimation
from unit import Unit

@dataclass
class BuildingStats:
    health: int = 3
    level: int = 1

    def levelUp(self):
        self.health += 1
        self.level += 1

class BuildingChoiceButton(Button):
    def __init__(self, unit: Unit = Unit(), **kwargs):
        self.backgound = Oval(Vec(0, 0), 60, 60, color = "purple")
        unit.anchor = Anchor(0.5, Vec(-50, 0))
        self.unit = unit
        super().__init__([self.backgound, self.unit], **kwargs)

    def callSignalRelease(self, x, y):
        assert isinstance(self.parent, DrawObject), "BuildingChoiceButton's parent is not DrawObject"
        self.parent.callSignalAny("summon", unit = self.unit)


class BuildingMenu(DrawObject):
    def __init__(
        self, 
        unitsAvailable: list[Unit],
        anchor: Anchor = Anchor(), 
        name = "DrawObject",
        hidden: bool = False,
        parent: "DrawObject | None" = None
    ):
        self.background = Polygon([Vec(0, 0), Vec(3200, 0), Vec(3200, 100), Vec(0, 100)], color = "black")
        self.buttons: list[DrawObject | Shape] = []
        for i in range(len(unitsAvailable)):
            self.buttons.append(
                BuildingChoiceButton(
                    unitsAvailable[i], 
                    anchor=Anchor(1, Vec(100 * (i+1), 50))
                )
            )
        super().__init__([self.background] + self.buttons, anchor, name, hidden, parent)
        self.setZLayer(6)

    def callSignalAny(self, signalName: str, **kwargs):
        match signalName:
            case "summon":
                assert isinstance(self.parent, DrawObject), "Parent of BuildingMenu is not DrawObject"
                assert "unit" in kwargs, "Summon without unit defined"
                self.parent.callSignalAny("summon", unit = kwargs["unit"])
            case _:
                assert False, "Unknown signal"

def showMenu(menu: BuildingMenu):
    menu.anchor.center -= Vec(0, 100)
    LinearAnimation(menu, getTime(), getTime() + 0.3, Vec(0, 100))

class Building(Image):
    def __init__(self, team, buildingType = "building", stats = BuildingStats(), anchor = Anchor(), zLayer = 2):
        self.team = team
        self.stats = stats
        self.buildingType = buildingType
        super().__init__(f"assests/{buildingType}_{self.team}_{self.stats.level}.png", zLayer=zLayer, anchor=anchor)

    def getMenu(self):
        return BuildingMenu([Unit(team = self.team, direction=0)])

    def getUrl(self):
        return f"assests/{self.buildingType}_{self.team}_{self.stats.level}.png"

    def _draw(self, anchor = Anchor()):
        self.url = self.getUrl()
        super()._draw(anchor)
