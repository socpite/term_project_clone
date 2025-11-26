from classes import Anchor, Polygon, Button, DrawObject, Vec, getTime, Oval, RGB, Image
from animation import LinearAnimation
from unit import Unit
from typing import Literal
from building import Building


class TileShape(Polygon):
    def __init__(self, vec: Vec, anchor: Anchor):
        super().__init__(
            [vec, Vec(vec.x * 2, 0), Vec(vec.x, -vec.y), Vec(0, 0)],
            color="yellow",
            borderColor="black",
            borderWidth=1,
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
        color: RGB | str = "blue",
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
        self.anchor.opacity = 0.5


type AllTerrain = Literal["mountain", "grass"]


class Terrain(Image):
    def __init__(
        self, anchor: Anchor, id: AllTerrain = "grass", zLayer=1
    ):
        self.id = id
        super().__init__(
            "assests/" + id + ".png", zLayer=zLayer, anchor=anchor, name=id
        )

    def changeId(self, id: AllTerrain):
        self.id = id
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
        self.building = Building(0, anchor=self.getNormalizeAnchor())
        self.building.hidden = True
        super().__init__(
            [
                TileButton(vec, Anchor()),
                self.terrain,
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

    def showIndicator(self):
        self.indicatorCircleLarge.hidden = False
        self.indicatorCircleSmall.hidden = False

    def hideIndicator(self):
        self.indicatorCircleLarge.hidden = True
        self.indicatorCircleSmall.hidden = True

    def setUnit(self, unit: Unit):
        unit.anchor = self.getNormalizeAnchor()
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
