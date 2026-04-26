from bot_handlers import bot

from config import BOT_TOKEN

if __name__ == "__main__":
    print("Бот запущен...")
    bot.polling(none_stop=True, interval=0)