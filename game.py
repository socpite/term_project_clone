from board import TileBoard, Unit
from classes import DrawObject, Vec, Anchor
from animation import Animation, LinearAnimation
from player import Player
from hud import LeftBar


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
            Player(5, width, height),
            Player(5, width, height),
        ]
        self.turn = 1
        self.HUD = LeftBar(self.players[self.turn], anchor=Anchor(1, Vec(0, 700)))
        self.board = TileBoard(tileVec, width, height, self.turn, Anchor(2))
        self.dragger = Dragger()
        super().__init__([self.board, self.HUD])

    def changeTurn(self):
        self.turn += 1
        self.turn %= len(self.players)
        self.board.changeTurn(self.turn)
        self.HUD.changePlayer(self.players[self.turn])

    def onMousePress(self, x, y):
        self.dragger.update(Vec(x, y))

    def onMouseDrag(self, x, y):
        movement = self.dragger.update(Vec(x, y))
        assert isinstance(movement, Vec)
        self.board.anchor.center += movement

    def onKeyHold(self, keys: str):
        if "x" in keys:
            self.board.anchor.scale += 0.02
        if "z" in keys:
            self.board.anchor.scale -= 0.02

    def callSignalAny(self, signalName: str, **kwargs):
        match signalName:
            case "summon":
                currentPlayer = self.players[self.turn]
                assert "unit" in kwargs, "Summon called without unit"
                unit: Unit = kwargs["unit"]
                if currentPlayer.money < unit.stats.cost:
                    return False
                currentPlayer.money -= unit.stats.cost
                unit.team = self.turn
                self.board.summon(unit)
                return True
            case "endTurn":
                self.changeTurn()
            case _:
                assert False, f"Signal not found: {signalName}"
