from classes import (
    DrawObject,
    Polygon,
    Label,
    Anchor,
    Vec,
    Button,
    Oval,
    getTime,
    Shape,
    Image,
)
from player import Player
from cmu_graphics import app, Sound
from animation import FadeAnimation, LinearAnimation
from typing import Tuple
from unit import Catapult, SwordUnit
import random


class SummonMenuButton(Button):
    def __init__(self, summonObj: DrawObject | Shape, cost, **kwargs):
        self.cost = cost
        self.backgound = Oval(Vec(0, 0), 60, 60, color="lightgreen")
        self.summonObj = summonObj
        self.costLabel = Label(
            str(cost) + "$", color="white", anchor=Anchor(1, Vec(30, 30))
        )
        super().__init__([self.backgound, self.summonObj, self.costLabel], **kwargs)

    def callSignalRelease(self, x, y):
        self.callSignalAny("summon", obj=self.summonObj, cost=self.cost)


class SummonMenu(DrawObject):
    def __init__(
        self,
        options: list[Tuple[DrawObject | Shape, int]],
        anchor: Anchor = Anchor(),
        name="DrawObject",
        hidden: bool = False,
        parent: "DrawObject | None" = None,
    ):
        self.background = Polygon(
            [Vec(0, 0), Vec(3200, 0), Vec(3200, 100), Vec(0, 100)],
            Anchor(),
            color="black",
        )
        self.buttons = [
            SummonMenuButton(x[0], x[1], anchor=Anchor(1, Vec(100 * (i + 1), 50)))
            for i, x in enumerate(options)
        ]
        super().__init__([self.background] + self.buttons, anchor, name, hidden, parent)
        self.setZLayer(8)


class PlayerMoneyText(Label):
    def __init__(self, player: Player, **kwargs):
        super().__init__(str(player.money) + "$", **kwargs)
        self.player = player

    def _draw(self, anchor: Anchor):
        self.text = str(self.player.money) + "$"
        super()._draw(anchor)


class TurnText(Label):
    def __init__(self, **kwargs):
        super().__init__("1/50", **kwargs)

    def setTurn(self, turn: int):
        self.text = f"{turn}/50"


class EndTurnButton(Button):
    def __init__(self, **kwargs):
        self.background = Oval(Vec(0, 0), 65, 65, borderColor="black", color="aqua")
        self.text = Label("End turn", 16, "sacramento", anchor=Anchor(1, Vec(0, 40)))
        super().__init__([self.background, self.text], **kwargs)

    def callSignalPress(self, x, y):
        assert isinstance(self.parent, DrawObject)
        self.parent.callSignalAny("endTurn")


class TechTreeButton(Button):
    def __init__(self, **kwargs):
        self.background = Oval(Vec(0, 0), 65, 65, borderColor="black", color="aqua")
        self.text = Label("Tech tree", 16, "sacramento", anchor=Anchor(1, Vec(0, 40)))
        super().__init__([self.background, self.text], **kwargs)

    def callSignalPress(self, x, y):
        assert isinstance(self.parent, DrawObject)
        self.parent.callSignalAny("toggleTechTree")


class LeftBar(DrawObject):
    def __init__(self, player: Player, **kwargs):
        self.background = Polygon(
            [Vec(0, 0), Vec(75, 0), Vec(75, -500), Vec(0, -500)],
            Anchor(),
            color="lightgray",
            borderColor="black",
        )

        self.roadCountLabel = Label("Road", 20, anchor=Anchor(1, Vec(33, -210)))
        self.roadCountText = Label("0", 20, anchor=Anchor(1, Vec(33, -235)))
        self.turnLabel = Label("Turn", 20, anchor=Anchor(1, Vec(33, -30)))
        self.turnText = TurnText(size=20, anchor=Anchor(1, Vec(33, -55)))
        self.playerMoneyLabel = Label("Money", 20, anchor=Anchor(1, Vec(33, -125)))
        self.playerMoneyText = PlayerMoneyText(
            player, anchor=Anchor(1, Vec(33, -150)), size=20
        )
        self.endTurnButton = EndTurnButton(anchor=Anchor(1, Vec(37, -460)))
        self.techTreeButton = TechTreeButton(anchor=Anchor(1, Vec(37, -340)))
        super().__init__(
            [
                self.background,
                self.playerMoneyLabel,
                self.playerMoneyText,
                self.endTurnButton,
                self.techTreeButton,
                self.turnLabel,
                self.turnText,
                self.roadCountLabel,
                self.roadCountText,
            ],
            **kwargs,
        )
        self.setZLayer(10)

    def setTurn(self, turn: int):
        self.turnText.setTurn(turn)

    def changePlayer(self, player: Player):
        self.playerMoneyText.player = player

    def callSignalAny(self, signalName: str, **kwargs):
        match signalName:
            case "endTurn":
                assert isinstance(self.parent, DrawObject)
                self.parent.callSignalAny("endTurn")
            case "toggleTechTree":
                assert isinstance(self.parent, DrawObject)
                self.parent.callSignalAny("toggleTechTree")


