from board import TileBoard
from classes import DrawObject, Vec, Anchor
from animation import Animation, LinearAnimation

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
    def __init__(self,
        tileVec: Vec = Vec(20, 10)
    ):
        self.board = TileBoard(tileVec, 20, 20, Anchor(1, Vec(0, 300)))
        self.dragger = Dragger()
        super().__init__([self.board])
        
    def onMousePress(self, x, y):
        self.dragger.update(Vec(x, y))

    def onMouseDrag(self, x, y):
        movement = self.dragger.update(Vec(x, y))
        assert(isinstance(movement, Vec))
        self.board.anchor.center += movement

    def onKeyHold(self, keys: str):
        if "x" in keys:
            self.board.anchor.scale += 0.002
        if "z" in keys:
            self.board.anchor.scale -= 0.002


