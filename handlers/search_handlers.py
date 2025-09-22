from telebot.types import Message
from telebot import TeleBot
from .base_handler import BaseHandler
from states.search_states import SearchStates
from database.repository import UserRepository
from api.movie_api import movie_api
from utils.logger import get_logger

logger = get_logger(__name__)


class SearchHandler(BaseHandler):
    """Обработчик поиска фильмов по различным критериям."""
    def __init__(self, bot: TeleBot):
        """
            Инициализация обработчика поиска.

            Args:
                bot (TeleBot): Экземпляр бота для отправки сообщений
        """
        super().__init__(bot)

    def init_name_search(self, message: Message) -> None:
        """
            Инициализирует поиск фильмов по названию.

            Устанавливает состояние ожидания ввода названия фильма.

            Args:
                message (Message): Объект сообщения от пользователя

            Returns:
                None
        """
        if not self._ensure_user_registered(message):
            return

        self.bot.set_state(message.from_user.id, SearchStates.waiting_name, message.chat.id)
        self.bot.send_message(
            message.chat.id,
            "🔍 Я найду для тебя фильм по названию.\nВведите название фильма:"
        )

    def handle_name_input(self, message: Message) -> None:
        """
            Обрабатывает введенное название фильма и выполняет поиск.

            Args:
                message (Message): Объект сообщения с названием фильма

            Returns:
                None
        """
        self.bot.send_message(message.chat.id, "🔎 Ищу фильмы...")

        # Выполняем поиск
        self._handle_search_request(
            message,
            'by_name',
            movie_api.search_by_name,
            {'query': message.text, 'limit': 5}
        )

        self.bot.delete_state(message.from_user.id, message.chat.id)

    def init_rating_search(self, message: Message, search_type: str) -> None:
        """
            Инициализирует поиск фильмов по рейтингу (высокому/низкому).

            Устанавливает соответствующее состояние и сохраняет тип поиска.

            Args:
                message (Message): Объект сообщения от пользователя
                search_type (str): Тип поиска ('high' - высокий рейтинг, 'low' - низкий рейтинг)

            Returns:
                None
        """
        if not self._ensure_user_registered(message):
            return

        # Устанавливаем соответствующее состояние
        state = SearchStates.waiting_rating_genre_high if search_type == 'high' else SearchStates.waiting_rating_genre_low
        self.bot.set_state(message.from_user.id, state, message.chat.id)

        # Сохраняем тип поиска
        with self.bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data['search_type'] = search_type

        text = "⭐ Поиск фильмов с высоким рейтингом" if search_type == 'high' else "📉 Поиск фильмов с низким рейтингом"
        self.bot.send_message(message.chat.id, f"{text}\nВведите жанр фильма:")

    def handle_rating_genre_input(self, message: Message, search_type: str) -> None:
        """
            Обрабатывает ввод жанра для поиска по рейтингу.

            Сохраняет жанр и переходит к состоянию ввода количества фильмов.

            Args:
                message (Message): Объект сообщения с названием жанра
                search_type (str): Тип поиска ('high' или 'low')

            Returns:
                None
        """
        with self.bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data['genre'] = message.text

        # Переходим к состоянию ввода количества
        state = SearchStates.waiting_rating_count_high if search_type == 'high' else SearchStates.waiting_rating_count_low
        self.bot.set_state(message.from_user.id, state, message.chat.id)
        self.bot.send_message(message.chat.id, "📊 Какое количество фильмов показать? (1-20)")

    def handle_rating_count_input(self, message: Message, search_type: str) -> None:
        """
            Обрабатывает ввод количества фильмов для поиска по рейтингу.

            Валидирует ввод и выполняет поиск фильмов.

            Args:
                message (Message): Объект сообщения с количеством фильмов
                search_type (str): Тип поиска ('high' или 'low')

            Returns:
                None
        """
        try:
            count = int(message.text)
            if count <= 0 or count > 20:
                self.bot.send_message(message.chat.id, "⚠️ Введите число от 1 до 20")
                return
        except ValueError:
            self.bot.send_message(message.chat.id, "⚠️ Пожалуйста, введите число")
            return

        with self.bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            genre = data.get('genre', '')

        self.bot.send_message(message.chat.id, "🔎 Ищу фильмы...")

        # Выполняем поиск
        search_func = movie_api.search_high_rating if search_type == 'high' else movie_api.search_low_rating
        self._handle_search_request(
            message,
            f'{search_type}_rating',
            search_func,
            {'genre': genre, 'limit': count}
        )

        self.bot.delete_state(message.from_user.id, message.chat.id)

    def init_budget_search(self, message: Message, search_type: str) -> None:
        """
            Инициализирует поиск фильмов по бюджету (высокому/низкому).

            Устанавливает соответствующее состояние и сохраняет тип поиска.

            Args:
                message (Message): Объект сообщения от пользователя
                search_type (str): Тип поиска ('high' - высокий бюджет, 'low' - низкий бюджет)

            Returns:
                None
        """
        if not self._ensure_user_registered(message):
            return

        # Устанавливаем соответствующее состояние
        state = SearchStates.waiting_budget_amount_high if search_type == 'high' else SearchStates.waiting_budget_amount_low
        self.bot.set_state(message.from_user.id, state, message.chat.id)

        # Сохраняем тип поиска
        with self.bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data['search_type'] = search_type

        text = "💰 Поиск фильмов с высоким бюджетом" if search_type == 'high' else "💸 Поиск фильмов с низким бюджетом"
        self.bot.send_message(message.chat.id, f"{text}\nВведите бюджет в долларах:")

    def handle_budget_amount_input(self, message: Message, search_type: str) -> None:
        """
            Обрабатывает ввод бюджета для поиска фильмов.

            Валидирует ввод и сохраняет значение бюджета.

            Args:
                message (Message): Объект сообщения с суммой бюджета
                search_type (str): Тип поиска ('high' или 'low')

            Returns:
                None
        """
        try:
            budget = int(message.text)
            if budget <= 0:
                self.bot.send_message(message.chat.id, "⚠️ Бюджет должен быть положительным числом")
                return
        except ValueError:
            self.bot.send_message(message.chat.id, "⚠️ Пожалуйста, введите число")
            return

        with self.bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data['budget'] = budget

        # Переходим к состоянию ввода количества
        state = SearchStates.waiting_budget_count_high if search_type == 'high' else SearchStates.waiting_budget_count_low
        self.bot.set_state(message.from_user.id, state, message.chat.id)
        self.bot.send_message(message.chat.id, "📊 Какое количество фильмов показать? (1-20)")

    def handle_budget_count_input(self, message: Message, search_type: str) -> None:
        """
            Обрабатывает ввод количества фильмов для поиска по бюджету.

            Валидирует ввод и выполняет поиск фильмов.

            Args:
                message (Message): Объект сообщения с количеством фильмов
                search_type (str): Тип поиска ('high' или 'low')

            Returns:
                None
        """
        try:
            count = int(message.text)
            if count <= 0 or count > 20:
                self.bot.send_message(message.chat.id, "⚠️ Введите число от 1 до 20")
                return
        except ValueError:
            self.bot.send_message(message.chat.id, "⚠️ Пожалуйста, введите число")
            return

        with self.bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            budget = data.get('budget', 0)

        self.bot.send_message(message.chat.id, "🔎 Ищу фильмы...")

        # Выполняем поиск
        if search_type == 'high':
            self._handle_search_request(
                message,
                'high_budget',
                movie_api.search_high_budget,
                {'min_budget': budget, 'limit': count}
            )
        else:
            self._handle_search_request(
                message,
                'low_budget',
                movie_api.search_low_budget,
                {'max_budget': budget, 'limit': count}
            )

        self.bot.delete_state(message.from_user.id, message.chat.id)
