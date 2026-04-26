import random

class Artifact:
    def __init__(self, name, description, health_bonus=0, attack_bonus=0, gold_value=0):
        self.name = name
        self.description = description
        self.health_bonus = health_bonus
        self.attack_bonus = attack_bonus
        self.gold_value = gold_value  # Стоимость при продаже


# Первая ступень артефактов (1 этаж)

ARTIFACTS_TIER_1 = [
    Artifact("Меч воина", "Острый как бритва", attack_bonus=10, gold_value=30),
    Artifact("Щит защитника", "Прочный щит", health_bonus=20, gold_value=25),
    Artifact("Амулет здоровья", "Дарует жизненные силы", health_bonus=15, attack_bonus=5, gold_value=40),
    Artifact("Сапоги скорости", "Повышают ловкость", attack_bonus=8, gold_value=20)
]

# Вторая ступень артефактов (2 этаж)

ARTIFACTS_TIER_2 = [
    Artifact("Меч резни", "С его помощью пролили много крови", attack_bonus=25, gold_value=75),
    Artifact("Шлем солдата", "Простой шлем, но надежно защищает голову", health_bonus=20, gold_value=50),
    Artifact("Кольцо силы", "Надев его, вы наполняетесь силой", health_bonus=10, attack_bonus=15, gold_value=60)
]

# Третья ступень артефактов (3 этаж)

ARTIFACTS_TIER_3 = [
    Artifact("Королевский меч", "Клинок настоящего воина", attack_bonus=55, gold_value=150),
    Artifact("Королевский щит", "Некогда принадлежал искателю святого грааля", health_bonus=50, gold_value=120),
    Artifact("Шлем рыцаря", "Надёжный латный шлем", health_bonus=40, gold_value=100),
    Artifact("Амулет святого рыцаря", "Идеально для уничтожения нечисти", health_bonus=15, attack_bonus=25,
             gold_value=130),
    Artifact("Сапоги рыцаря", "Прочные латы хорошо защищают и поднимают боевой дух", health_bonus=25, attack_bonus=20,
             gold_value=110)
]

RUNES = {
    "health_rune": Artifact("Руна здоровья", "Увеличивает максимальное здоровье", health_bonus=75, gold_value=400),
    "attack_rune": Artifact("Руна атаки", "Увеличивает силу атаки", attack_bonus=40, gold_value=550)
}


def get_artifact_for_floor(floor, found_artifacts):
    """Возвращает случайный артефакт для этажа, который еще не найден"""
    if floor == 1:
        available_artifacts = [a for a in ARTIFACTS_TIER_1 if a.name not in found_artifacts]
    elif floor == 2:
        available_artifacts = [a for a in ARTIFACTS_TIER_2 if a.name not in found_artifacts]
    elif floor == 3:
        available_artifacts = [a for a in ARTIFACTS_TIER_3 if a.name not in found_artifacts]
    else:
        return None

    if available_artifacts:
        return random.choice(available_artifacts)
    return None