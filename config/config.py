"""
Модуль конфигурации приложения.

Загружает переменные окружения и предоставляет настройки для всего приложения.
Использует библиотеку python-dotenv для работы с .env файлами.

Классы:
    Config: Хранилище настроек приложения

Атрибуты конфигурации:
    BOT_TOKEN: Токен Telegram бота
    RAPID_API_KEY: API ключ для Kinopoisk API
    DB_PATH: Путь к файлу базы данных
    DEFAULT_COMMANDS: Список команд бота по умолчанию
"""
import os
from dotenv import load_dotenv, find_dotenv

if not find_dotenv():
    exit("Переменные окружения не загружены т.к отсутствует файл .env")
else:
    load_dotenv()


class Config:
    """
        Класс для хранения конфигурации приложения.

       Загружает настройки из переменных окружения и предоставляет
       значения по умолчанию для отсутствующих параметров.
    """
    def __init__(self):
        """
            Инициализирует конфигурацию, загружая значения из .env файла.

            Raises:
            SystemExit: Если не найден .env файл
        """
        self.BOT_TOKEN = os.getenv("BOT_TOKEN")
        self.RAPID_API_KEY = os.getenv("RAPID_API_KEY")
        self.DB_PATH = os.getenv("DB_PATH", "database.db")

        self.DEFAULT_COMMANDS = [
            ("start", "Запустить бота"),
            ("search_movie_name", "Поиск фильма по названию"),
            ("low_command", "Поиск фильма с низким рейтингом"),
            ("high_command", "Поиск фильма с высоким рейтингом"),
            ("high_budget_films", "Поиск фильма с высоким бюджетом"),
            ("low_budget_films", "Поиск фильма с низким бюджетом"),
            ("history", "История запросов"),
            ("help", "Вывести справку")
        ]


config = Config()
