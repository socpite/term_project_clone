from classes import (
    Anchor,
    Polygon,
    Button,
    DrawObject,
    Vec,
    getTime,
    Oval,
    RGB,
    Image,
    Shape,
)
from animation import LinearAnimation
from unit import (
    Unit,
    SwordUnit,
    ManUnit,
    FaisalUnit,
    Archer,
    CamelRider,
    Engineer,
    RoadMachine,
    Catapult,
)
from typing import Literal
from building import Building, Tower, Mine, Farm, Lumberhut
from hud import SummonMenu

ROAD_COST = 5

TECH_TO_UNIT = {
    "Swords": SwordUnit,
    "Faisal": FaisalUnit,
    "Archery": Archer,
    "Camel Riding": CamelRider,
    "Engineer": Engineer,
    "Road Machine": RoadMachine,
    "Siege": Catapult,
}


class Road(Image):
    def __init__(self, team=-1, **kwargs):
        self.team = team
        super().__init__(self.getUrl(), zLayer=2, **kwargs)

    def getUrl(self):
        if self.team == -1:
            return "assests/road_neutral.png"
        else:
            return f"assests/road_{self.team}.png"

    def setTeam(self, team: int):
        self.team = team
        self.url = self.getUrl()


class TileShape(Polygon):
    def __init__(self, vec: Vec, anchor: Anchor):
        super().__init__(
            [vec, Vec(vec.x * 2, 0), Vec(vec.x, -vec.y), Vec(0, 0)],
            color="green",
            borderColor="black",
            borderWidth=0.5,
            anchor=anchor,
        )


class TileButton(Button):
    def __init__(self, vec, anchor: Anchor):
        super().__init__([TileShape(vec, Anchor())], anchor)

    def callSignalRelease(self, x, y):
        assert isinstance(self.parent, Tile)
        self.parent.onClick(x, y)


class TileHopAnimation(LinearAnimation):
    def transfunc(self, x):
        return 2 / (-(x**0.3) - 1) + 2


def playHopAnimation(tile: DrawObject, dist: float = 5.0):
    TileHopAnimation(tile, getTime(), endTime=getTime() + 0.1, direction=Vec(0, dist))
    TileHopAnimation(
        tile, getTime() + 0.1, endTime=getTime() + 0.2, direction=Vec(0, -dist)
    )


class OvalIndicator(Oval):
    def __init__(
        self,
        vec: Vec,
        anchor: Anchor,
        color: RGB | str = "purple",
        thickness: float = 3,
        hidden: bool = False,
        zLayer=7,
    ):
        super().__init__(
            Vec(0, 0),
            vec.x,
            vec.y,
            anchor,
            None,
            color,
            thickness,
            hidden,
            zLayer=zLayer,
        )
        self.anchor.opacity = 0.7


type AllTerrain = Literal["mountain", "grass"]


class Terrain(Image):
    def __init__(self, anchor: Anchor, id: AllTerrain = "grass", zLayer=1):
        self.id = id
        super().__init__(
            "assests/" + id + ".png", zLayer=zLayer, anchor=anchor, name=id
        )

    def changeId(self, id: AllTerrain):
        self.id = id
        if self.id == "mountain":
            self.zLayer = 3
        self.url = "assests/" + id + ".png"


