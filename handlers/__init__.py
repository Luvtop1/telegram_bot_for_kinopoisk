"""
    Модуль обработчиков для бота.

    Этот модуль предоставляет основные классы обработчиков для различных типов сообщений и команд бота.
"""
from .search_handlers import SearchHandler
from .default_handlers import DefaultHandlers
from .history_handler import HistoryHandler

__all__ = ['SearchHandler', 'DefaultHandlers', 'HistoryHandler']