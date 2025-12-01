from board import TileBoard, Unit
from cmu_graphics import Sound
from classes import DrawObject, Vec, Anchor, TEAM_COLORS, Image
from animation import Animation, LinearAnimation
from player import Player, TechTree
from hud import LeftBar, ReadyScreen
from typing import Any
from building import Building
from tile import Road
from unit import FaisalUnit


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
        width: int = 12,
        height: int = 12,
    ):
        self.loop: Sound = Sound("assests/loop.mp3")
        self.loop.play(loop=True)
        self.width = width
        self.height = height
        self.players: list[Player] = [
            Player(15, width, height, "Blue"),
            Player(10, width, height, "Red"),
        ]
        self.turn = 0
        self.HUD = LeftBar(self.players[self.turn], anchor=Anchor(1, Vec(0, 700)))
        self.board = TileBoard(
            tileVec, width, height, self.players[self.turn], self.turn, Anchor(2)
        )
        self.dragger = Dragger()
        self.selectedScreen: DrawObject = self.board
        self.readyScreen: ReadyScreen = ReadyScreen()
        self.readyScreen.reset(self.players[self.turn].name, TEAM_COLORS[self.turn])
        self.turnCount = 1
        super().__init__([self.board, self.HUD, self.readyScreen])

    def changeTurn(self):
        if self.readyScreen.fading() or not self.readyScreen.done:
            return
        if self.hasType(TechTree):
            self.toggleTechTree()
        self.turn += 1
        self.turn %= len(self.players)
        if self.turn == 0:
            self.turnCount += 1
            if self.turnCount == 51:
                roadCount = self.board.getRoadCount(0), self.board.getRoadCount(1)
                if roadCount[0] > roadCount[1]:
                    self.callSignalAny("playerWin", id=0)
                elif roadCount[0] < roadCount[1]:
                    self.callSignalAny("playerWin", id=1)
                else:
                    assert False, "How did you guys draw the game"
                return
            self.HUD.setTurn(self.turnCount)
        self.board.changeTurn(self.turn, self.players[self.turn])
        self.HUD.changePlayer(self.players[self.turn])
        self.readyScreen.reset(self.players[self.turn].name, TEAM_COLORS[self.turn])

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
            self.selectedScreen.anchor.scale = max(
                self.selectedScreen.anchor.scale, 0.5
            )
        if "t" in keys:
            self.players[self.turn].money += 10
        if "y" in keys:
            self.turnCount += 1
            self.HUD.setTurn(self.turnCount)

    def tryBuy(self, techName: str | None = None, techCost: int | None = None) -> bool:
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
                if currentPlayer.money < cost:
                    return False
                currentPlayer.money -= cost
                if isinstance(obj, Unit):
                    unit: Unit = obj
                    if isinstance(unit, FaisalUnit):
                        sound = Sound("assests/six_seven.mp3")
                        sound.play()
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
            case "updateRoadCount":
                self.HUD.roadCountText.text = str(kwargs.get("value", 0))
            case "playerWin":
                assert isinstance(self.parent, DrawObject)
                winnerId = kwargs.get("id", 0)
                self.parent.callSignalAny(
                    "playerWin",
                    playerName=self.players[winnerId].name,
                    color=TEAM_COLORS[winnerId],
                )
                self.HUD.endTurnButton.hidden = True
            case _:
                assert False, f"Signal not found: {signalName}"
