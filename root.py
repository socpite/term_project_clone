from classes import DrawObject, Image, Anchor, Vec, getTime
from cmu_graphics import app
from game import Game
from hud import TitleScreen, WinTitle
from animation import LinearAnimation
import webbrowser


class Root(DrawObject):
    def __init__(self, **kwargs):
        self.game: Game | None = None
        self.win: WinTitle | None = None
        self.titleScreen = TitleScreen()
        self.background = Image(
            "assests/background.png", anchor=Anchor(5, Vec(-2000, 300))
        )
        super().__init__([self.background, self.titleScreen], **kwargs)

    def callSignalAny(self, signalName: str, **kwargs):
        if signalName == "playerWin":
            self.win = WinTitle(
                kwargs.get("playerName", "A"),
                kwargs.get("color", "aqua"),
                anchor=Anchor(1, Vec(app.width / 2, app.height + 300)),
            )
            LinearAnimation(self.win, getTime(), getTime() + 0.5, Vec(0, -600))
            self.addObj(self.win)

        if signalName == "Title":
            if kwargs.get("id", None) == "start":
                self.popType(TitleScreen)
                self.game = Game()
                self.addObj(self.game)
            elif kwargs.get("id", None) == "guide":
                webbrowser.open(
                    "https://hackmd.io/@socpite/H1SFKM9Zbl", new=0, autoraise=True
                )
            elif kwargs.get("id", None) == "back":
                self.popType(Game)
                self.game.loop.pause()
                self.titleScreen = TitleScreen()
                self.addObj(self.titleScreen)
                self.popType(WinTitle)

    def onMousePress(self, x, y):
        if self.game != None:
            self.game.onMousePress(x, y)

    def onMouseDrag(self, x, y):
        if self.game != None:
            self.game.onMouseDrag(x, y)

    def onKeyHold(self, keys: str):
        if self.game != None:
            self.game.onKeyHold(keys)
