import telebot
import random
from telebot import types
from game_core.game import Game
from game_core.rooms import EnemyRoom, HealingSpringRoom

from game_core.artifacts import ARTIFACTS_TIER_1, ARTIFACTS_TIER_2, ARTIFACTS_TIER_3

from config import BOT_TOKEN
import random

bot = telebot.TeleBot(BOT_TOKEN)
game = Game()

# Хранит состояние пользователя
user_data = {}


@bot.message_handler(commands=['start'])
def start(message):
    # Сброс состояния при новом старте
    chat_id = message.chat.id
    if chat_id in user_data:
        del user_data[chat_id]

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("М")
    btn2 = types.KeyboardButton("Ж")
    markup.add(btn1, btn2)
    bot.send_message(chat_id, "Выберите пол Героя", reply_markup=markup)


@bot.message_handler(commands=['stats'])
def show_stats(message):
    try:
        if game.game_is_running and game.player:
            bot.send_message(message.chat.id, game.get_player_stats())
        else:
            bot.send_message(message.chat.id, "Игра не начата. Напишите /start")
    except Exception as e:
        print(f"Ошибка в show_stats: {e}")
        bot.send_message(message.chat.id, "Произошла ошибка при получении статистики")


@bot.message_handler(content_types=['text'])
def handle_text(message):
    try:
        chat_id = message.chat.id
        user_input = message.text

        if user_input == "/reset":
            if chat_id in user_data:
                del user_data[chat_id]
            bot.send_message(chat_id, "Игра сброшена. Напишите /start чтобы начать заново.")
            return
        # Обработка команды сброса

        # Этап 0: Выбор пола
        if user_input in ["М", "Ж"]:
            user_data[chat_id] = {'gender': user_input, 'state': 'waiting_for_name'}
            remove_keyboard = types.ReplyKeyboardRemove()

            gender_text = "Выбран мужской пол" if user_input == "М" else "Выбран женский пол"
            bot.send_message(chat_id, gender_text)
            bot.send_message(chat_id,
                             "Вы отправились в подземелье ради своих целей, какими бы они ни были. Оно таит в себе много опасностей. Как зовут столь отважного героя?",
                             reply_markup=remove_keyboard)

        # Этап 1: Ввод имени
        elif user_data.get(chat_id, {}).get('state') == 'waiting_for_name':
            user_data[chat_id]['name'] = user_input
            user_data[chat_id]['state'] = 'ready_for_action'

            # Запускаем игру!
            game.start_new_game(user_input, user_data[chat_id]['gender'])

            # Показываем кнопки действий
            action_markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            btn_dungeon = types.KeyboardButton("🏰 Войти в подземелье")
            btn_shop = types.KeyboardButton("🏪 Пойти в магазин")
            btn_stats = types.KeyboardButton("📊 Статистика")
            action_markup.add(btn_dungeon, btn_shop, btn_stats)

            welcome_msg = f"Отлично, {user_input}! Добро пожаловать в подземелье.\n\n"
            welcome_msg += game.get_player_stats()

            bot.send_message(chat_id, welcome_msg, reply_markup=action_markup)

        # Этап 2: Выбор действия после старта игры
        elif user_data.get(chat_id, {}).get('state') == 'ready_for_action':
            if user_input == "🏰 Войти в подземелье":
                user_data[chat_id]['state'] = 'in_dungeon'
                enter_dungeon(chat_id)
            elif user_input == "🏪 Пойти в магазин":
                user_data[chat_id]['state'] = 'in_shop'
                enter_shop(chat_id)
            elif user_input == "📊 Статистика":
                bot.send_message(chat_id, game.get_player_stats())
            else:
                bot.send_message(chat_id, "Пожалуйста, используйте кнопки")

        # Этап 3: Игрок в подземелье
        elif user_data.get(chat_id, {}).get('state') == 'in_dungeon':
            handle_dungeon_actions(chat_id, user_input)

        # Этап 4: Игрок в магазине
        elif user_data.get(chat_id, {}).get('state') == 'in_shop':
            handle_shop_actions(chat_id, user_input)

        # Этап 5: Продажа артефакта (выбор артефакта)
        elif user_data.get(chat_id, {}).get('state') == 'selling_artifact':
            # Обработка выбора артефакта для продажи
            if user_input == "↩️ Назад в магазин":
                enter_shop(chat_id)
                return

            # Проверяем есть ли артефакты
            if not hasattr(game.player, 'artifacts') or not game.player.artifacts:
                bot.send_message(chat_id, "❌ Артефакты закончились!")
                enter_shop(chat_id)
                return

            # Ищем выбранный артефакт по тексту кнопки (более гибкое сравнение)
            artifact_sold = False
            user_input_clean = user_input.strip()  # Убираем лишние пробелы

            for i, artifact in enumerate(game.player.artifacts):
                artifact_name = getattr(artifact, 'name', f'Артефакт {i + 1}')
                artifact_value = getattr(artifact, 'gold_value', 30)

                # Создаем несколько вариантов текста для сравнения
                btn_variants = [
                    f"{artifact_name} ({artifact_value} золота)",
                    f"{artifact_name}({artifact_value} золота)",
                    f"{artifact_name} ({artifact_value}золота)",
                    artifact_name  # Просто имя артефакта
                ]

                # Проверяем все варианты
                for btn_text in btn_variants:
                    if user_input_clean == btn_text.strip():
                        # Продаем выбранный артефакт
                        sold_artifact_name = getattr(artifact, 'name', 'Артефакт')

                        game.player.gold += artifact_value
                        game.player.artifacts.pop(i)

                        bot.send_message(chat_id, f"✅ Продан {sold_artifact_name} за {artifact_value} золота!\n"
                                                  f"📦 Осталось артефактов: {len(game.player.artifacts)}\n"
                                                  f"💰 Теперь у вас {game.player.gold} золота")
                        enter_shop(chat_id)
                        artifact_sold = True
                        break

                if artifact_sold:
                    break

            if not artifact_sold:
                # Попробуем найти по частичному совпадению
                for i, artifact in enumerate(game.player.artifacts):
                    artifact_name = getattr(artifact, 'name', f'Артефакт {i + 1}')
                    artifact_value = getattr(artifact, 'gold_value', 30)

                    if artifact_name in user_input_clean or str(artifact_value) in user_input_clean:
                        # Продаем артефакт
                        sold_artifact_name = getattr(artifact, 'name', 'Артефакт')

                        game.player.gold += artifact_value
                        game.player.artifacts.pop(i)

                        bot.send_message(chat_id, f"✅ Продан {sold_artifact_name} за {artifact_value} золота!\n"
                                                  f"📦 Осталось артефактов: {len(game.player.artifacts)}\n"
                                                  f"💰 Теперь у вас {game.player.gold} золota")
                        enter_shop(chat_id)
                        artifact_sold = True
                        break

            if not artifact_sold:
                bot.send_message(chat_id, "Пожалуйста, выберите артефакт из списка кнопок")

        # Игра завершена
        elif user_data.get(chat_id, {}).get('state') == 'game_completed':
            bot.send_message(chat_id, "Игра завершена. Напишите /start чтобы начать заново.")

        # Игра проиграна
        elif user_data.get(chat_id, {}).get('state') == 'game_over':
            bot.send_message(chat_id, "Вы погибли. Напишите /start чтобы начать заново.")

        # Если ни одно условие не подошло
        else:
            bot.send_message(chat_id, "Пожалуйста, используйте кнопки или напишите /start чтобы начать.")

    except Exception as e:
        print(f"Ошибка в handle_text: {e}")
        bot.send_message(message.chat.id, "Произошла ошибка. Попробуйте снова /start")

    def sell_artifact(chat_id):
        """Показ списка артефактов для продажи"""
        try:
            if not hasattr(game.player, 'artifacts') or not game.player.artifacts:
                bot.send_message(chat_id, "❌ У вас нет артефактов для продажи!")
                enter_shop(chat_id)
                return

            # Создаем клавиатуру с артефактами
            markup = types.ReplyKeyboardMarkup(row_width=1, resize_keyboard=True)

            # Добавляем кнопки для каждого артефакта (БЕЗ эмодзи 💰 в начале)
            for i, artifact in enumerate(game.player.artifacts):
                artifact_name = getattr(artifact, 'name', f'Артефакт {i + 1}')
                artifact_value = getattr(artifact, 'gold_value', 30)
                btn_text = f"{artifact_name} ({artifact_value} золота)"  # Убрали 💰
                markup.add(types.KeyboardButton(btn_text))

            markup.add(types.KeyboardButton("↩️ Назад в магазин"))

            message = "📦 Выберите артефакт для продажи:\n\n"
            for i, artifact in enumerate(game.player.artifacts):
                artifact_name = getattr(artifact, 'name', f'Артефакт {i + 1}')
                artifact_value = getattr(artifact, 'gold_value', 30)
                message += f"{i + 1}. {artifact_name} - {artifact_value} золота\n"

            bot.send_message(chat_id, message, reply_markup=markup)
            user_data[chat_id]['state'] = 'selling_artifact'

        except Exception as e:
            print(f"Ошибка в sell_artifact: {e}")
            bot.send_message(chat_id, "❌ Ошибка при выборе артефакта")
            enter_shop(chat_id)

