from classes import Polygon, Vec, Button, DrawObject, Anchor, Oval, getTime, Shape, Image
from typing import Literal 
from animation import LinearAnimation
from cmu_graphics.shape_logic import RGB
from dataclasses import dataclass
from unit import Unit, SwordUnit
from building import Building, showMenu, BuildingMenu
from tile import Tile
from player import Player
import random

class TileBoard(DrawObject):
    def __init__(
        self, 
        vec: Vec, 
        width: int, 
        height: int, 
        startPlayer: Player, 
        startTurn = 0, 
        anchor: Anchor | None = Anchor()
    ):
        vec2 = Vec(vec.x, -vec.y)
        self.width = width
        self.height = height
        self.board: list[list[Tile]] = [[Tile(vec, i, j, anchor = Anchor(center=(vec*(width - i - 1) + vec2*j)))
                                         for j in range(width)] 
                                        for i in range(height)]
        self.board[0][0].setUnit(SwordUnit())
        self.board[2][2].building.hidden = False
        self.board[height-2][width-2].building.hidden = False
        self.board[height-2][width-2].building.changeTeam(1)
        self.generateMap()
        self.turn = startTurn
        self.player = startPlayer
        self.rock = Image("assests/rock.png", width = vec.x * (width + height), anchor = Anchor(1, vec * (-width) + Vec(0, 0)))
        super().__init__([self.rock] + [self.board[i][j] 
                          for i in range(height) 
                          for j in range(width)], anchor)
        self.selected = None

    def generateMap(self):
        for i in range(self.height):
            for j in range(self.width):
                if not self.board[i][j].building.hidden:
                    continue
                if random.randint(0, 10) == 0:
                    self.board[i][j].setTerrain("mountain")

    def changeTurn(self, turn: int, player: Player):
        self.deselectTile()
        self.turn = turn
        self.player = player
        for i in range(self.height):
            for j in range(self.width):
                tile = self.board[i][j]
                if tile.unit != None:
                    tile.unit.resetTurnLeft()
                self.player.money += self.getIncome(tile)

    def getIncome(self, tile: Tile) -> int:
        if not tile.building.hidden and tile.building.team == self.turn:
            return tile.building.stats.income
        return 0

    def summon(self, unit: Unit):
        assert isinstance(self.selected, Tile), "Summon called but no tile was selected"
        self.selected.setUnit(unit)
        unit.setTurnLeft(0)
        self.selected = None
        assert isinstance(self.parent, DrawObject)
        self.parent.popType(BuildingMenu)
    
    def canSelect(self, tile: Tile):
        if tile.unit != None:
            return tile.unit.team == self.turn and tile.unit.turnLeft > 0
        return not tile.building.hidden and tile.building.team == self.turn

    def deselectTile(self):
        self.selected = None
        self.hideAllIndicators()
        assert(isinstance(self.parent, DrawObject)), "TileBoard's Parent is None"
        self.parent.popType(BuildingMenu)

    def selectTile(self, tile: Tile):
        print(f"Selected Unit at tile: {tile.i} {tile.j}")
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
        print(tile.terrain.id)
        if tile.terrain.id == "mountain" and not ("Climbing" in self.player.techUnlocked):
            return False
        return True

    def getVector(self, tile1: Tile, tile2: Tile):
        return tile2.anchor.center - tile1.anchor.center

    def unitAttack(self, tile: Tile):
        assert isinstance(self.selected, Tile), "No tile selected"
        assert isinstance(self.selected.unit, Unit), "No unit found on selected tile"
        assert self.selected.unit.team == self.turn, "Selected unit is not the same team"
        alliedUnit = self.selected.unit

        if isinstance(tile.unit, Unit):
            enemyUnit = tile.unit

            assert alliedUnit.team != enemyUnit.team, "Attacking same team"

            enemyUnit.takeDamage(alliedUnit.stats.attack)
            if enemyUnit.isDead():
                tile.removeUnit()
                if alliedUnit.stats.isMelee:
                    self.selected.transferUnit(tile)
            else:
                alliedUnit.attackAnimation(self.getVector(self.selected, tile))
        elif not tile.building.hidden:
            tile.building.takeDamage(alliedUnit.stats.attack, self.turn)
            alliedUnit.attackAnimation(self.getVector(self.selected, tile))
        else:
            print("Attacking nothing")
        
    def unitMove(self, tile: Tile):
        assert isinstance(self.selected, Tile), "No tile selected"
        assert isinstance(self.selected.unit, Unit), "No unit found on selected tile"
        assert self.selected.unit.team == self.turn, "Selected unit is not the same team"
        unit = self.selected.unit
        if self.checkValidMove(tile):
            if isinstance(tile.unit, Unit) or (not tile.building.hidden 
                                               and tile.building.team != self.turn):
                self.unitAttack(tile)
            else:
                self.selected.transferUnit(tile)
            unit.takeTurn()
        self.deselectTile()
        
    def onClick(self, tile: Tile, x, y):
        assert(isinstance(self.parent, DrawObject)), "TileBoard's Parent is None"
        openedMenu = self.parent.getType(BuildingMenu)
        if isinstance(openedMenu, BuildingMenu):
            if openedMenu.checkInside(x, y, Anchor()):
                return

        if self.selected == None:
            print("None selected")
            if not self.canSelect(tile):
                return
            print("Selecting tile")
            self.selectTile(tile)
        else:
            if tile == self.selected:
                return
            # if unit is selected:
            unit = self.selected.unit
            if unit != None:
                self.unitMove(tile)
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