class Tile(DrawObject):
    def __init__(
        self,
        vec: Vec,
        i: int,
        j: int,
        anchor: Anchor,
        terrainType: AllTerrain = "grass",
    ):
        self.i = i
        self.j = j
        self.vec = vec
        self.indicatorCircleLarge = OvalIndicator(
            self.vec, anchor=Anchor(center=Vec(self.vec.x, 0)), hidden=True
        )
        self.indicatorCircleSmall = OvalIndicator(
            self.vec, anchor=Anchor(0.3, center=Vec(self.vec.x, 0)), hidden=True
        )
        self.terrain = Terrain(self.getNormalizeAnchor(), terrainType)
        self.road = Road(hidden=True, anchor=self.getNormalizeAnchor())
        self.building = Tower(anchor=self.getNormalizeAnchor())
        self.building.hidden = True
        super().__init__(
            [
                TileButton(vec, Anchor()),
                self.terrain,
                self.road,
                self.building,
                self.indicatorCircleSmall,
                self.indicatorCircleLarge,
            ],
            anchor,
        )
        self.unit: None | Unit = None

    def getNormalizeAnchor(self):
        return Anchor(0.5, Vec(self.vec.x, -self.vec.y) * -1.5)

    def setTerrain(self, terrainType: AllTerrain):
        self.terrain.changeId(terrainType)

    def showIndicator(self, color: str = "blue"):
        self.indicatorCircleLarge.borderColor = color
        self.indicatorCircleSmall.borderColor = color
        self.indicatorCircleLarge.hidden = False
        self.indicatorCircleSmall.hidden = False

    def hideIndicator(self):
        self.indicatorCircleLarge.hidden = True
        self.indicatorCircleSmall.hidden = True

    def setUnit(self, unit: Unit):
        unit.anchor.center = self.getNormalizeAnchor().center
        assert self.unit == None, "setUnit on an occupied Tile"
        self.unit = unit
        self.objects.append(self.unit)

    def removeUnit(self):
        assert self.unit != None, "removeUnit on empty Tile"
        self.objects.pop()
        self.unit = None

    def transferUnit(self, other: "Tile"):
        assert self.unit != None, "Transfering tile is empty"
        assert other.unit == None, "Transfering to an occupied tile"
        other.setUnit(self.unit)
        vec2 = Vec(self.vec.x, -self.vec.y)
        movement = self.vec * (other.i - self.i) - vec2 * (other.j - self.j)
        self.unit.anchor.center += movement
        LinearAnimation(self.unit, getTime(), getTime() + 0.25, movement * (-1))
        self.unit.changeDirection(movement * (-1))
        self.removeUnit()

    def onClick(self, x, y):
        playHopAnimation(self)
        assert isinstance(self.parent, DrawObject)
        self.parent.callSignalAny("onClick", tile=self, x=x, y=y)

    def canBuildRoad(self):
        if self.terrain.id == "mountain":
            return False
        if not self.building.hidden and self.building.buildingType == "farm":
            return False
        if not self.road.hidden:
            return False
        return True

    def getUnitOptions(self, availableTechs: list[str]):
        assert isinstance(self.unit, Unit)
        objects = []
        if self.building.hidden:
            if self.terrain.id == "mountain" and "Mining" in availableTechs:
                objects.append(Mine())
            if (
                self.terrain.id == "grass"
                and "Farming" in availableTechs
                and self.road.hidden
            ):
                objects.append(Farm())
            if self.terrain.id == "grass" and "Lumber" in availableTechs:
                objects.append(Lumberhut())
            if self.terrain.id == "grass" and "Tower" in availableTechs:
                objects.append(Tower())
        objects = [(x, x.stats.cost) for x in objects]
        if "Roads" in availableTechs and (
            self.canBuildRoad() or self.unit.unitType == "road_machine"
        ):
            objects.append((Road(), ROAD_COST))
        for obj in objects:
            obj[0].anchor = Anchor(0.7, Vec(-70, 0))
        print(self.unit.unitType)
        if self.unit.unitType == "engineer":
            for i, obj in enumerate(objects):
                objects[i] = (obj[0], obj[1] - 1)
        return objects

    def getBuildingOptions(self, availableTechs: list[str]):
        unitList: list[Unit] = [ManUnit()]
        for tech in availableTechs:
            if tech in TECH_TO_UNIT:
                unitList.append(TECH_TO_UNIT[tech]())
        for unit in unitList:
            unit.anchor = Anchor(0.5, Vec(-50, 0))
        return [(x, x.stats.cost) for x in unitList]

    def getMenu(self, availableTechs: list[str]):
        allOptions = []
        if self.unit != None:
            allOptions += self.getUnitOptions(availableTechs)
        else:
            allOptions += self.getBuildingOptions(availableTechs)
        return SummonMenu(allOptions)