def enter_dungeon(chat_id):
    """Начало подземелья"""
    try:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(types.KeyboardButton("🔍 Исследовать комнату"))
        markup.add(types.KeyboardButton("🏙️ Вернуться в город"))

        # Особое сообщение для финального босса
        if game.is_final_boss():
            msg = "🐉 Вы чувствуете могущественное присутствие... Это финальный босс - ДРАКОН! 🐉"
        else:
            msg = f"Вы на {game.get_progress()}. Темно и страшно..."

        bot.send_message(chat_id, msg, reply_markup=markup)
    except Exception as e:
        print(f"Ошибка в enter_dungeon: {e}")


def enter_shop(chat_id):
    """Вход в магазин"""
    try:
        # Создаем клавиатуру с ВСЕМИ кнопками
        markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)

        btn1 = types.KeyboardButton("🧪 Зелье лечения (20 золота)")
        btn2 = types.KeyboardButton("❤️ Руна здоровья (100 золота)")
        btn3 = types.KeyboardButton("⚔️ Руна атаки (150 золота)")
        btn4 = types.KeyboardButton("💰 Продать артефакт")
        btn5 = types.KeyboardButton("🏙️ Вернуться в город")

        # Добавляем все кнопки в правильном порядке
        markup.add(btn1, btn2, btn3)
        markup.add(btn4, btn5)

        # Формируем сообщение с информацией
        message = f"🏪 Лавка торговца:\n"
        message += f"🧪 Зелье лечения - 20 золота (+30 HP)\n"
        message += f"❤️ Руна здоровья - 100 золота (+25 HP)\n"
        message += f"⚔️ Руна атаки - 150 золота (+10 атаки)\n\n"
        message += f"💰 Ваше золото: {game.player.gold}\n"
        message += f"🧪 Зелья лечения: {game.player.potion}\n"
        message += f"📦 Артефакты: {len(game.player.artifacts)}\n\n"
        message += f"Выберите действие:"

        bot.send_message(chat_id, message, reply_markup=markup)
        user_data[chat_id]['state'] = 'in_shop'

    except Exception as e:
        print(f"Ошибка в enter_shop: {e}")
        bot.send_message(chat_id, "❌ Ошибка при входе в магазин")


