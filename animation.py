from classes import DrawObject, Vec, Shape, Image
from cmu_graphics import app
from abc import ABC, abstractmethod
from classes import getTime, EPS


class Animation(ABC):
    allAnimations: list["Animation"] = []

    @staticmethod
    def globalProcessAll():
        Animation.allAnimations = [
            x for x in Animation.allAnimations if not x.processGlobal()
        ]

    def __init__(
        self,
        obj: DrawObject | Shape | Image,
        startTime: float = getTime(),
        endTime: float = getTime(),
    ):
        self.startTime = startTime
        self.endTime = endTime
        self.obj = obj
        self.lastProgress = 0
        Animation.allAnimations.append(self)

    def getProgress(self) -> float:
        currentTime = getTime()
        if currentTime < self.startTime:
            return 0
        if currentTime > self.endTime:
            return 1
        if self.endTime - self.startTime < EPS:
            return 0
        return (currentTime - self.startTime) / (self.endTime - self.startTime)

    def transFunc(self, x) -> float:
        return x

    def processGlobal(self) -> bool:
        newProgess = self.transFunc(self.getProgress())
        if 1 - self.lastProgress < EPS:
            return True
        if newProgess - self.lastProgress < EPS:
            return False
        self.process(newProgess - self.lastProgress)
        self.lastProgress = newProgess
        return False

    @abstractmethod
    def process(self, delta: float):
        pass


class LinearAnimation(Animation):
    def __init__(
        self,
        obj: DrawObject | Shape | Image,
        startTime: float = getTime(),
        endTime: float = getTime(),
        direction: Vec = Vec(0, 0),
    ):
        super().__init__(obj, startTime, endTime)
        self.direction = direction

    def process(self, delta):
        self.obj.anchor.center += self.direction * delta


class FadeAnimation(Animation):
    def process(self, delta):
        self.obj.anchor.opacity -= delta


class destroyAnimation(Animation):
    def process(self, delta):
        return

    def processGlobal(self) -> bool:
        newProgess = self.transFunc(self.getProgress())
        if 1 - self.lastProgress < EPS:
            if self.obj.parent != None:
                self.obj.detatch()
            return True
        if newProgess - self.lastProgress < EPS:
            return False
        self.process(newProgess - self.lastProgress)
        self.lastProgress = newProgess
        return False
