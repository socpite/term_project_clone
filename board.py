from classes import (
    Polygon,
    Vec,
    Button,
    DrawObject,
    Anchor,
    Oval,
    getTime,
    Shape,
    Image,
)
from typing import Literal
from animation import LinearAnimation
from cmu_graphics.shape_logic import RGB
from dataclasses import dataclass
from unit import Unit, SwordUnit, RoadMachine
from building import Building
from tile import Tile
from player import Player
from hud import SummonMenu, showMenu
import random


class TileBoard(DrawObject):
    def __init__(
        self,
        vec: Vec,
        width: int,
        height: int,
        startPlayer: Player,
        startTurn=0,
        anchor: Anchor | None = None,
    ):
        vec2 = Vec(vec.x, -vec.y)
        self.width = width
        self.height = height
        self.board: list[list[Tile]] = [
            [
                Tile(
                    vec, i, j, anchor=Anchor(center=(vec * (width - i - 1) + vec2 * j))
                )
                for j in range(width)
            ]
            for i in range(height)
        ]
        self.board[1][1].building.hidden = False
        self.board[height - 2][width - 2].building.hidden = False
        self.board[height - 2][width - 2].building.changeTeam(1)
        self.generateMap()
        self.turn = startTurn
        self.player = startPlayer
        self.rock = Image(
            "assests/rock.png",
            width=vec.x * (width + height),
            height=vec.y * (width + height) * 1.3,
            position=Vec(0, 0),
            anchor=Anchor(1),
        )
        super().__init__(
            [self.rock]
            + [self.board[i][j] for i in range(height) for j in range(width)],
            anchor,
        )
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
                    if tile.unit.team != turn:
                        tile.unit.setTurnLeft(0)
                self.player.money += self.getIncome(tile)
        self.relabelRoads()

    def getIncome(self, tile: Tile) -> int:
        if not tile.building.hidden and tile.building.team == self.turn:
            return tile.building.stats.income
        return 0

    def summon(self, obj: Unit | Building):
        assert isinstance(self.selected, Tile), "Summon called but no tile was selected"
        if isinstance(obj, Unit):
            unit = obj
            self.selected.setUnit(unit)
            unit.setTurnLeft(0)
        else:
            self.selected.building.assign(obj)
        self.deselectTile()
        assert isinstance(self.parent, DrawObject)
        self.parent.popType(SummonMenu)
        self.relabelRoads()

    def canSelect(self, tile: Tile):
        if tile.unit != None:
            return tile.unit.team == self.turn and tile.unit.turnLeft > 0
        return (
            not tile.building.hidden
            and tile.building.team == self.turn
            and tile.building.buildingType == "building"
        )

    def deselectTile(self):
        self.selected = None
        self.hideAllIndicators()
        assert isinstance(self.parent, DrawObject), "TileBoard's Parent is None"
        self.parent.popType(SummonMenu)

    def selectTile(self, tile: Tile):
        assert self.selected == None, "Some tile is already selected"
        self.selected = tile
        # If there is unit, we select the unit
        if tile.unit != None:
            assert tile.unit.team == self.turn, "Selected unit is not the same team"
            self.showIndicatorAllValid()
        assert isinstance(self.parent, DrawObject), "TileBoard's Parent is None"
        menu = tile.getMenu(self.player.techUnlocked)
        showMenu(menu)
        self.parent.addObj(menu)

    def showIndicatorAllValid(self):
        for row in self.board:
            for tile in row:
                assert isinstance(tile, Tile), "Board has objects that is not tile"
                res = self.checkValidMove(tile)
                if isinstance(res, str):
                    tile.showIndicator(res)

    def hideAllIndicators(self):
        for row in self.board:
            for tile in row:
                tile.hideIndicator()

    def checkValidMove(self, tile: Tile) -> None | str:
        assert isinstance(self.selected, Tile), (
            "No tile selected when checking valid move"
        )
        assert isinstance(self.selected.unit, Unit), (
            "No unit on selected tile when checking valid move"
        )
        unit = self.selected.unit
        dist = max(abs(tile.i - self.selected.i), abs(tile.j - self.selected.j))
        if isinstance(tile.unit, Unit):
            if tile.unit.team == unit.team:
                return None
            return "purple" if dist <= unit.stats.attackRange else None
        if dist > unit.stats.dex:
            return None
        if tile.building.hidden == False and tile.building.team != self.turn:
            if not unit.stats.isMelee:
                return None
            return "purple" if dist <= unit.stats.attackRange else None
        if tile.terrain.id == "mountain" and not (
            "Climbing" in self.player.techUnlocked
        ):
            return None
        return "blue"

    def getVector(self, tile1: Tile, tile2: Tile):
        return tile2.anchor.center - tile1.anchor.center

    def unitAttack(self, tile: Tile):
        assert isinstance(self.selected, Tile), "No tile selected"
        assert isinstance(self.selected.unit, Unit), "No unit found on selected tile"
        assert self.selected.unit.team == self.turn, (
            "Selected unit is not the same team"
        )
        alliedUnit = self.selected.unit

        if isinstance(tile.unit, Unit):
            enemyUnit = tile.unit

            assert alliedUnit.team != enemyUnit.team, "Attacking same team"

            enemyUnit.takeDamage(alliedUnit.stats.attack)
            if enemyUnit.isDead():
                tile.removeUnit()
                if alliedUnit.stats.isMelee and tile.building.hidden:
                    self.selected.transferUnit(tile)
                else:
                    alliedUnit.attackAnimation(self.getVector(self.selected, tile))
            else:
                alliedUnit.attackAnimation(self.getVector(self.selected, tile))
        elif not tile.building.hidden:
            tile.building.takeDamage(alliedUnit.stats.attack, self.turn)
            alliedUnit.attackAnimation(self.getVector(self.selected, tile))
        else:
            print("Attacking nothing")
        self.relabelRoads()
        self.checkWin()

    def unitMove(self, tile: Tile):
        assert isinstance(self.selected, Tile), "No tile selected"
        assert isinstance(self.selected.unit, Unit), "No unit found on selected tile"
        assert self.selected.unit.team == self.turn, (
            "Selected unit is not the same team"
        )
        unit = self.selected.unit
        if self.checkValidMove(tile):
            if isinstance(tile.unit, Unit) or (
                not tile.building.hidden and tile.building.team != self.turn
            ):
                self.unitAttack(tile)
            else:
                self.selected.transferUnit(tile)
            unit.takeTurn()
        self.deselectTile()

    def onClick(self, tile: Tile, x, y):
        assert isinstance(self.parent, DrawObject), "TileBoard's Parent is None"
        openedMenu = self.parent.getType(SummonMenu)
        if isinstance(openedMenu, SummonMenu):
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

    def buildRoad(self):
        assert isinstance(self.selected, Tile)
        unit = self.selected.unit
        assert isinstance(unit, Unit)
        if isinstance(unit, RoadMachine):
            for i in [-1, 0, 1]:
                for j in [-1, 0, 1]:
                    ni, nj = self.selected.i + i, self.selected.j + j
                    if self.checkInBound(ni, nj) and self.board[ni][nj].canBuildRoad():
                        self.board[ni][nj].road.hidden = False
        else:
            self.selected.road.hidden = False
        self.deselectTile()
        self.relabelRoads()

    def checkInBound(self, x, y):
        return x >= 0 and x < self.height and y >= 0 and y < self.width

    def getClosestMatrix(self, team):
        # BFS
        INF = 100000067
        distToClosest = [[INF for _ in range(self.width)] for _ in range(self.height)]
        queue = []
        for i in range(self.height):
            for j in range(self.width):
                tile = self.board[i][j]
                if (
                    not tile.building.hidden
                    and tile.building.team == team
                    and not tile.road.hidden
                ):
                    distToClosest[i][j] = 0
                    queue.append((i, j))
        dirs = [(0, 1), (1, 0), (-1, 0), (0, -1)]
        while len(queue) > 0:
            x, y = queue[0]
            queue.pop(0)
            for d in dirs:
                nx, ny = x + d[0], y + d[1]
                if not self.checkInBound(nx, ny):
                    continue
                if distToClosest[nx][ny] != INF:
                    continue
                tile = self.board[nx][ny]
                if tile.road.hidden:
                    continue
                distToClosest[nx][ny] = distToClosest[x][y] + 1
                queue.append((nx, ny))
        return distToClosest

    def relabelRoads(self):
        dists = [self.getClosestMatrix(0), self.getClosestMatrix(1)]
        for i in range(self.height):
            for j in range(self.width):
                tile = self.board[i][j]
                if dists[0][i][j] < dists[1][i][j]:
                    tile.road.setTeam(0)
                if dists[0][i][j] > dists[1][i][j]:
                    tile.road.setTeam(1)
        self.callSignalAny("updateRoadCount", value=self.getRoadCount(self.turn))

    def getRoadCount(self, team: int):
        res = 0
        for i in range(self.height):
            for j in range(self.width):
                tile = self.board[i][j]
                if tile.road.hidden:
                    continue
                if tile.road.team == team:
                    res += 1
        return res

    def checkWin(self):
        for i in range(self.height):
            for j in range(self.width):
                if (
                    self.board[i][j].building.hidden == False
                    and self.board[i][j].building.team != self.turn
                ):
                    return

        assert isinstance(self.parent, DrawObject)
        self.parent.callSignalAny("playerWin", id=self.turn)

    def callSignalAny(self, signalName: str, **kwargs):
        match signalName:
            case "onClick":
                assert "tile" in kwargs and "x" in kwargs and "y" in kwargs
                self.onClick(kwargs["tile"], kwargs["x"], kwargs["y"])
            case _:
                super().callSignalAny(signalName, **kwargs)