def sell_artifact(chat_id):
    """Показ списка артефактов для продажи"""
    try:
        if not hasattr(game.player, 'artifacts') or not game.player.artifacts:
            bot.send_message(chat_id, "❌ У вас нет артефактов для продажи!")
            enter_shop(chat_id)
            return

        # Создаем клавиатуру с артефактами
        markup = types.ReplyKeyboardMarkup(row_width=1, resize_keyboard=True)

        # Добавляем кнопки для каждого артефакта
        for i, artifact in enumerate(game.player.artifacts):
            artifact_name = getattr(artifact, 'name', f'Артефакт {i + 1}')
            artifact_value = getattr(artifact, 'gold_value', 30)
            btn_text = f"💰 {artifact_name} ({artifact_value} золота)"
            markup.add(types.KeyboardButton(btn_text))

        markup.add(types.KeyboardButton("↩️ Назад в магазин"))

        message = "📦 Выберите артефакт для продажи:\n\n"
        for i, artifact in enumerate(game.player.artifacts):
            artifact_name = getattr(artifact, 'name', f'Артефакт {i + 1}')
            artifact_value = getattr(artifact, 'gold_value', 30)
            message += f"{i + 1}. {artifact_name} - {artifact_value} золота\n"

        bot.send_message(chat_id, message, reply_markup=markup)
        user_data[chat_id]['state'] = 'selling_artifact'

    except Exception as e:
        print(f"Ошибка в sell_artifact: {e}")
        bot.send_message(chat_id, "❌ Ошибка при выборе артефакта")
        enter_shop(chat_id)

