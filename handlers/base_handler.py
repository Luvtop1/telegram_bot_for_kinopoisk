from typing import Dict, Any, List
from telebot.types import Message
from database.repository import UserRepository, HistoryRepository
from api import movie_api
from utils.logger import get_logger

logger = get_logger(__name__)


class BaseHandler:
    """
        Базовый класс обработчиков для бота.

        Предоставляет общую функциональность для всех типов обработчиков:
        - Регистрация пользователей
        - Обработка поисковых запросов
        - Отправка результатов
        - Сохранение истории запросов
    """
    def __init__(self, bot):
        """
            Инициализация базового обработчика

            Args:
                bot: Экземпляр бота для отправки сообщений
        """
        self.bot = bot

    def _ensure_user_registered(self, message: Message) -> bool:
        """
            Проверка регистрации пользователя

            Args:
                message (Message): Объект сообщения от пользователя

            Returns:
                bool: True если пользователь зарегистрирован, False если нет
        """
        user = UserRepository.get_user(message.from_user.id)
        if not user:
            self.bot.reply_to(message, "Вы не зарегистрированы. Напишите /start")
            return False
        return True

    def _handle_search_request(self, message: Message, search_type: str,
                               search_func: callable, search_params: Dict[str, Any]) -> None:
        """
            Универсальная обработка поисковых запросов

            Выполняет поиск, форматирует результаты, отправляет пользователю
            и сохраняет запрос в историю.

            Args:
                message (Message): Объект сообщения от пользователя
                search_type (str): Тип поиска (для истории)
                search_func (callable): Функция поиска из API
                search_params (Dict[str, Any]): Параметры для поиска

            Raises:
                Exception: Логирует ошибки и уведомляет пользователя
        """
        if not self._ensure_user_registered(message):
            return

        try:
            # Выполняем поиск
            data = search_func(**search_params)

            if not data:
                self.bot.send_message(message.chat.id, '❌ Не удалось найти фильмы по вашему запросу')
                return

            # Форматируем и отправляем результаты
            formatted_data = movie_api.format_movie_data(data)
            self._send_results(message, formatted_data)

            # Сохраняем в историю
            self._save_to_history(message, search_type, search_params, len(formatted_data))

        except Exception as e:
            logger.error(f"Search error: {e}")
            self.bot.send_message(message.chat.id, '⚠️ Произошла ошибка при поиске. Попробуйте позже.')

    def _send_results(self, message: Message, results: List[str]) -> None:
        """
            Отправка результатов пользователю

            Args:
                message (Message): Объект сообщения от пользователя
                results (List[str]): Список отформатированных результатов поиска
        """
        if not results:
            self.bot.send_message(message.chat.id, '😔 По вашему запросу ничего не найдено')
            return

        self.bot.send_message(message.chat.id, f'🎉 Найдено {len(results)} результатов:')

        for i, movie_info in enumerate(results, 1):
            if i > 1:  # Небольшая задержка между сообщениями
                import time
                time.sleep(0.5)
            self.bot.send_message(message.chat.id, movie_info)

        self.bot.send_message(
            message.chat.id,
            '✅ Поиск завершен!\n'
            'Для нового поиска выберите команду из меню или напишите /help'
        )

    def _save_to_history(self, message: Message, search_type: str,
                         search_params: Dict[str, Any], results_count: int) -> None:
        """
            Сохранение запроса в историю

            Args:
                message (Message): Объект сообщения от пользователя
                search_type (str): Тип поискового запроса
                search_params (Dict[str, Any]): Параметры поиска
                results_count (int): Количество найденных результатов
        """
        user = UserRepository.get_user(message.from_user.id)
        HistoryRepository.add_query(user, search_type, search_params, results_count)
