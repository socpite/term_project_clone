from classes import Polygon, Vec, Button, DrawObject, Anchor, Oval, getTime, Shape, Image
from typing import Literal 
from animation import LinearAnimation
from cmu_graphics.shape_logic import RGB
from dataclasses import dataclass

class TileShape(Polygon):
    def __init__(self, vec: Vec, anchor: Anchor = Anchor()):
        print(anchor)
        super().__init__(
            [vec, Vec(vec.x * 2, 0), Vec(vec.x, -vec.y), Vec(0, 0)], 
            color="yellow",
            borderColor="black", 
            borderWidth=1, 
            anchor = anchor
        )

class TileButton(Button):
    def __init__(self, vec, anchor: Anchor = Anchor()):
        super().__init__([TileShape(vec)], anchor)

    def callSignalRelease(self):
        assert(isinstance(self.parent, Tile))
        self.parent.onClick()   

class TileHopAnimation(LinearAnimation):
    def transfunc(self, x):
        return 2/(-(x**0.3) - 1) + 2

def playHopAnimation(tile: DrawObject, dist: float = 5.0):
    TileHopAnimation(tile, getTime(), endTime=getTime()+0.1, direction=Vec(0, dist))
    TileHopAnimation(tile, getTime()+0.1, endTime=getTime()+0.2, direction=Vec(0, -dist))


class OvalIndicator(Oval):
    def __init__(self, vec: Vec, color: RGB | str = "lightblue", thickness: float = 3, anchor: Anchor = Anchor(), hidden: bool = False, zLayer = 2):
        super().__init__(Vec(0, 0), vec.x, vec.y, anchor, None, color, thickness, hidden, zLayer=zLayer)

@dataclass
class UnitStats:
    health: int = 10
    attack: int = 1
    defence: int = 0
    rebound: int = 0

class Unit(DrawObject):
    def __init__(self, 
        sprite: Shape | DrawObject = Polygon([Vec(-10, 0), Vec(10, 0), Vec(10, 20), Vec(-10, 20)]), 
        stats = UnitStats(), 
        anchor: Anchor = Anchor(),
        zLayer: int = 3
    ):
        super().__init__([sprite], anchor)
        self.stats = stats
        self.setZLayer(zLayer)

type AllTerrain = Literal["mountain", "grass"]

class Terrain(Image):
    def __init__(self, anchor = Anchor(), id: AllTerrain = "grass", zLayer = 1):
        super().__init__("assests/" + id + ".png", zLayer = zLayer, anchor = anchor, name = id)

    def changeId(self, id: AllTerrain):
        self.url = "assests/" + id + ".png"

class Tile(DrawObject):
    def __init__(self, vec: Vec, i:int, j: int, terrainType: AllTerrain = "grass", anchor: Anchor = Anchor()):
        self.i = i
        self.j = j
        self.vec = vec
        self.indicatorCircleLarge = OvalIndicator(self.vec, anchor=Anchor(center=Vec(self.vec.x, 0)), hidden = True)
        self.indicatorCircleSmall = OvalIndicator(self.vec, anchor=Anchor(0.3, center=Vec(self.vec.x, 0)), hidden = True)
        self.terrain = Terrain(Anchor(0.5, Vec(vec.x, -vec.y) * -1.5), terrainType)
        super().__init__([TileButton(vec), self.terrain, self.indicatorCircleSmall, self.indicatorCircleLarge], anchor)
        self.unit = None

    def setTerrain(self, terrainType: AllTerrain):
        self.terrain.changeId(terrainType)

    def showIndicator(self):
        self.indicatorCircleLarge.hidden = False
        self.indicatorCircleSmall.hidden = False

    def hideIndicator(self):
        self.indicatorCircleLarge.hidden = True
        self.indicatorCircleSmall.hidden = True

    def setUnit(self, unit: Unit):
        unit.anchor.center = Vec(self.vec.x, 0)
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
        movement = self.vec*(other.i - self.i) - vec2*(other.j - self.j)
        self.unit.anchor.center += movement
        LinearAnimation(self.unit, getTime(), getTime() + 0.25, movement * (-1))
        self.removeUnit()

    def onClick(self):
        playHopAnimation(self)
        assert(isinstance(self.parent, TileBoard))
        self.parent.onClick(self)


class TileBoard(DrawObject):
    def __init__(self, vec: Vec, width: int, height: int, anchor = Anchor()):
        vec2 = Vec(vec.x, -vec.y)
        self.board: list[list[Tile]] = [[Tile(vec, i, j, anchor = Anchor(center=(vec*(width - i - 1) + vec2*j)))
                                         for j in range(width)] 
                                        for i in range(height)]
        self.board[0][0].setUnit(Unit())
        self.board[0][1].setTerrain("mountain")
        super().__init__([self.board[i][j] 
                          for i in range(height) 
                          for j in range(width)], anchor)
        self.selected = None
        
    def onClick(self, tile: Tile):
        if self.selected == None:
            if tile.unit == None:
                return
            tile.showIndicator()
            self.selected = tile
        else:
            if tile == self.selected:
                return
            print("OTHER!")
            self.selected.transferUnit(tile)
            self.selected.hideIndicator()
            self.selected = None