def handle_shop_actions(chat_id, user_input):
    """Обработка действий в магазине"""
    try:
        if user_input == "🧪 Зелье лечения (20 золота)":
            if game.player.gold >= 20:
                game.player.gold -= 20
                game.player.potion += 1
                bot.send_message(chat_id, f"✅ Куплено зелье лечения! Осталось золота: {game.player.gold}")
                enter_shop(chat_id)
            else:
                bot.send_message(chat_id, "❌ Недостаточно золота!")

        elif user_input == "❤️ Руна здоровья (100 золота)":
            if game.player.gold >= 100:
                from game_core.artifacts import RUNES
                rune = RUNES["health_rune"]
                if game.player.add_artifact(rune):
                    game.player.gold -= 100
                    bot.send_message(chat_id, f"✅ Куплена Руна здоровья! +25 к максимальному здоровью.\n"
                                              f"❤️ Теперь у вас {game.player.max_health} HP\n"
                                              f"💰 Осталось золота: {game.player.gold}")
                else:
                    bot.send_message(chat_id, "❌ У вас уже есть эта руна!")
                enter_shop(chat_id)
            else:
                bot.send_message(chat_id, "❌ Недостаточно золота!")

        elif user_input == "⚔️ Руна атаки (150 золота)":
            if game.player.gold >= 150:
                from game_core.artifacts import RUNES
                rune = RUNES["attack_rune"]
                if game.player.add_artifact(rune):
                    game.player.gold -= 150
                    bot.send_message(chat_id, f"✅ Куплена Руна атаки! +10 к атаке.\n"
                                              f"⚔️ Теперь ваша атака: {game.player.attack}\n"
                                              f"💰 Осталось золота: {game.player.gold}")
                else:
                    bot.send_message(chat_id, "❌ У вас уже есть эта руна!")
                enter_shop(chat_id)
            else:
                bot.send_message(chat_id, "❌ Недостаточно золота!")

        elif user_input == "💰 Продать артефакт":
            sell_artifact(chat_id)

        elif user_input == "🏙️ Вернуться в город":
            user_data[chat_id]['state'] = 'ready_for_action'
            return_to_city(chat_id)
        else:
            bot.send_message(chat_id, "Используйте кнопки для действий")
    except Exception as e:
        print(f"Ошибка в handle_shop_actions: {e}")

def handle_dungeon_actions(chat_id, user_input):
    """Обработка действий в подземелье"""
    try:
        if user_input == "🔍 Исследовать комнату":
            explore_room(chat_id)
        elif user_input == "🏙️ Вернуться в город":
            user_data[chat_id]['state'] = 'ready_for_action'
            return_to_city(chat_id)
        elif user_input == "⚔️ Атаковать":
            handle_combat(chat_id)
        elif user_input == "🏃 Попытаться сбежать":
            handle_escape(chat_id)
        elif user_input == "🧪 Использовать зелье":
            handle_potion(chat_id)
        elif user_input == "🚶 Идти дальше":
            go_to_next_room(chat_id)
        elif user_input == "📊 Статистика":  # Добавляем просмотр статистики
            bot.send_message(chat_id, game.get_player_stats())
            # Показываем те же кнопки подземелья
        else:
            bot.send_message(chat_id, "Используйте кнопки для действий")
    except Exception as e:
        print(f"Ошибка в handle_dungeon_actions: {e}")


def explore_room(chat_id):
    """Исследование комнаты в подземелье"""
    try:
        if not game.game_is_running:
            bot.send_message(chat_id, "Игра не запущена. Напишите /start")
            return

        room = game.current_room
        message = room.enter(game.player)

        # Добавляем прогресс в сообщение
        progress_info = f"\n\n{game.get_progress()}"
        full_message = message + progress_info

        # Создаем клавиатуру на основе доступных действий в комнате
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)

        # Добавляем основные действия комнаты
        for action_row in room.get_actions():
            markup.add(*[types.KeyboardButton(action) for action in action_row])

        # Добавляем кнопку статистики в подземелье
        markup.add(types.KeyboardButton("📊 Статистика"))

        # Особое оформление для разных типов комнат
        if isinstance(room, HealingSpringRoom):
            if hasattr(room, 'used') and room.used:
                full_message = f"💧 {message}{progress_info}"
            else:
                full_message = f"✨ {message}{progress_info}"
        elif isinstance(room, EnemyRoom):
            full_message = f"⚔️ {message}{progress_info}"

        bot.send_message(chat_id, full_message, reply_markup=markup)
    except Exception as e:
        print(f"Ошибка в explore_room: {e}")
        bot.send_message(chat_id, "Произошла ошибка при исследовании комнаты")


