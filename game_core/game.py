import random

from .player import Player
from .rooms import RoomFactory
from .artifacts import ARTIFACTS_TIER_1, ARTIFACTS_TIER_2, ARTIFACTS_TIER_3  # Добавляем импорт артефактов


class Game:
    _instance = None
    player = None
    current_room = None
    game_is_running = False
    current_floor = 1
    current_room_number = 0
    total_rooms_per_floor = 10

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(Game, cls).__new__(cls)
        return cls._instance

    def start_new_game(self, player_name, gender):
        self.player = Player(player_name, gender)
        self.current_floor = 1
        self.current_room_number = 0
        self.game_is_running = True
        self.next_room()

    def next_room(self):
        """Переход в следующую комнату"""
        self.current_room_number += 1
        bonus_msg = ""  # Инициализируем переменную

        # Если прошли все комнаты на этаже
        if self.current_room_number > self.total_rooms_per_floor:
            self.current_floor += 1
            self.current_room_number = 1

            # Награда за завершение этажа
            reward_gold = 100 * (self.current_floor - 1)  # Исправлено: current_floor - 1
            reward_potions = 3
            attack_bonus = 5  # Добавляем определение переменной!

            self.player.gold += reward_gold
            self.player.potion += reward_potions

            # Добавляем бонус к атаке
            if hasattr(self.player, 'permanent_attack_bonus'):
                self.player.permanent_attack_bonus += attack_bonus
            if hasattr(self.player, 'attack'):
                self.player.attack += attack_bonus

            bonus_msg = f"\n🎉 Вы завершили {self.current_floor - 1} этаж!"
            bonus_msg += f"\nНаграда: {reward_gold}💰 золота и {reward_potions}🧪 зелий"
            bonus_msg += f"\n⚔️ +{attack_bonus} к атаке"
            bonus_msg += f"\n❤️ Здоровье полностью восстановлено!"

            # Восстанавливаем здоровье
            self.player.health = self.player.max_health

            # Проверяем, собраны ли все артефакты предыдущего этажа
            if self.current_floor <= 4:  # До 4 этажа включительно
                tier_artifacts = []
                if self.current_floor == 2:
                    tier_artifacts = ARTIFACTS_TIER_1
                elif self.current_floor == 3:
                    tier_artifacts = ARTIFACTS_TIER_1 + ARTIFACTS_TIER_2
                elif self.current_floor == 4:
                    tier_artifacts = ARTIFACTS_TIER_1 + ARTIFACTS_TIER_2 + ARTIFACTS_TIER_3

                found_count = sum(1 for art in tier_artifacts if art.name in self.player.found_artifacts)
                total_count = len(tier_artifacts)

                bonus_msg += f"\n🔍 Найдено артефактов: {found_count}/{total_count}"

                if found_count == total_count:
                    bonus_msg += f"\n🏆 Вы собрали все артефакты {self.current_floor - 1} этажа!"
                    # Дополнительная награда за полную коллекцию
                    collection_bonus = 50 * (self.current_floor - 1)
                    self.player.gold += collection_bonus
                    bonus_msg += f"\n💰 Бонус за коллекцию: +{collection_bonus} золота"

        # Генерируем новую комнату с учетом игрока
        self.current_room = RoomFactory.generate_room(
            self.current_floor,
            self.current_room_number,
            self.total_rooms_per_floor,
            self.player
        )

        return bonus_msg

    def get_progress(self):
        """Возвращает строку с прогрессом"""
        floor_emoji = "❶❷❸"[self.current_floor - 1] if self.current_floor <= 3 else str(self.current_floor)
        return f"Этаж {floor_emoji}: {self.current_room_number}/{self.total_rooms_per_floor} комнат"

    def get_player_stats(self):
        stats = self.player.get_stats()
        progress = self.get_progress()

        # Добавляем информацию о артефактах текущего этажа
        if self.current_floor == 1:
            current_tier = ARTIFACTS_TIER_1
            tier_name = "1 этажа"
        elif self.current_floor == 2:
            current_tier = ARTIFACTS_TIER_2
            tier_name = "2 этажа"
        elif self.current_floor >= 3:
            current_tier = ARTIFACTS_TIER_3
            tier_name = "3 этажа"
        else:
            current_tier = []
            tier_name = "текущего этажа"

        found_in_tier = sum(1 for art in current_tier if art.name in self.player.found_artifacts)
        total_in_tier = len(current_tier)

        artifacts_info = f"📦 Артефакты {tier_name}: {found_in_tier}/{total_in_tier}"

        return f"{stats}\n\n{progress}\n{artifacts_info}"

    def is_final_boss(self):
        """Проверяет, является ли текущая комната финальным боссом"""
        return self.current_floor == 3 and self.current_room_number == self.total_rooms_per_floor

    def sell_artifact(self, artifact_index):
        """Продает артефакт игрока"""
        return self.player.sell_artifact(artifact_index)

    def get_artifacts_list(self):
        """Возвращает список артефактов игрока"""
        return self.player.get_artifacts_list()

    def has_artifacts_to_sell(self):
        """Проверяет, есть ли артефакты для продажи"""
        return len(self.player.artifacts) > 0