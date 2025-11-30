from classes import Oval, DrawObject, Label, Vec, Polygon, Anchor, Shape, Button, Line

class TechNode(Button):
    def __init__(self, name: str, cost: int, radius: float = 50, unlocked: bool = False, **kwargs):
        self.techLabel = Label(name)
        self.cost = cost
        self.costLabel = Label(str(cost) + "$", size=20, color="yellow", anchor=Anchor(1, Vec(radius, radius)))
        self.radius = radius
        self.unlocked = unlocked
        self.background = Oval(Vec(0, 0), radius*2, radius*2, color = "lightgreen" if unlocked else "aqua")
        super().__init__([self.background, self.techLabel, self.costLabel], name = name, **kwargs)

    def __repr__(self):
        return self.name
    
    def callSignalRelease(self, x, y):
        if self.unlocked:
            return
        assert isinstance(self.parent, TechTree)
        if self.parent.tryBuy(self.name, self.cost):
            self.background.color = "green"
            self.unlocked = True


ALL_TECHS = {
    "Climbing": {
        "dependencies": [],
        "cost": 5
        },
    "Mining": {
        "dependencies": ["Climbing"],
        "cost": 10
    },
    "Roads": {
        "dependencies": [],
        "cost": 5
    },
    "Engineer": {
        "dependencies": ["Roads"],
        "cost": 10
    },
    "Road Machine": {
        "dependencies": ["Engineer", "Mining"],
        "cost": 15
    },
    "Swords": {
        "dependencies": ["Mining"],
        "cost": 15
    },
    "Farming": {
        "dependencies": [],
        "cost": 10
    },
    "Lumber": {
        "dependencies": [],
        "cost": 15
    },
    "Tower": {
        "dependencies": ["Farming", "Lumber", "Mining"],
        "cost": 30,
    },
    "Combat I": {
        "dependencies": [],
        "cost": 15,
    },
    "Camel Riding": {
        "dependencies": ["Combat I"],
        "cost": 15
    },
    "Archery": {
        "dependencies": ["Combat I", "Lumber"],
        "cost": 30
    },
    "Combat II": {
        "dependencies": ["Combat I"],
        "cost": 30,
    },
    "Faisal": {
        "dependencies": ["Combat II"],
        "cost": 30
    },
    "Siege": {
        "dependencies": ["Archery", "Mining"],
        "cost": 20
    }
}

def getEdge(a: TechNode, b: TechNode):
    vec = b.anchor.center - a.anchor.center
    assert vec.dist() > a.radius + b.radius
    return Line(vec.normalize(a.radius), 
                vec.normalize(vec.dist() - b.radius), 
                color="white",
                arrowEnd=True,
                anchor = Anchor(1, a.anchor.center))


class TechTree(DrawObject):

    def __init__(self, **kwargs):
        dist = {x: 0 for x in ALL_TECHS}
        for _ in range(len(ALL_TECHS)):
            for x in ALL_TECHS:
                dist[x] = max([0] + [dist[y] + 1 for y in ALL_TECHS[x]["dependencies"]])
        self.background = Polygon([Vec(-3000, -3000), Vec(-3000, 3000), Vec(3000, 3000), Vec(3000, -3000)], Anchor())

        self.listByDist: list[list[TechNode]] = [[] for _ in range(max(dist.values()) + 1)]

        for tech in dist:
            i = dist[tech]
            j = len(self.listByDist[i])
            self.listByDist[i].append(
                TechNode(
                    tech, 
                    ALL_TECHS[tech]["cost"],
                    anchor=Anchor(1, Vec(100 + 150 * i, 100 + 150 * j)))
            )

        self.flatlist = [self.listByDist[i][j]
                          for i in range(len(self.listByDist))
                          for j in range(len(self.listByDist[i]))]

        self.edges = []
        self.player = None
        for techNode in self.flatlist:
            for techNodeB in self.flatlist:
                if techNodeB.name in ALL_TECHS[techNode.name]["dependencies"]:
                    self.edges.append(getEdge(techNodeB, techNode))
        self.lastOpen = 0

        super().__init__([self.background] + self.edges + self.flatlist, 
                         **kwargs)

    def tryBuy(self, techName: str, techCost: str) -> bool:
        for node in self.flatlist:
            if node.name in ALL_TECHS[techName]["dependencies"] and not node.unlocked:
                return False
        assert(isinstance(self.parent, DrawObject))
        return self.parent.callSignalAny("tryBuy", techName=techName, techCost=techCost)


class Player:
    def __init__(self, money: int, width: int, height: int, name: str):
        self.money = money
        self.techUnlocked = []
        self.name = name
        self.vision = [[False for _ in range(width)] for _ in range(height)]
        self.techTree = TechTree()