def handle_combat(chat_id):
    """Обработка атаки на врага"""
    try:
        room = game.current_room
        combat_msg = ""  # Инициализируем переменную заранее

        if isinstance(room, EnemyRoom) and room.enemy.is_alive():
            # Игрок атакует врага
            damage = game.player.attack
            room.enemy.health -= damage
            combat_msg = f"⚔️ Вы атаковали {room.enemy.name} и нанесли {damage} урона!\n"

            # Особенная атака дракона
            enemy_damage = room.enemy.attack
            if hasattr(room.enemy, 'special_attack'):
                enemy_damage = room.enemy.special_attack()
                combat_msg += f"🔥 Дракон использует огненную атаку! "

            # Враг атакует в ответ
            if room.enemy.is_alive():
                game.player.take_damage(enemy_damage)
                combat_msg += f"💥 {room.enemy.name} атаковал вас и нанес {enemy_damage} урона!\n"

                if not game.player.is_alive():
                    combat_msg += "💀 Вы погибли! Напишите /start чтобы начать заново."
                    user_data[chat_id]['state'] = 'game_over'

            # Обновляем сообщение с текущим состоянием
            if room.enemy.is_alive():
                combat_msg += f"\n{room.enemy.name}: ❤️ {room.enemy.health}\n"
                combat_msg += f"Ваше здоровье: ❤️ {game.player.health}/{game.player.max_health}"

                # Показываем кнопки для продолжения боя
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                markup.add(types.KeyboardButton("⚔️ Атаковать"))
                markup.add(types.KeyboardButton("🏃 Попытаться сбежать"))
                markup.add(types.KeyboardButton("🧪 Использовать зелье"))
                markup.add(types.KeyboardButton("📊 Статистика"))

            else:
                combat_msg += f"\n🎉 Вы победили {room.enemy.name}!"
                game.player.add_loot(room.enemy.gold_reward, 0)
                combat_msg += f"\n💰 Получено: {room.enemy.gold_reward} золота"

                # Особое сообщение для дракона
                if game.is_final_boss():
                    combat_msg += "\n\n🐉 ВЫ ПОБЕДИЛИ ФИНАЛЬНОГО БОССА! 🐉"
                    combat_msg += "\n🎊 Вы завершили игру!"

                # Показываем кнопку для перехода дальше
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                markup.add(types.KeyboardButton("🚶 Идти дальше"))
                markup.add(types.KeyboardButton("📊 Статистика"))

            bot.send_message(chat_id, combat_msg, reply_markup=markup)
        else:
            # Если враг уже мертв или это не комната с врагом
            bot.send_message(chat_id, "Здесь не с кем сражаться.")

    except Exception as e:
        print(f"Ошибка в handle_combat: {e}")
        bot.send_message(chat_id, "Произошла ошибка в бою")


def handle_escape(chat_id):
    """Попытка сбежать из боя"""
    try:
        room = game.current_room
        if isinstance(room, EnemyRoom) and room.enemy.is_alive():
            # Нельзя сбежать от дракона
            if hasattr(room.enemy, 'special_attack'):
                bot.send_message(chat_id, "🐉 Нельзя сбежать от Дракона! Сражайтесь или умрите!")
                return

            # 50% шанс успешного побега
            if random.random() < 0.5:
                room.ran_away = True
                bot.send_message(chat_id, "✅ Вы успешно сбежали из боя!")
                go_to_next_room(chat_id)
            else:
                # При неудачном побеге враг атакует
                enemy_damage = room.enemy.attack
                game.player.take_damage(enemy_damage)

                escape_msg = f"❌ Не удалось сбежать! {room.enemy.name} атакует вас и наносит {enemy_damage} урона!\n"
                escape_msg += f"Ваше здоровье: ❤️ {game.player.health}/{game.player.max_health}"

                if not game.player.is_alive():
                    escape_msg += "\n💀 Вы погибли! Напишите /start чтобы начать заново."
                    user_data[chat_id]['state'] = 'game_over'

                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                markup.add(types.KeyboardButton("⚔️ Атаковать"))
                markup.add(types.KeyboardButton("🏃 Попытаться сбежать"))
                markup.add(types.KeyboardButton("🧪 Использовать зелье"))
                markup.add(types.KeyboardButton("📊 Статистика"))  # Добавляем статистику

                bot.send_message(chat_id, escape_msg, reply_markup=markup)

    except Exception as e:
        print(f"Ошибка в handle_escape: {e}")


