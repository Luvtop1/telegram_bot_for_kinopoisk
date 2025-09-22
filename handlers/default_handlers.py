from telebot.types import Message
from telebot import TeleBot
from database.repository import UserRepository
from config.config import config
from utils.logger import get_logger

logger = get_logger(__name__)


class DefaultHandlers:
    """
        Обработчики стандартных команд бота.

        Класс содержит обработчики для базовых команд типа /start и /help,
        которые не требуют сложной логики поиска.
    """
    def __init__(self, bot: TeleBot):
        """
            Инициализация обработчиков стандартных команд

            Args:
                bot (TeleBot): Экземпляр телеграм бота для отправки сообщений
        """
        self.bot = bot

    def handle_start(self, message: Message) -> None:
        """
            Обработчик команды /start - приветствие и регистрация пользователя

            Создает или получает пользователя из базы данных и отправляет
            приветственное сообщение с описанием возможностей бота.

            Args:
                message (Message): Объект сообщения от пользователя
        """
        user_info = message.from_user
        user = UserRepository.get_or_create_user(
            user_info.id,
            first_name=user_info.first_name,
            last_name=user_info.last_name,
            username=user_info.username
        )

        welcome_text = (
            f"🎬 Рад приветствовать вас, {user_info.first_name}!\n\n"
            "Я - бот-поисковик фильмов с базой данных Кинопоиск.\n\n"
            "Здесь вы можете искать фильмы и сериалы на свой вкус и просматривать их описание.\n\n"
            "📋 Доступные команды:\n"
            "/search_movie_name - Поиск по названию\n"
            "/high_command - Фильмы с высоким рейтингом\n"
            "/low_command - Фильмы с низким рейтингом\n"
            "/high_budget_films - Фильмы с высоким бюджетом\n"
            "/low_budget_films - Фильмы с низким бюджетом\n"
            "/history - История запросов\n"
            "/help - Помощь по командам\n\n"
            "Выберите команду для начала поиска! 🎥"
        )

        self.bot.reply_to(message, welcome_text)

    def handle_help(self, message: Message) -> None:
        """
            Обработчик команды /help - справка по доступным командам

            Отображает список всех доступных команд с их описанием,
            который берется из конфигурации приложения.

            Args:
                message (Message): Объект сообщения от пользователя
        """
        help_text = "📋 Доступные команды:\n\n" + "\n".join(
            [f"/{command} - {description}" for command, description in config.DEFAULT_COMMANDS]
        )
        self.bot.reply_to(message, help_text)
