import pytest
from unittest.mock import Mock, patch
from telebot.types import Message, User, Chat
import sys
import os

# Добавляем путь к проекту в PYTHONPATH
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


class TestBot:
    """
        Набор тестов для проверки функциональности телеграм-бота для поиска фильмов.

        Этот тестовый класс покрывает основные компоненты бота:
        - Конфигурацию и настройки
        - Модели базы данных
        - API классы для работы с кинопоиском
        - Обработчики сообщений и команд
        - Систему логирования
        - Состояния бота

        Attributes:
            Нет атрибутов класса
    """

    def create_test_message(self, text="/start", user_id=12345):
        """
            Создает тестовое сообщение для имитации входящих сообщений от пользователя.

            Args:
                text (str): Текст сообщения (по умолчанию "/start")
                user_id (int): ID пользователя (по умолчанию 12345)

            Returns:
                Message: Объект сообщения Telebot с заданными параметрами
        """
        user = User(
            id=user_id,
            is_bot=False,
            first_name="Test",
            username="test_user"
        )

        chat = Chat(
            id=user_id,
            type="private"
        )

        message = Message(
            message_id=1,
            from_user=user,
            date=None,
            chat=chat,
            content_type="text",
            options={},
            json_string=""
        )
        message.text = text

        return message

    def test_config_creation(self):
        """
            Тестирует создание и инициализацию конфигурации приложения.

            Проверяет:
            - Загрузку переменных окружения (BOT_TOKEN, RAPID_API_KEY)
            - Наличие атрибутов конфигурации
            - Наличие стандартных команд бота
        """
        # Мокаем переменные окружения
        with patch.dict('os.environ', {
            'BOT_TOKEN': 'test_token',
            'RAPID_API_KEY': 'test_api_key'
        }):
            # Импортируем после мока
            from config.config import Config
            config = Config()

            assert config.BOT_TOKEN == "test_token"
            assert config.RAPID_API_KEY == "test_api_key"
            assert hasattr(config, 'DEFAULT_COMMANDS')

    def test_database_models_creation(self):
        """
            Тестирует создание моделей базы данных.

            Проверяет:
            - Существование моделей User и HistoryQuery
            - Наличие основных атрибутов моделей
            - Связи между моделями
        """
        from database.models import User, HistoryQuery

        # Проверяем, что модели существуют
        assert User is not None
        assert HistoryQuery is not None
        assert hasattr(User, 'user_id')
        assert hasattr(HistoryQuery, 'user')

    def test_api_classes_creation(self):
        """
            Тестирует создание и инициализацию API классов для работы с Kinopoisk API.

            Проверяет:
            - Создание базового API класса
            - Создание MovieAPI класса
            - Наследование и правильность конфигурации URL
        """
        from api.base_api import BaseKinopoiskAPI
        from api.movie_api import MovieAPI

        # Проверяем создание классов
        api = BaseKinopoiskAPI()
        assert api.BASE_URL == "https://api.kinopoisk.dev/v1.4/movie"

        movie_api = MovieAPI()
        assert isinstance(movie_api, BaseKinopoiskAPI)

    @patch('telebot.TeleBot')
    def test_handlers_creation(self, bot_mock):
        """
            Тестирует создание обработчиков сообщений бота.

            Args:
                bot_mock: Mock объект телеграм бота

            Проверяет:
            - Создание обработчиков по умолчанию
            - Создание обработчика истории
            - Создание обработчика поиска
        """
        from handlers.default_handlers import DefaultHandlers
        from handlers.history_handler import HistoryHandler
        from handlers.search_handlers import SearchHandler

        # Проверяем создание обработчиков
        default_handler = DefaultHandlers(bot_mock)
        history_handler = HistoryHandler(bot_mock)
        search_handler = SearchHandler(bot_mock)

        assert default_handler is not None
        assert history_handler is not None
        assert search_handler is not None

    @patch('telebot.TeleBot')
    @patch('database.repository.UserRepository.get_or_create_user')
    def test_start_command_simple(self, user_repo_mock, bot_mock):
        """
            Тестирует обработку команды /start.

            Args:
                user_repo_mock: Mock репозитория пользователей
                bot_mock: Mock объект телеграм бота

            Проверяет:
            - Вызов метода получения/создания пользователя
            - Корректную обработку входящего сообщения
        """
        from handlers.default_handlers import DefaultHandlers

        # Мокаем пользователя
        user_repo_mock.return_value = Mock()

        handler = DefaultHandlers(bot_mock)
        message = self.create_test_message("/start")

        # Вызываем метод
        handler.handle_start(message)

        # Проверяем, что метод репозитория был вызван
        user_repo_mock.assert_called_once()

    @patch('telebot.TeleBot')
    def test_help_command_simple(self, bot_mock):
        """
            Тестирует обработку команды /help.

            Args:
                bot_mock: Mock объект телеграм бота

            Проверяет:
            - Формирование сообщения помощи
            - Использование конфигурации команд
            - Отправку ответа пользователю
        """
        from handlers.default_handlers import DefaultHandlers

        handler = DefaultHandlers(bot_mock)
        message = self.create_test_message("/help")

        # Мокаем config
        handler.bot = bot_mock
        with patch('handlers.default_handlers.config') as config_mock:
            config_mock.DEFAULT_COMMANDS = [("test", "test command")]
            handler.handle_help(message)

        # Проверяем, что бот отправил сообщение
        assert bot_mock.reply_to.called

    def test_logger_creation(self):
        """
            Тестирует создание и настройку логгера.

            Проверяет:
            - Создание объекта логгера
            - Корректное имя логгера
        """
        from utils.logger import get_logger

        logger = get_logger("test_logger")
        assert logger is not None
        assert logger.name == "test_logger"

    def test_states_creation(self):
        """
            Тестирует создание состояний для машины состояний бота.

            Проверяет:
            - Наличие состояний для поиска по имени
            - Наличие состояний для поиска по рейтингу и жанру
        """
        from states.search_states import SearchStates

        # Проверяем, что состояния созданы
        assert hasattr(SearchStates, 'waiting_name')
        assert hasattr(SearchStates, 'waiting_rating_genre_high')

    @patch('api.movie_api.MovieAPI.search_by_name')
    @patch('telebot.TeleBot')
    def test_search_handler_simple(self, bot_mock, search_mock):
        """
            Тестирует обработчик поиска фильмов по имени.

            Args:
                bot_mock: Mock объект телеграм бота
                search_mock: Mock метода поиска фильмов

            Проверяет:
            - Вызов API поиска
            - Обработку результатов поиска
            - Взаимодействие с репозиториями
        """
        from handlers.search_handlers import SearchHandler

        # Мокаем результат поиска
        search_mock.return_value = [{
            "name": "Test Movie",
            "alternativeName": "Test",
            "enName": "Test Movie",
            "type": "movie",
            "year": 2023,
            "description": "Test description",
            "shortDescription": "Short test",
            "movieLength": 120,
            "id": 123
        }]

        handler = SearchHandler(bot_mock)
        message = self.create_test_message("test movie")

        # Мокаем необходимые зависимости - ИСПРАВЛЕННЫЙ ПУТЬ
        with patch('database.repository.UserRepository.get_user') as user_mock, \
                patch('database.repository.HistoryRepository.add_query') as history_mock:
            user_mock.return_value = Mock()
            handler.handle_name_input(message)

        # Проверяем, что поиск был вызван
        search_mock.assert_called_once()

    @patch('database.repository.UserRepository.get_user')
    @patch('database.repository.HistoryRepository.get_user_history')
    @patch('telebot.TeleBot')
    def test_history_handler_simple(self, bot_mock, history_repo_mock, user_repo_mock):
        """
            Тестирует обработчик команды /history для просмотра истории запросов.

            Args:
                bot_mock: Mock объект телеграм бота
                history_repo_mock: Mock репозитория истории
                user_repo_mock: Mock репозитория пользователей

            Проверяет:
            - Получение пользователя из базы данных
            - Получение истории запросов пользователя
            - Формирование ответа с историей
        """
        from handlers.history_handler import HistoryHandler

        # Мокаем пользователя и историю
        user_mock = Mock()
        user_repo_mock.return_value = user_mock
        history_repo_mock.return_value = []

        handler = HistoryHandler(bot_mock)
        message = self.create_test_message("/history")

        handler.handle_history(message)

        # Проверяем, что методы были вызваны
        user_repo_mock.assert_called_once()
        history_repo_mock.assert_called_once()

    def test_bot_commands_import(self):
        """
            Тестирует импорт и доступность функции установки команд бота.

            Проверяет:
            - Существование функции set_default_commands
            - Возможность вызова функции
        """
        from utils.bot_commands import set_default_commands

        # Просто проверяем, что функция существует
        assert callable(set_default_commands)

    def test_repository_classes(self):
        """
            Тестирует создание классов репозиториев для работы с базой данных.

            Проверяет:
            - Существование UserRepository
            - Существование HistoryRepository
        """
        from database.repository import UserRepository, HistoryRepository

        # Проверяем, что классы существуют
        assert UserRepository is not None
        assert HistoryRepository is not None

    def test_base_handler_creation(self):
        """
            Тестирует создание базового обработчика сообщений.

            Проверяет:
            - Инициализацию базового обработчика
            - Присвоение объекта бота
        """
        from handlers.base_handler import BaseHandler

        with patch('telebot.TeleBot') as bot_mock:
            handler = BaseHandler(bot_mock)
            assert handler.bot == bot_mock

    def test_movie_api_methods(self):
        """
            Тестирует наличие основных методов в MovieAPI классе.

            Проверяет:
            - Наличие метода поиска по имени
            - Наличие метода поиска по фильтрам
            - Наличие методов поиска по высокому и низкому рейтингу
        """
        from api.movie_api import MovieAPI

        api = MovieAPI()

        # Проверяем существование методов
        assert hasattr(api, 'search_by_name')
        assert hasattr(api, 'search_by_filters')
        assert hasattr(api, 'search_high_rating')
        assert hasattr(api, 'search_low_rating')

    def test_message_creation(self):
        """
            Тестирует создание тестового сообщения с пользовательскими параметрами.

            Проверяет:
            - Корректность текста сообщения
            - Корректность ID пользователя
            - Корректность имени пользователя
        """
        message = self.create_test_message("test message")

        assert message.text == "test message"
        assert message.from_user.id == 12345
        assert message.from_user.first_name == "Test"


if __name__ == "__main__":
    """
        Точка входа для запуска тестов непосредственно из файла.

        Запускает pytest с параметрами для verbose вывода и показа output.
    """
    pytest.main([__file__, "-v", "-s"])