from cmu_graphics import *
import logging
from dataclasses import dataclass
from cmu_graphics.shape_logic import RGB
import math
from typing import Tuple, Any
from abc import abstractmethod, ABC

logger = logging.getLogger(__name__)

import time

EPS = 0.0000001

START_TIME = time.perf_counter()

TEAM_COLORS = ["aqua", "red"]


def getTime():
    return time.perf_counter() - START_TIME


class Vec:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def __add__(self, other: "Vec") -> "Vec":
        return Vec(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Vec") -> "Vec":
        return Vec(self.x - other.x, self.y - other.y)

    def __mul__(self, other: float) -> "Vec":
        return Vec(self.x * other, self.y * other)

    def __truediv__(self, other: float) -> "Vec":
        return Vec(self.x / other, self.y / other)

    def __repr__(self):
        return f"{(self.x, self.y)}"

    def cross(self, other: "Vec") -> float:
        return self.x * other.y - self.y * other.x

    def dist(self) -> float:
        return (self.x**2 + self.y**2) ** 0.5

    def rotate(self, angle: float) -> "Vec":
        return Vec(
            self.x * math.cos(angle) - self.y * math.sin(angle),
            self.x * math.sin(angle) + self.y * math.cos(angle),
        )

    def normalize(self, dist: float = 1) -> "Vec":
        return self * dist / self.dist()

    def getAngle(self) -> float:
        if self.x == 0:
            if self.y >= 0:
                return math.pi / 2
            return 3 * math.pi / 2
        if self.x >= 0 and self.y >= 0:
            return math.atan(self.y / self.x)
        elif self.x <= 0 and self.y >= 0:
            return math.atan(self.y / self.x) + math.pi
        elif self.x <= 0 and self.y <= 0:
            return math.atan(self.y / self.x) + math.pi
        else:
            return math.atan(self.y / self.x) + math.pi * 2


print(Vec(1, 1).getAngle())
print(Vec(-1, 1).getAngle())
print(Vec(-1, -1).getAngle())
print(Vec(1, -1).getAngle())


@dataclass
class Anchor:
    def __init__(
        self,
        scale: float = 1.0,
        center: Vec = Vec(0, 0),
        rotation: float = 0,
        opacity: float = 1.0,
    ):
        self.scale = scale
        self.center = center
        self.rotation = rotation
        self.opacity = opacity

    def apply(self, other: "Anchor") -> "Anchor":
        return Anchor(
            self.scale * other.scale,
            self.center + other.center * self.scale,
            self.rotation + other.rotation,
            self.opacity * other.opacity,
        )

    def __repr__(self):
        return f"<anchor scale:{self.scale}, center:{self.center}, rotation:{self.rotation}, opacity:{self.opacity}"

    def applyVec(self, other: Vec) -> Vec:
        res = other.rotate(self.rotation)
        res *= self.scale
        res += self.center
        return res


class Shape(ABC):
    def __init__(
        self,
        anchor: Anchor | None = None,
        color: RGB | str | None = None,
        borderColor: RGB | str | None = None,
        borderWidth: float = 2,
        hidden: bool = False,
        parent: "DrawObject | None" = None,
        zLayer: int = 0,
        name: str = "",
    ):
        self.anchor: Anchor = anchor if isinstance(anchor, Anchor) else Anchor()
        self.color = color
        self.borderColor = borderColor
        self.borderWidth = borderWidth
        self.hidden = hidden
        self.parent = parent
        self.zLayer = zLayer
        self.name = name

    def draw(self, anchor: Anchor) -> list[Tuple["Shape", Anchor]]:
        if self.hidden:
            return []
        newAnchor = anchor.apply(self.anchor)
        return [(self, newAnchor)]

    def detatch(self):
        assert isinstance(self.parent, DrawObject)
        self.parent.popExact(self)

    @abstractmethod
    def _draw(self, anchor: Anchor):
        pass

    def changeColor(self, color: RGB | str):
        self.color = color

    @abstractmethod
    def checkInside(self, x, y, anchor: Anchor) -> bool:
        logger.warning("Warning: checkInside not implemented")
        return False


class Polygon(Shape):
    def __init__(
        self,
        vertices: list[Vec],
        anchor,
        color: RGB | str | None = RGB(0, 0, 0),
        borderColor: RGB | str | None = RGB(0, 0, 0),
        borderWidth: float = 2,
        hidden: bool = False,
        parent: "DrawObject | None" = None,
        zLayer: int = 0,
    ):
        super().__init__(
            anchor, color, borderColor, borderWidth, hidden, parent, zLayer
        )
        self.vertices = vertices

    def _flatten(self, anchor: Anchor) -> list[float]:
        ls = []
        for value in self.vertices:
            value = anchor.applyVec(value)
            ls.append(value.x)
            ls.append(app.height - value.y)
        return ls

    def _draw(self, anchor: Anchor):
        ls = self._flatten(anchor)
        drawPolygon(
            *ls,
            fill=self.color,
            opacity=max(0, anchor.opacity * 100),
            border=self.borderColor,
            borderWidth=self.borderWidth * anchor.scale,
        )

    def changeColor(self, color: RGB | str):
        self.color = color

    def checkInside(self, x, y, anchor):
        newAnchor = anchor.apply(self.anchor)
        ls = [newAnchor.applyVec(x) for x in self.vertices]
        position = Vec(x, y)
        numVertices = len(self.vertices)
        ccw = [
            (position - ls[i]).cross(position - ls[(i + 1) % numVertices])
            for i in range(numVertices)
        ]
        return max(ccw) < 0 or min(ccw) > 0


class Oval(Shape):
    def __init__(
        self,
        position: Vec,
        width: float,
        height: float,
        anchor: Anchor | None = None,
        color: RGB | str | None = RGB(0, 0, 0),
        borderColor: RGB | str | None = None,
        borderWidth: float = 2,
        hidden: bool = False,
        parent: "DrawObject | None" = None,
        zLayer: int = 0,
    ):
        super().__init__(
            anchor, color, borderColor, borderWidth, hidden, parent, zLayer
        )
        self.position = position
        self.width = width
        self.height = height
        self.borderWidth = borderWidth

    def _draw(self, anchor: Anchor):
        if self.hidden:
            return
        newAnchor = anchor
        position = newAnchor.applyVec(self.position)
        width = newAnchor.scale * self.width
        height = newAnchor.scale * self.height
        drawOval(
            position.x,
            app.height - position.y,
            width,
            height,
            fill=self.color,
            opacity=max(0, (anchor.opacity * 100)),
            border=self.borderColor,
            borderWidth=self.borderWidth * newAnchor.scale,
            rotateAngle=math.degrees(newAnchor.rotation),
        )

    def checkInside(self, x, y, anchor: Anchor) -> bool:
        if self.hidden:
            return False
        position = anchor.applyVec(self.position)
        width = anchor.scale * self.width
        height = anchor.scale * self.height

        # TODO: Implement for rotated ovals too
        return (x - position.x) ** 2 / ((width / 2) ** 2) + (y - position.y) ** 2 / (
            (height / 2) ** 2
        ) - 1 < EPS


class Image(Shape):
    # Image will always be centered
    def __init__(
        self,
        url,
        width=None,
        height=None,
        position=None,
        anchor: Anchor | None = None,
        zLayer=0,
        name="Image",
        align="weird",
        **kwargs,
    ):
        super().__init__(anchor, zLayer=zLayer, name=name, **kwargs)
        self.url = url
        imgWidth, imgHeight = getImageSize(url)
        if width == None:
            width = imgWidth
        if height == None:
            height = imgHeight
        if position == None:
            if align == "center":
                position = Vec(-width / 2, height / 2)
            else:
                position = Vec(width / 2, height / 2)
        self.width = width
        self.height = height
        self.position = position

    def _draw(self, anchor: Anchor):
        position = anchor.applyVec(self.position)
        drawImage(
            self.url,
            position.x,
            app.height - position.y,
            width=self.width * anchor.scale,
            height=self.height * anchor.scale,
            opacity=math.ceil(anchor.opacity * 100),
            rotateAngle=-math.degrees(anchor.rotation),
        )

    def checkInside(self, x, y, anchor: Anchor):
        return False

    def changeColor(self, color: RGB | str):
        pass


class Label(Shape):
    def __init__(
        self,
        text: str,
        size=12,
        font="arial",
        bold=False,
        italic=False,
        position: Vec = Vec(0, 0),
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.text = text
        self.position = position
        self.size = size
        self.font = font
        self.bold = bold
        self.italic = italic

    def _draw(self, anchor: Anchor):
        position = anchor.applyVec(self.position)
        drawLabel(
            self.text,
            position.x,
            app.height - position.y,
            fill=self.color,
            border=self.borderColor,
            borderWidth=self.borderWidth,
            opacity=math.ceil(anchor.opacity * 100),
            rotateAngle=math.degrees(anchor.rotation),
            size=self.size * anchor.scale,
            font=self.font,
            bold=self.bold,
            italic=self.italic,
        )

    def checkInside(self, x, y, anchor: Anchor):
        return False

    def changeColor(self, color: RGB | str):
        pass


class DrawObject:
    def __init__(
        self,
        objects: list["DrawObject | Shape"],
        anchor: Anchor | None = None,
        name="DrawObject",
        hidden: bool = False,
        parent: "DrawObject | None" = None,
    ):
        self.objects = objects
        self.anchor: Anchor = anchor if anchor != None else Anchor()
        self.name = name
        self.hidden = hidden
        self.parent = parent
        for obj in objects:
            obj.parent = self

    def draw(self, anchor: Anchor, isRoot=False) -> list[Tuple[Shape, Anchor]]:
        if self.hidden:
            return []
        ls: list[Tuple[Shape, Anchor]] = []
        for obj in self.objects:
            ls.extend(obj.draw(anchor.apply(self.anchor)))

        if isRoot:
            ls.sort(key=lambda x: x[0].zLayer)
            # print("NUMBER OF SHAPES: ", len(ls))
            for shape, anchor in ls:
                shape._draw(anchor)

        return ls

    def setZLayer(self, val):
        for obj in self.objects:
            if isinstance(obj, Shape):
                obj.zLayer = val
            else:
                obj.setZLayer(val)

    def checkInside(self, x: float, y: float, anchor: Anchor) -> bool:
        for obj in self.objects:
            if obj.checkInside(x, y, anchor.apply(self.anchor)):
                return True
        return False

    def checkHitAllButtonsPress(self, x, y, anchor: Anchor):
        if self.hidden:
            return
        for obj in self.objects:
            if isinstance(obj, Button):
                obj.checkHitsPress(x, y, anchor.apply(self.anchor))
            if isinstance(obj, DrawObject):
                obj.checkHitAllButtonsPress(x, y, anchor.apply(self.anchor))

    def checkHitAllButtonsRelease(self, x, y, anchor: Anchor):
        if self.hidden:
            return
        for obj in self.objects:
            if isinstance(obj, Button):
                obj.checkHitsRelease(x, y, anchor.apply(self.anchor))
            if isinstance(obj, DrawObject):
                obj.checkHitAllButtonsRelease(x, y, anchor.apply(self.anchor))

    def changeColor(self, color: RGB | str):
        for obj in self.objects:
            obj.changeColor(color)

    def addObj(self, obj: "DrawObject | Shape | Image"):
        self.objects.append(obj)
        obj.parent = self

    def popType(self, t: type) -> bool:
        for i in range(len(self.objects)):
            if isinstance(self.objects[i], t):
                self.objects[i].parent = None
                self.objects.pop(i)
                return True
        return False

    def popExact(self, obj):
        self.objects.remove(obj)

    def hasType(self, t: type) -> bool:
        for i in range(len(self.objects)):
            if isinstance(self.objects[i], t):
                return True
        return False

    def getType(self, t: type) -> "DrawObject | Shape | None":
        for i in range(len(self.objects)):
            if isinstance(self.objects[i], t):
                return self.objects[i]
        return None

    def detatch(self):
        assert isinstance(self.parent, DrawObject)
        self.parent.popExact(self)

    def callSignalAny(self, signalName: str, **kwargs) -> Any:
        if isinstance(self.parent, DrawObject):
            self.parent.callSignalAny(signalName, **kwargs)


class Line(Shape):
    def __init__(
        self,
        p1: Vec,
        p2: Vec,
        dashes: bool = False,
        arrowStart: bool = False,
        arrowEnd: bool = False,
        **kwargs,
    ):
        self.p1 = p1
        self.p2 = p2
        self.dashes = dashes
        self.arrowStart = arrowStart
        self.arrowEnd = arrowEnd
        super().__init__(**kwargs)

    def _draw(self, anchor: Anchor):
        p1 = anchor.applyVec(self.p1)
        p2 = anchor.applyVec(self.p2)
        drawLine(
            p1.x,
            app.height - p1.y,
            p2.x,
            app.height - p2.y,
            fill=self.color,
            lineWidth=self.borderWidth,
            dashes=self.dashes,
            arrowStart=self.arrowStart,
            arrowEnd=self.arrowEnd,
        )

    def checkInside(self, x, y, anchor: Anchor):
        return False


class Button(DrawObject):
    def checkHitsPress(self, x: float, y: float, anchor: Anchor):
        if self.hidden:
            return
        if self.checkInside(x, y, anchor):
            self.callSignalPress(x, y)

    def checkHitsRelease(self, x: float, y: float, anchor: Anchor):
        if self.hidden:
            return
        if self.checkInside(x, y, anchor):
            self.callSignalRelease(x, y)

    def callSignalPress(self, x, y):
        pass

    def callSignalRelease(self, x, y):
        pass
