from urllib.parse import quote
import requests
from telebot import types
from smart_handbook.api_clients.wikipedia_client import WikipediaClient
from telegram_bot.handlers.command_handlers import _cut, _keyboard
from telegram_bot.state import get_user_state, update_user_state

wikipedia_client = WikipediaClient()


def register_callback_handlers(bot):
    """
    Регистрирует обработчики callback-запросов для бота.

    Args:
        bot: Экземпляр telebot.TeleBot
    """

    @bot.callback_query_handler(func=lambda call: call.data.startswith('wiki:'))
    def handle_wiki_callback(call):
        """Обработчик callback-запросов для кнопок Wikipedia."""
        # TODO:
        # 1. Подтверди получение callback
        # 2. Получи данные о сообщении, char id, id сообщения и состояние пользователя
        # 3. Проверь, что редактируем правильное сообщение
        # 4. Проверь действие
        # 5. Переключи режим
        # 6. Обнови состояние
        # 7. Отредактируй сообщение

        bot.answer_callback_query(call.id)
        chat_id = call.message.chat.id
        message_id = call.message.message_id

        state = get_user_state(chat_id)

        if state.get('last_message_id') is None or state['last_message_id'] != message_id:
            bot.send_message(chat_id, "Истекло состояние. Выполните новый поиск.")
            return

        action = call.data.split(':', 1)[1]
        if action != 'toggle_mode':
            return

        current_mode = state.get('display_mode', 'summary')
        new_mode = 'full' if current_mode == 'summary' else 'summary'

        if new_mode == 'summary':
            text = state.get('summary_text') or "Краткое содержание недоступно."
        else:
            full_text = state.get('full_text')
            if full_text is None:
                try:
                    term = state.get('last_term')
                    if term:
                        full_text = wikipedia_client.get_full_article(term, lang='ru')
                        update_user_state(chat_id, full_text=full_text)
                except Exception:
                    pass
            text = full_text or "Полный текст недоступен."

        update_user_state(chat_id, display_mode=new_mode)

        try:
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text=_cut(text),
                reply_markup=_keyboard(get_user_state(chat_id)),
                disable_web_page_preview=True
            )
        except Exception:
            pass