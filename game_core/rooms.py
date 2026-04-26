import random
from abc import ABC, abstractmethod
from .enemy import Enemy, Goblin, Orc, Ghoul, Dragon
from .artifacts import get_artifact_for_floor


class Room(ABC):
    @abstractmethod
    def enter(self, player):
        pass

    def get_actions(self):
        pass


class EnemyRoom(Room):
    def __init__(self, enemy, floor, player):  # Добавляем player как параметр
        self.enemy = enemy
        self.ran_away = False
        self.enemy_defeated = False
        self.floor = floor
        self.has_artifact = random.random() < 0.5
        self.artifact = None
        self.artifact_added = False
        if self.has_artifact:
            self.artifact = get_artifact_for_floor(floor, player.found_artifacts)  # Используем переданного player

    def enter(self, player):
        if self.ran_away or not self.enemy.is_alive():
            self.enemy_defeated = True
            player.add_loot(self.enemy.gold_reward, 0)
            message = f"Вы победили {self.enemy.name} и получили {self.enemy.gold_reward} золота!"

            if self.has_artifact and self.artifact and not self.artifact_added:
                if player.add_artifact(self.artifact):
                    message += f"\n🎁 Вы также нашли артефакт: {self.artifact.name}!"
                    self.artifact_added = True
                else:
                    message += f"\n💰 Вместо артефакта вы нашли {self.artifact.gold_value} золота!"
                    player.gold += self.artifact.gold_value

            return message
        else:
            return f"Вы встретили {self.enemy.name}! (❤️ {self.enemy.health} ⚔️ {self.enemy.attack})"

    def get_actions(self):
        if self.enemy.is_alive() and not self.ran_away:
            return [["⚔️ Атаковать", "🏃 Попытаться сбежать", "🧪 Использовать зелье"]]
        else:
            return [["🚶 Идти дальше"]]


class TreasureRoom(Room):
    def __init__(self, floor, player):  # Добавляем player как параметр
        self.looted = False
        self.gold = random.randint(20, 50)
        self.potion = random.randint(0, 2)
        self.floor = floor
        self.has_artifact = random.random() < 0.6
        self.artifact = None
        if self.has_artifact:
            self.artifact = get_artifact_for_floor(floor, player.found_artifacts)  # Используем переданного player

    def enter(self, player):
        if not self.looted:
            player.add_loot(self.gold, self.potion)
            loot_text = f"Вы нашли сундук! 🎉\nВнутри: {self.gold}💰 золота и {self.potion}🧪 зелий"

            if self.has_artifact and self.artifact:
                if player.add_artifact(self.artifact):
                    loot_text += f"\n🎁 И артефакт: {self.artifact.name}!\n{self.artifact.description}"
                else:
                    loot_text += f"\n💰 Вместо артефакта вы нашли {self.artifact.gold_value} золота!"
                    player.gold += self.artifact.gold_value

            self.looted = True
            return loot_text
        else:
            return "Сундук пуст. Нужно двигаться дальше."

    def get_actions(self):
        return [["🚶 Идти дальше"]]


class HealingSpringRoom(Room):
    def __init__(self, floor, player):  # Добавляем player как параметр
        self.used = False
        self.floor = floor
        self.has_artifact = random.random() < 0.5
        self.artifact = None
        if self.has_artifact:
            self.artifact = get_artifact_for_floor(floor, player.found_artifacts)  # Используем переданного player

    def enter(self, player):
        if not self.used:
            old_health = player.health
            player.health = player.max_health
            heal_amount = player.max_health - old_health
            self.used = True

            message = f"💧 Вы нашли исцеляющий источник! Вы восстановили {heal_amount} здоровья. ❤️ {player.health}/{player.max_health}"

            if self.has_artifact and self.artifact:
                if player.add_artifact(self.artifact):
                    message += f"\n🎁 Рядом с источником вы нашли артефакт: {self.artifact.name}!"
                else:
                    message += f"\n💰 Вместо артефакта вы нашли {self.artifact.gold_value} золота!"
                    player.gold += self.artifact.gold_value

            return message
        else:
            return "Источник иссяк. Нужно двигаться дальше."

    def get_actions(self):
        return [["🚶 Идти дальше"]]


class RoomFactory:
    @staticmethod
    def generate_room(level, room_number, total_rooms, player):
        # Финальный босс в последней комнате 3 этажа
        if level == 3 and room_number == total_rooms:
            return EnemyRoom(Dragon(), level, player)  # Передаем player

        # Веса комнат: враги, сокровища, источники
        room_type = random.choices(
            ['enemy', 'treasure', 'healing'],
            weights=[0.5, 0.3, 0.2],
            k=1
        )[0]

        if room_type == 'enemy':
            # Выбираем врага в зависимости от этажа
            if level == 1:
                enemy = Goblin()
            elif level == 2:
                enemy = Orc()
            elif level == 3:
                enemy = Ghoul()
            else:
                enemy_health = 30 + (15 * level)
                enemy_attack = 8 + (4 * level)
                gold_reward = 15 * level
                enemy = Enemy(f"Монстр Ур.{level}", enemy_health, enemy_attack, gold_reward)

            return EnemyRoom(enemy, level, player)  # Передаем player
        elif room_type == 'treasure':
            return TreasureRoom(level, player)  # Передаем player
        elif room_type == 'healing':
            return HealingSpringRoom(level, player)  # Передаем player