def handle_potion(chat_id):
    """Использование зелья лечения"""
    try:
        if game.player.potion > 0:
            heal_amount = game.player.heal()
            if heal_amount > 0:
                msg = f"🧪 Вы использовали зелье лечения и восстановили {heal_amount} здоровья!\n"
                msg += f"Ваше здоровье: ❤️ {game.player.health}/{game.player.max_health}\n"
                msg += f"Осталось зелий: {game.player.potion}"
            else:
                msg = "У вас нет зелий лечения!"
        else:
            msg = "У вас нет зелий лечения!"

        # Возвращаем к бою
        room = game.current_room
        if isinstance(room, EnemyRoom) and room.enemy.is_alive():
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            markup.add(types.KeyboardButton("⚔️ Атаковать"))
            markup.add(types.KeyboardButton("🏃 Попытаться сбежать"))
            if game.player.potion > 0:
                markup.add(types.KeyboardButton("🧪 Использовать зелье"))
                markup.add(types.KeyboardButton("📊 Статистика"))  # Добавляем статистику

            bot.send_message(chat_id, msg, reply_markup=markup)
        else:
            bot.send_message(chat_id, msg)

    except Exception as e:
        print(f"Ошибка в handle_potion: {e}")


def go_to_next_room(chat_id):
    """Переход в следующую комнату"""
    try:
        bonus_msg = game.next_room()

        # Проверяем, не завершили ли мы все этажи
        if game.current_floor > 3:
            victory_message = (
                f"🎉 ПОБЕДА! 🎉\n\n"
                f"Вы прошли все 3 этажа подземелья!\n"
                f"Итоговые показатели:\n"
                f"{game.get_player_stats()}\n\n"
                f"Напишите /start чтобы начать заново."
            )
            bot.send_message(chat_id, victory_message)
            user_data[chat_id]['state'] = 'game_completed'
            return

        # Сообщение о переходе (безопасная обработка bonus_msg)
        transition_msg = "Переход в следующую комнату..."
        if bonus_msg and isinstance(bonus_msg, str):
            transition_msg += f"\n{bonus_msg}"
        elif bonus_msg:
            transition_msg += f"\n{str(bonus_msg)}"

        # Особое сообщение для финального босса
        if game.is_final_boss():
            transition_msg = "🐉 Вы чувствуете могущественное присутствие... Это финальный босс - ДРАКОН! 🐉"

        # Показываем кнопки с добавлением статистики
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(types.KeyboardButton("🔍 Исследовать комнату"))
        markup.add(types.KeyboardButton("📊 Статистика"))
        markup.add(types.KeyboardButton("🏙️ Вернуться в город"))

        bot.send_message(chat_id, transition_msg, reply_markup=markup)

    except Exception as e:
        print(f"Ошибка в go_to_next_room: {e}")
        # В случае ошибки все равно переходим в следующую комнату
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(types.KeyboardButton("🔍 Исследовать комнату"))
        markup.add(types.KeyboardButton("📊 Статистика"))
        markup.add(types.KeyboardButton("🏙️ Вернуться в город"))

        bot.send_message(chat_id, "Переход в следующую комнату...", reply_markup=markup)


def return_to_city(chat_id):
    """Возвращение в город"""
    try:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_dungeon = types.KeyboardButton("🏰 Войти в подземелье")
        btn_shop = types.KeyboardButton("🏪 Пойти в магазин")
        btn_stats = types.KeyboardButton("📊 Статистика")
        markup.add(btn_dungeon, btn_shop, btn_stats)

        bot.send_message(chat_id, "Вы вернулись в город.", reply_markup=markup)
    except Exception as e:
        print(f"Ошибка в return_to_city: {e}")


if __name__ == "__main__":
    print("Бот запущен...")
    bot.polling(none_stop=True, interval=0)