class ReadyScreen(Button):
    def __init__(self, **kwargs):
        self.background = Polygon(
            [Vec(-3000, -3000), Vec(-3000, 3000), Vec(3000, 3000), Vec(3000, -3000)],
            anchor=Anchor(),
            color="black",
        )
        self.label = Label("", size=30, color="white")
        super().__init__([self.background, self.label])
        self.setZLayer(20)
        self.done = False
        self.delayTimer = getTime()

    def reset(self, name, color):
        self.label.text = f"{name} GET READY!"
        self.label.color = color
        self.label.anchor.center = Vec(app.width / 2, app.height / 2)
        self.anchor.opacity = 1
        self.done = False
        self.currentAnimation = None
        self.delayTimer = getTime()

    def fading(self):
        if self.currentAnimation == None:
            return False
        return self.currentAnimation.getProgress() < 1

    def callSignalPress(self, x, y):
        if getTime() - self.delayTimer < 0.5:
            return
        if not self.done:
            self.currentAnimation = FadeAnimation(self, getTime(), getTime() + 0.5)
            self.done = True


def showMenu(menu: SummonMenu):
    menu.anchor.center -= Vec(0, 100)
    LinearAnimation(menu, getTime(), getTime() + 0.3, Vec(0, 100))


class TitleButton(Button):
    def __init__(self, id: str, **kwargs):
        self.id = id
        self.hitbox = Polygon(
            [Vec(-110, -40), Vec(110, -40), Vec(110, 40), Vec(-110, 40)],
            Anchor(opacity=0),
        )
        super().__init__([self.hitbox], **kwargs)

    def callSignalPress(self, x, y):
        self.callSignalAny("Title", id=self.id)


class MainTitle(DrawObject):
    def __init__(self, **kwargs):
        self.startButton = TitleButton("start", anchor=Anchor(1, Vec(0, -60)))
        self.guideButton = TitleButton("guide", anchor=Anchor(1, Vec(0, -180)))
        self.mainTitile = Image("assests/title_screen.png", align="center")
        super().__init__(
            [self.startButton, self.guideButton, self.mainTitile], **kwargs
        )


class TitleScreen(DrawObject):
    def __init__(self, **kwargs):
        intro_sound = Sound(
            "assests/intro_earrape.mp3"
            if random.randint(0, 10) == 1
            else "assests/intro.mp3"
        )
        intro_sound.play()
        self.leftchar = Image(
            "assests/sword_0_0.png",
            anchor=Anchor(2, Vec(0, app.height / 2)),
            align="center",
        )
        self.rightchar = Image(
            "assests/engineer_1_2.png",
            anchor=Anchor(2, Vec(app.width, app.height / 2)),
            align="center",
        )
        self.mainTitile = MainTitle(
            anchor=Anchor(1, Vec(app.width / 2, app.height + 300))
        )
        LinearAnimation(self.leftchar, getTime() + 2, getTime() + 3, Vec(200, 0))
        LinearAnimation(self.rightchar, getTime() + 2, getTime() + 3, Vec(-200, 0))
        LinearAnimation(self.mainTitile, getTime() + 2, getTime() + 3, Vec(0, -600))
        super().__init__([self.leftchar, self.rightchar, self.mainTitile], **kwargs)


class WinTitle(DrawObject):
    def __init__(self, playerName: str, color: str, **kwargs):
        self.label = Label(
            f"{playerName} Won!", size=40, color=color, anchor=Anchor(1, Vec(0, 120))
        )
        self.backButton = TitleButton("back", anchor=Anchor(1, Vec(0, -60)))
        self.winTitle = Image("assests/win_screen.png", align="center")
        super().__init__([self.backButton, self.winTitle, self.label], **kwargs)
        self.setZLayer(20)
