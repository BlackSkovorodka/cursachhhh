from .artifacts import ARTIFACTS_TIER_1, ARTIFACTS_TIER_2, ARTIFACTS_TIER_3

import random

class Player:
    def __init__(self, name, gender):
        self.name = name
        self.gender = gender
        self.health = 100
        self.max_health = 100
        self.attack = 25
        self.potion = 1
        self.gold = 0
        self.artifacts = []  # Инвентарь для артефактов
        self.found_artifacts = []  # Названия найденных артефактов
        self.level = 1
        self.levels_gained = 0

    def level_up(self):
        """Повышение уровня с бонусами к характеристикам"""
        self.level += 1
        self.levels_gained += 1

        # Бонусы за уровень
        health_bonus = 40
        attack_bonus = 15

        self.max_health += health_bonus
        self.base_attack += attack_bonus

        # Восстанавливаем здоровье и пересчитываем общую атаку
        self.health = self.max_health
        self._recalculate_attack()

        return health_bonus, attack_bonus

    def is_alive(self):
        return self.health > 0

    def take_damage(self, damage):
        self.health -= damage
        if self.health < 0:
            self.health = 0

    def heal(self):
        if self.potion > 0:
            heal_amount = 50
            self.health = min(self.health + heal_amount, self.max_health)
            self.potion -= 1
            return heal_amount
        return 0

    def add_loot(self, gold, potion):
        self.gold += gold
        self.potion += potion

    def add_artifact(self, artifact):
        if artifact.name not in self.found_artifacts:
            self.artifacts.append(artifact)
            self.found_artifacts.append(artifact.name)
            # При надевании артефакта сразу применяем его бонусы
            self.max_health += artifact.health_bonus
            self.attack += artifact.attack_bonus
            # Восстанавливаем здоровье если увеличили максимум
            self.health = min(self.health, self.max_health)
            return True
        return False

    def sell_artifact(self, artifact_index):
        """Продает артефакт и возвращает его стоимость"""
        if 0 <= artifact_index < len(self.artifacts):
            artifact = self.artifacts.pop(artifact_index)
            # Убираем бонусы артефакта
            self.max_health -= artifact.health_bonus
            self.attack -= artifact.attack_bonus
            # Не даем здоровью уйти ниже 1
            self.health = max(1, self.health)
            self.health = min(self.health, self.max_health)
            return artifact.gold_value
        return 0

    def get_artifacts_list(self):
        """Возвращает список артефактов для отображения"""
        if not self.artifacts:
            return "У вас нет артефактов"

        result = "🎒 Ваши артефакты:\n"
        for i, artifact in enumerate(self.artifacts, 1):
            bonuses = []
            if artifact.health_bonus > 0:
                bonuses.append(f"❤️ +{artifact.health_bonus}")
            if artifact.attack_bonus > 0:
                bonuses.append(f"⚔️ +{artifact.attack_bonus}")
            result += f"{i}. {artifact.name} ({', '.join(bonuses)}) - 💰{artifact.gold_value}\n"
        return result

    def get_stats(self):
        """Возвращает строку со статистикой игрока"""
        total_health_bonus = sum(art.health_bonus for art in self.artifacts)
        total_attack_bonus = sum(art.attack_bonus for art in self.artifacts)

        return (f"🧙 {self.name} ({'М' if self.gender == 'М' else 'Ж'})\n"
                f"❤️ Здоровье: {self.health}/{self.max_health} (+{total_health_bonus})\n"
                f"⚔️ Атака: {self.attack} (+{total_attack_bonus})\n"
                f"💰 Золото: {self.gold}\n"
                f"🧪 Зелья: {self.potion}\n"
                f"🎒 Артефакты: {len(self.artifacts)}/{self.get_total_artifacts()}\n"
                f"📊 Уровень: {self.level}")

    def get_total_artifacts(self):
        """Возвращает общее количество артефактов для текущего прогресса"""
        if self.level <= 1:
            return len(ARTIFACTS_TIER_1)
        elif self.level == 2:
            return len(ARTIFACTS_TIER_1) + len(ARTIFACTS_TIER_2)
        else:
            return len(ARTIFACTS_TIER_1) + len(ARTIFACTS_TIER_2) + len(ARTIFACTS_TIER_3)