from telebot.types import Message
from telebot import TeleBot
from database.repository import UserRepository, HistoryRepository
from utils.logger import get_logger

logger = get_logger(__name__)


class HistoryHandler:
    """Обработчик команды /history для просмотра истории запросов пользователя."""
    def __init__(self, bot: TeleBot):
        """
            Инициализация обработчика истории.

            Args:
                bot (TeleBot): Экземпляр бота для отправки сообщений
        """
        self.bot = bot

    def handle_history(self, message: Message) -> None:
        """
            Обрабатывает команду /history и выводит историю запросов пользователя.

            Выполняет следующие действия:
            1. Проверяет регистрацию пользователя
            2. Получает историю запросов (последние 10 записей)
            3. Отправляет историю пользователю сообщениями с паузами

            Args:
                message (Message): Объект сообщения от пользователя

            Returns:
                None
        """
        user = UserRepository.get_user(message.from_user.id)
        if not user:
            self.bot.reply_to(message, "❌ Вы не зарегистрированы. Напишите /start")
            return

        history = HistoryRepository.get_user_history(user, limit=10)

        if not history:
            self.bot.send_message(message.chat.id, "📝 История запросов пуста")
            return

        self.bot.send_message(message.chat.id, "📋 История ваших запросов:")

        for i, query in enumerate(reversed(history), 1):
            self.bot.send_message(message.chat.id, f"{i}. {query}")

            # Небольшая пауза между сообщениями
            if i < len(history):
                import time
                time.sleep(0.3)
