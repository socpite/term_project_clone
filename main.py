from cmu_graphics import runApp, app
from game import Game
from animation import Animation
import logging
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.DEBUG)


def onAppStart(app):
    print("Hi")
    app.setMaxShapeCount(100000)
    app.stepsPerSecond = 60
    app.newDrag = None
    app.count = 0
    app.game = Game()

def redrawAll(app):
    game: Game = app.game
    game.draw(isRoot=True)

def onMousePress(app, x, y):
    game: Game = app.game
    game.checkHitAllButtonsPress(x, app.height - y)
    game.onMousePress(x, app.height - y)

def onMouseRelease(app, x, y):
    game: Game = app.game
    game.checkHitAllButtonsRelease(x, app.height - y)

def onMouseDrag(app, x, y):
    app.newDrag = (x, y)

def onKeyHold(app, keys):
    game:Game = app.game
    game.onKeyHold(keys)

def onStep(app):
    game: Game = app.game
    app.count += 1
    if app.newDrag != None:
        game.onMouseDrag(app.newDrag[0], app.height - app.newDrag[1])
        app.newDrag = None
    Animation.globalProcessAll()

runApp(600, 600)
