import random

class Enemy:
    def __init__(self, name, health, attack, gold_reward):
        self.name = name
        self.health = health
        self.attack = attack
        self.gold_reward = gold_reward

    def is_alive(self):
        return self.health > 0

class Goblin(Enemy):
    def __init__(self):
        super().__init__(name="Гоблин", health=50, attack=15, gold_reward=50)

class Orc(Enemy):
    def __init__(self):
        super().__init__(name="Орк", health=120, attack=35, gold_reward=150)

class Ghoul(Enemy):
    def __init__(self):
        super().__init__(name="Гуль", health=200, attack=50, gold_reward=250)

class Dragon(Enemy):
    def __init__(self):
        super().__init__(name="Дракон", health=500, attack=80, gold_reward=10000)
        self.fire_attack = 50000

    def special_attack(self):
        return self.fire_attack if random.random() < 0.1 else self.attack