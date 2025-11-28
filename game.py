from board import TileBoard, Unit
from classes import DrawObject, Vec, Anchor, TEAM_COLORS, Image
from animation import Animation, LinearAnimation
from player import Player, TechTree
from hud import LeftBar, ReadyScreen
from typing import Any
from building import Building
from tile import Road


class Dragger:
    def __init__(self):
        self.lastPosition: None | Vec = None
        self.buffer: Vec = Vec(0, 0)

    def update(self, vec: Vec) -> Vec | None:
        res = None
        if self.lastPosition != None:
            res = vec - self.lastPosition
        self.lastPosition = vec
        return res


class Game(DrawObject):
    def __init__(
        self,
        tileVec: Vec = Vec(20, 10),
        width: int = 10,
        height: int = 10,
    ):
        self.width = width
        self.height = height
        self.players: list[Player] = [
            Player(1000, width, height, "PLayer A"),
            Player(50, width, height, "Player B"),
        ]
        self.turn = 0
        self.background = Image("assests/background.png", anchor=Anchor(5, Vec(-2000, 300)))
        self.HUD = LeftBar(self.players[self.turn], anchor=Anchor(1, Vec(0, 700)))
        self.board = TileBoard(tileVec, width, height, self.players[self.turn], self.turn, Anchor(2))
        self.dragger = Dragger()
        self.selectedScreen: DrawObject = self.board
        self.readyScreen: ReadyScreen = ReadyScreen()
        self.readyScreen.reset(self.players[self.turn].name, TEAM_COLORS[self.turn])
        super().__init__([self.background, self.board, self.HUD, self.readyScreen])

    def changeTurn(self):
        if self.readyScreen.fading() or not self.readyScreen.done:
            return
        self.turn += 1
        self.turn %= len(self.players)
        self.board.changeTurn(self.turn, self.players[self.turn])
        self.HUD.changePlayer(self.players[self.turn])
        self.readyScreen.reset(self.players[self.turn].name, TEAM_COLORS[self.turn])
        if self.hasType(TechTree):
            self.toggleTechTree()

    def toggleTechTree(self):
        self.board.deselectTile()
        if self.hasType(TechTree):
            self.board.deselectTile()
            self.board.hidden = False
            self.popType(TechTree)
            self.selectedScreen = self.board
        else:
            self.board.hidden = True
            self.addObj(self.players[self.turn].techTree)
            self.selectedScreen = self.players[self.turn].techTree

    def onMousePress(self, x, y):
        self.dragger.update(Vec(x, y))

    def onMouseDrag(self, x, y):
        movement = self.dragger.update(Vec(x, y))
        assert isinstance(movement, Vec)
        self.selectedScreen.anchor.center += movement

    def onKeyHold(self, keys: str):
        if "x" in keys:
            self.selectedScreen.anchor.scale += 0.02
        if "z" in keys:
            self.selectedScreen.anchor.scale -= 0.02

    def tryBuy(self, techName: str | None = None , techCost: int | None = None) -> bool:
        assert techName != None and techCost != None
        currentPlayer = self.players[self.turn]
        if currentPlayer.money >= techCost:
            currentPlayer.money -= techCost
            currentPlayer.techUnlocked.append(techName)
            return True
        return False

    def callSignalAny(self, signalName: str, **kwargs) -> Any:
        match signalName:
            case "summon":
                assert "obj" in kwargs
                obj = kwargs["obj"]
                assert "cost" in kwargs
                cost = kwargs["cost"]
                currentPlayer = self.players[self.turn]
                currentPlayer.money -= cost
                if currentPlayer.money < cost:
                    return False
                if isinstance(obj, Unit):
                    unit: Unit = obj
                    unit.team = self.turn
                    if "Combat I" in currentPlayer.techUnlocked:
                        unit.stats.health += 1
                        unit.stats.attack += 1
                    if "Combat II" in currentPlayer.techUnlocked:
                        unit.stats.health += 2
                        unit.stats.attack += 2
                    self.board.summon(unit)
                elif isinstance(obj, Building):
                    building: Building = obj
                    building.team = self.turn
                    self.board.summon(building)
                elif isinstance(obj, Road):
                    self.board.buildRoad()
                return True
            case "endTurn":
                self.changeTurn()
            case "toggleTechTree":
                self.toggleTechTree()
            case "tryBuy":
                return self.tryBuy(**kwargs)
            case _:
                assert False, f"Signal not found: {signalName}"
