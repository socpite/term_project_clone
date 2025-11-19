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

    def callSignalRelease(self, x, y):
        assert(isinstance(self.parent, Tile))
        self.parent.onClick(x, y)   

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
    cost: int = 3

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
    
    def getDirection(self, direction: int):
        self.direction = direction
        self.url = self.getSprite()

type AllTerrain = Literal["mountain", "grass"]

class Terrain(Image):
    def __init__(self, anchor = Anchor(), id: AllTerrain = "grass", zLayer = 1):
        super().__init__("assests/" + id + ".png", zLayer = zLayer, anchor = anchor, name = id)

    def changeId(self, id: AllTerrain):
        self.url = "assests/" + id + ".png"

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
    def __init__(self, buildingType = "building", stats = BuildingStats(), anchor = Anchor(), zLayer = 2):
        self.stats = stats
        self.buildingType = buildingType
        super().__init__(f"assests/{buildingType}_{self.stats.level}.png", zLayer=zLayer, anchor=anchor)

    def getMenu(self):
        return BuildingMenu([Unit(direction=0), Unit()])


class Tile(DrawObject):
    def __init__(
        self, 
        vec: Vec, 
        i: int, 
        j: int, 
        terrainType: AllTerrain = "grass", 
        anchor: Anchor = Anchor()
    ):
        self.i = i
        self.j = j
        self.vec = vec
        self.indicatorCircleLarge = OvalIndicator(self.vec, anchor=Anchor(center=Vec(self.vec.x, 0)), hidden = True)
        self.indicatorCircleSmall = OvalIndicator(self.vec, anchor=Anchor(0.3, center=Vec(self.vec.x, 0)), hidden = True)
        self.terrain = Terrain(self.getNormalizeAnchor(), terrainType)
        self.building = Building(anchor = self.getNormalizeAnchor())
        self.building.hidden = True
        super().__init__([TileButton(vec), self.terrain, self.building, self.indicatorCircleSmall, self.indicatorCircleLarge], anchor)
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
        unit.zLayer = Unit.DEFAULT_Z_LAYER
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

    def onClick(self, x, y):
        playHopAnimation(self)
        assert(isinstance(self.parent, TileBoard))
        self.parent.onClick(self, x, y)


class TileBoard(DrawObject):
    def __init__(self, vec: Vec, width: int, height: int, anchor = Anchor()):
        vec2 = Vec(vec.x, -vec.y)
        self.board: list[list[Tile]] = [[Tile(vec, i, j, anchor = Anchor(center=(vec*(width - i - 1) + vec2*j)))
                                         for j in range(width)] 
                                        for i in range(height)]
        self.board[0][0].setUnit(Unit())
        self.board[0][1].setTerrain("mountain")
        self.board[1][1].setTerrain("mountain")
        self.board[2][2].building.hidden = False
        super().__init__([self.board[i][j] 
                          for i in range(height) 
                          for j in range(width)], anchor)
        self.selected = None

    def summon(self, unit: Unit):
        assert isinstance(self.selected, Tile), "Summon called but no tile was selected"
        self.selected.setUnit(unit)
        self.selected = None
        assert isinstance(self.parent, DrawObject)
        self.parent.popType(BuildingMenu)

        
    def onClick(self, tile: Tile, x, y):
        assert(isinstance(self.parent, DrawObject)), "TileBoard's Parent is None"
        openedMenu = self.parent.getType(BuildingMenu)
        if isinstance(openedMenu, BuildingMenu):
            if openedMenu.checkInside(x, y):
                return

        if self.selected == None:
            if tile.unit != None:
                tile.showIndicator()
                self.selected = tile
                return
            if not tile.building.hidden:
                tile.showIndicator()
                menu = tile.building.getMenu()
                showMenu(menu)
                self.parent.addObj(menu)
                self.selected = tile
        else:
            if tile == self.selected:
                if tile.unit != None:
                    tile.hideIndicator()
                    self.selected = None
                    return
            if self.selected.unit != None:
                self.selected.transferUnit(tile)
                self.selected.hideIndicator()
                self.selected = None
            elif not self.selected.building.hidden:
                self.selected.hideIndicator()
                self.selected = None
                self.parent.popType(BuildingMenu)



