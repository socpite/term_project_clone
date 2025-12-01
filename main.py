from cmu_graphics import app, runApp, shape_logic, getImageSize, Sound
from root import Root
from animation import Animation
from classes import Anchor
import logging
import os

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.DEBUG)

app.sprites = {
    i: [
        shape_logic.loadImageFromStringReference(os.path.join("assests", i)),
        (getImageSize(os.path.join("assests", i))),
    ]
    for i in os.listdir("assests")
    if i.endswith(".png")
}


def onAppStart(app):
    print("Hi")
    app.setMaxShapeCount(100000)
    app.stepsPerSecond = 60
    app.newDrag = None
    app.count = 0
    app.game = Root()


def redrawAll(app):
    game: Root = app.game
    game.draw(Anchor(), isRoot=True)


def onMousePress(app, x, y):
    game: Root = app.game
    game.checkHitAllButtonsPress(x, app.height - y, Anchor())
    game.onMousePress(x, app.height - y)


def onMouseRelease(app, x, y):
    game: Root = app.game
    game.checkHitAllButtonsRelease(x, app.height - y, Anchor())


def onMouseDrag(app, x, y):
    app.newDrag = (x, y)


def onKeyHold(app, keys):
    game: Root = app.game
    game.onKeyHold(keys)


def onStep(app):
    game: Root = app.game
    app.count += 1
    if app.newDrag != None:
        game.onMouseDrag(app.newDrag[0], app.height - app.newDrag[1])
        app.newDrag = None
    Animation.globalProcessAll()


runApp(1200, 800)
