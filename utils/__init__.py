"""
    Пакет утилит (utils) для бота.

    Содержит вспомогательные функции и утилиты для работы бота.

    Модули:
        bot_commands: Функции для настройки команд бота
        logger: Утилиты для логирования

    Экспортируемые функции:
        set_default_commands: Устанавливает стандартные команды меню бота
        get_logger: Создает и возвращает настроенный логгер
"""
from .bot_commands import set_default_commands
from .logger import get_logger

__all__ = ['set_default_commands', 'get_logger']