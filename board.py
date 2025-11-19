from classes import Polygon, Vec, Button, DrawObject, Anchor, Oval, getTime, Shape, Image
from typing import Literal 
from animation import LinearAnimation
from cmu_graphics.shape_logic import RGB
from dataclasses import dataclass
from unit import Unit
from building import Building, showMenu, BuildingMenu
from tile import Tile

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
        self.turn = 0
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
    
    def canSelect(self, tile: Tile):
        if tile.unit != None:
            return tile.unit.team == self.turn
        return not tile.building.hidden

    def deselectTile(self):
        self.selected = None
        self.hideAllIndicators()
        assert(isinstance(self.parent, DrawObject)), "TileBoard's Parent is None"
        self.parent.popType(BuildingMenu)

    def selectTile(self, tile: Tile):
        assert self.selected == None, "Some tile is already selected"
        self.selected = tile
        # If there is unit, we select the unit
        if tile.unit != None:
            assert tile.unit.team == self.turn, "Selected unit is not the same team"
            self.showIndicatorAllValid()
            return
        # Else we select building
        assert not self.selected.building.hidden, "Selected tile without building or ally unit"
        assert(isinstance(self.parent, DrawObject)), "TileBoard's Parent is None"
        menu = tile.building.getMenu()
        showMenu(menu)
        self.parent.addObj(menu)

    def showIndicatorAllValid(self):
        for row in self.board:
            for tile in row:
                assert isinstance(tile, Tile), "Board has objects that is not tile"
                if self.checkValidMove(tile):
                    tile.showIndicator()
                
    def hideAllIndicators(self):
        for row in self.board:
            for tile in row:
                tile.hideIndicator()

    def checkValidMove(self, tile: Tile) -> bool:
        assert isinstance(self.selected, Tile), "No tile selected when checking valid move"
        assert(isinstance(self.selected.unit, Unit)), "No unit on selected tile when checking valid move"
        unit = self.selected.unit
        if max(abs(tile.i - self.selected.i) , abs(tile.j - self.selected.j)) > unit.stats.dex:
            return False
        if isinstance(tile.unit, Unit):
            if tile.unit.team == unit.team:
                return False
        return True


        
    def onClick(self, tile: Tile, x, y):
        assert(isinstance(self.parent, DrawObject)), "TileBoard's Parent is None"
        openedMenu = self.parent.getType(BuildingMenu)
        if isinstance(openedMenu, BuildingMenu):
            if openedMenu.checkInside(x, y):
                return

        if self.selected == None:
            if tile.unit != None:
                if tile.unit.team == self.turn:
                    self.selectTile(tile)
                return
            if not tile.building.hidden:
                self.selectTile(tile)
        else:
            if tile == self.selected:
                return
            # if unit is selected:
            unit = self.selected.unit
            if unit != None:
                if self.checkValidMove(tile):
                    self.selected.transferUnit(tile)
                    self.deselectTile()
                else:
                    self.deselectTile()
                return

            # else building is selected
            self.deselectTile()
            if self.canSelect(tile):
                self.selectTile(tile)

    def callSignalAny(self, signalName: str, **kwargs):
        match signalName:
            case "onClick":
                assert "tile" in kwargs and "x" in kwargs and "y" in kwargs
                self.onClick(kwargs["tile"], kwargs["x"], kwargs["y"])



