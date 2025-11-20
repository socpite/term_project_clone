from classes import DrawObject, Polygon, Label, Anchor, Vec
from player import Player

class PlayerMoneyText(Label):
    def __init__(self, player: Player, **kwargs):
        super().__init__(str(player.money), **kwargs)
        self.player = player

    def _draw(self, anchor = Anchor()):
        self.text = str(self.player.money)
        super()._draw(anchor)

class LeftBar(DrawObject):
    def __init__(self, player: Player, **kwargs):
        self.background = Polygon([Vec(0, 0), Vec(75, 0), Vec(75, -300), Vec(0, -300)], color = "lightgray", borderColor="black")
        self.playerMoneyText = PlayerMoneyText(player, anchor = Anchor(1, Vec(33, -150)), size = 20)
        super().__init__([self.background, self.playerMoneyText], **kwargs)
        self.setZLayer(10)
