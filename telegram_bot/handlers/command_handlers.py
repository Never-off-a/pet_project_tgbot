from requests import RequestException
from telebot import types
from smart_handbook.api_clients.wikipedia_client import WikipediaClient
from telegram_bot.state import get_user_state, update_user_state, clear_user_state

# Создаём экземпляр клиента Wikipedia
wikipedia_client = WikipediaClient()
def register_handlers(bot):
    @bot.message_handler(commands=['start'])
    def start_command(message):
        bot.send_message(message.chat.id, "Привет! Я Умный Справочник. Чтобы получить определение, используйте команду /wiki <термин>." + '\n' "Например: /wiki Интеграл")


    @bot.message_handler(commands=['help'])
    def help_command(message):
        bot.send_message(message.chat.id, "Я могу найти краткое определение по любому термину из Wikipedia." + '\n' + "Просто используйте команду /wiki <термин>.\nПример: /wiki Эйлер")

    @bot.message_handler(commands=['wiki'])
    def wiki_command(message):
        s = message.text.strip() + ' '
        term = s[s.find(' ')+1:]
        if not term:
            bot.send_message(message.chat.id, 'Пожалуйста, укажите термин для поиска. Например: /wiki Интеграл')
            return
        try:
            term=term.strip().lower()
            summary = wikipedia_client.get_summary(term, lang = 'ru')
            full_text = wikipedia_client.get_full_article(term, lang='ru')
            article_url = wikipedia_client.get_article_url(term, lang='ru')

            if not summary and not full_text:
                bot.send_message(message.chat.id, f"Термин '{term}' не найден в Wikipedia.")
            else:
                chat_id = message.chat.id
                display_text = _cut(summary or full_text or "Текст недоступен.")

                update_user_state(
                    chat_id,
                    last_term=term,
                    display_mode='summary',
                    summary_text=summary,
                    full_text=full_text,
                    article_url=article_url,
                    last_message_id=None
                )

                sent_msg = bot.send_message(
                    chat_id,
                    display_text,
                    reply_markup=_keyboard(get_user_state(chat_id)),
                    disable_web_page_preview=True
                )

                update_user_state(chat_id, last_message_id=sent_msg.message_id)
                # bot.send_message(chat_id, summary)
        except ValueError:
            bot.send_message(message.chat.id, "Ошибка при обращении к сервису. Попробуйте позже.")
        except RequestException:
            bot.send_message(message.chat.id, "Ошибка при обращении к сервису. Попробуйте позже.")





    @bot.message_handler(func=lambda message: message.text.startswith("/")
                             and message.text[1:] not in ["start", "help", "wiki"])
    def unknown_command(message):
        bot.send_message(message.chat.id, "Неизвестная команда. Используйте /wiki <термин>.")

MAX_LEN = 3900  # лимит Telegram ~4096

def _cut(text: str | None) -> str:
    """Обрезает текст до MAX_LEN символов."""
    if not text:
        return ""
    return text if len(text) <= MAX_LEN else text[:MAX_LEN] + "…"

def _keyboard(state: dict) -> types.InlineKeyboardMarkup:
    """Создает клавиатуру с инлайн-кнопками."""
    # TODO:
    # 1. Создай объект клавиатуры
    # 2. Определи текст кнопки переключения
    # 3. Создай кнопку переключения:
    # 4. Если есть URL статьи, создай кнопку ссылки
    # 5. Верни markup
    markup = types.InlineKeyboardMarkup()
    mode = state.get('display_mode', 'summary')
    if mode == 'summary':
        text = "Подробнее"
    else:
        text = "Кратко"
    markup.add(types.InlineKeyboardButton(text, callback_data="wiki:toggle_mode"))
    url = state.get('article_url')
    if url:
        markup.add(types.InlineKeyboardButton("Читать в Wikipedia", url=url))
    return markup