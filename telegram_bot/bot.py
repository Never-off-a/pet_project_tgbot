import os
from pathlib import Path
from smart_handbook.api_clients.wikipedia_client import WikipediaClient
import telebot
from dotenv import load_dotenv
from telegram_bot.handlers.command_handlers import register_handlers
from telegram_bot.handlers.callback_handlers import register_callback_handlers
def main() -> None:
    load_dotenv()
    token = os.getenv('TG_BOT_TOKEN')
    if not token:
        print("Ошибка, пустой токен!")
        return None
    else:
        try:
            bot = telebot.TeleBot(token)
            register_handlers(bot)
            register_callback_handlers(bot)
            print('Бот запустился. Ожидание команд...')
            bot.polling(none_stop=True)
        except  telebot.apihelper.ApiException as e:
            print(e)



if __name__ == "__main__":
    main()
