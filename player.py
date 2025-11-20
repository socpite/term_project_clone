class Player:
    def __init__(self, money: int, width: int, height: int):
        self.money = money
        self.vision = [[False for _ in range(width)] for _ in range(height)]

