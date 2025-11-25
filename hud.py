from classes import DrawObject, Polygon, Label, Anchor, Vec, Button, Oval
from player import Player


class PlayerMoneyText(Label):
    def __init__(self, player: Player, **kwargs):
        super().__init__(str(player.money), **kwargs)
        self.player = player

    def _draw(self, anchor: Anchor):
        self.text = str(self.player.money)
        super()._draw(anchor)


class EndTurnButton(Button):
    def __init__(self, **kwargs):
        self.background = Oval(Vec(0, 0), 65, 65, borderColor="black", color="aqua")
        self.text = Label("End turn", 16, "sacramento", anchor=Anchor(1, Vec(0, 40)))
        super().__init__([self.background, self.text], **kwargs)

    def callSignalPress(self, x, y):
        assert isinstance(self.parent, DrawObject)
        self.parent.callSignalAny("endTurn")


class LeftBar(DrawObject):
    def __init__(self, player: Player, **kwargs):
        self.background = Polygon(
            [Vec(0, 0), Vec(75, 0), Vec(75, -500), Vec(0, -500)],
            Anchor(),
            color="lightgray",
            borderColor="black",
        )

        self.playerMoneyText = PlayerMoneyText(
            player, anchor=Anchor(1, Vec(33, -150)), size=20
        )
        self.endTurnButton = EndTurnButton(anchor=Anchor(1, Vec(37, -460)))
        super().__init__(
            [self.background, self.playerMoneyText, self.endTurnButton], **kwargs
        )
        self.setZLayer(10)

    def changePlayer(self, player: Player):
        self.playerMoneyText.player = player

    def callSignalAny(self, signalName: str, **kwargs):
        match signalName:
            case "endTurn":
                assert isinstance(self.parent, DrawObject)
                self.parent.callSignalAny("endTurn")
