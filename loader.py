"""
    Модуль инициализации телеграм бота.

    Выполняет базовую настройку и создание экземпляра бота с конфигурацией:
    - Инициализация базы данных
    - Настройка хранилища состояний в памяти
    - Создание экземпляра бота с токеном из конфигурации

    Переменные:
        bot (TeleBot): Глобальный экземпляр телеграм бота для использования в приложении
        storage (StateMemoryStorage): Хранилище состояний для управления состояниями пользователей
"""
from telebot import TeleBot
from telebot.storage import StateMemoryStorage
from config import config
from database import init_database

# Инициализация базы данных
init_database()

# Создание бота
storage = StateMemoryStorage()
bot = TeleBot(token=config.BOT_TOKEN, state_storage=storage)
