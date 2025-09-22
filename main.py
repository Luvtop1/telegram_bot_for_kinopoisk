"""
    Главный модуль для запуска телеграм бота.

    Модуль выполняет:
    - Инициализацию всех обработчиков команд
    - Регистрацию обработчиков для различных команд и состояний
    - Настройку кастомных фильтров
    - Запуск бота в режиме бесконечного опроса

    Обрабатываемые команды:
        /start - начало работы с ботом
        /help - справка по командам
        /history - история запросов
        /search_movie_name - поиск фильма по названию
        /high_command - поиск фильмов с высоким рейтингом
        /low_command - поиск фильмов с низким рейтингом
        /high_budget_films - поиск фильмов с высоким бюджетом
        /low_budget_films - поиск фильмов с низким бюджетом
"""
from loader import bot
from telebot.custom_filters import StateFilter
from utils.bot_commands import set_default_commands
from handlers.search_handlers import SearchHandler
from handlers.default_handlers import DefaultHandlers
from handlers.history_handler import HistoryHandler
from states.search_states import SearchStates
from utils.logger import get_logger

logger = get_logger(__name__)

# Инициализация обработчиков
search_handler = SearchHandler(bot)
default_handlers = DefaultHandlers(bot)
history_handler = HistoryHandler(bot)


# Регистрация обработчиков команд
@bot.message_handler(commands=["start"])
def start_command(message):
    """Обработчик команды /start - начало работы с ботом."""
    default_handlers.handle_start(message)


@bot.message_handler(commands=["help"])
def help_command(message):
    """Обработчик команды /help - вывод справки по командам."""
    default_handlers.handle_help(message)


@bot.message_handler(commands=["history"])
def history_command(message):
    """Обработчик команды /history - просмотр истории запросов."""
    history_handler.handle_history(message)


# Поиск по названию
@bot.message_handler(commands=["search_movie_name"])
def search_name_command(message):
    """Обработчик команды /search_movie_name - инициализация поиска по названию."""
    search_handler.init_name_search(message)

@bot.message_handler(state=SearchStates.waiting_name)
def handle_name_search(message):
    """Обработчик ввода названия фильма для поиска."""
    search_handler.handle_name_input(message)


# Поиск с высоким рейтингом
@bot.message_handler(commands=["high_command"])
def high_rating_command(message):
    """Обработчик команды /high_command - поиск фильмов с высоким рейтингом."""
    search_handler.init_rating_search(message, 'high')

@bot.message_handler(state=SearchStates.waiting_rating_genre_high)
def handle_high_rating_genre(message):
    """Обработчик ввода жанра для поиска фильмов с высоким рейтингом."""
    search_handler.handle_rating_genre_input(message, 'high')

@bot.message_handler(state=SearchStates.waiting_rating_count_high)
def handle_high_rating_count(message):
    """Обработчик ввода количества фильмов для высокого рейтинга."""
    search_handler.handle_rating_count_input(message, 'high')


# Поиск с низким рейтингом
@bot.message_handler(commands=["low_command"])
def low_rating_command(message):
    """Обработчик команды /low_command - поиск фильмов с низким рейтингом."""
    search_handler.init_rating_search(message, 'low')

@bot.message_handler(state=SearchStates.waiting_rating_genre_low)
def handle_low_rating_genre(message):
    """Обработчик ввода жанра для поиска фильмов с низким рейтингом."""
    search_handler.handle_rating_genre_input(message, 'low')

@bot.message_handler(state=SearchStates.waiting_rating_count_low)
def handle_low_rating_count(message):
    """Обработчик ввода количества фильмов для низкого рейтинга."""
    search_handler.handle_rating_count_input(message, 'low')

# Поиск с высоким бюджетом
@bot.message_handler(commands=["high_budget_films"])
def high_budget_command(message):
    """Обработчик команды /high_budget_films - поиск фильмов с высоким бюджетом."""
    search_handler.init_budget_search(message, 'high')

@bot.message_handler(state=SearchStates.waiting_budget_amount_high)
def handle_high_budget_amount(message):
    """Обработчик ввода суммы бюджета для фильмов с высоким бюджетом."""
    search_handler.handle_budget_amount_input(message, 'high')

@bot.message_handler(state=SearchStates.waiting_budget_count_high)
def handle_high_budget_count(message):
    """Обработчик ввода количества фильмов для высокого бюджета."""
    search_handler.handle_budget_count_input(message, 'high')


# Поиск с низким бюджетом
@bot.message_handler(commands=["low_budget_films"])
def low_budget_command(message):
    """Обработчик команды /low_budget_films - поиск фильмов с низким бюджетом."""
    search_handler.init_budget_search(message, 'low')

@bot.message_handler(state=SearchStates.waiting_budget_amount_low)
def handle_low_budget_amount(message):
    """Обработчик ввода суммы бюджета для фильмов с низким бюджетом."""
    search_handler.handle_budget_amount_input(message, 'low')

@bot.message_handler(state=SearchStates.waiting_budget_count_low)
def handle_low_budget_count(message):
    """Обработчик ввода количества фильмов для низкого бюджета."""
    search_handler.handle_budget_count_input(message, 'low')


if __name__ == "__main__":
    """Точка входа для запуска бота."""
    logger.info("Запуск бота...")

    # Добавление кастомных фильтров
    bot.add_custom_filter(StateFilter(bot))

    # Установка команд по умолчанию
    set_default_commands(bot)

    # Запуск бота
    bot.infinity_polling()
