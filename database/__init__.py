"""
    Пакет для работы с базой данных.

    Предоставляет модели данных и репозитории для работы с SQLite.

    Модули:
        models: Модели данных и инициализация БД
        repository: Репозитории для работы с данными

    Классы:
        User: Модель пользователя
        HistoryQuery: Модель истории запросов
        UserRepository: Репозиторий для работы с пользователями
        HistoryRepository: Репозиторий для работы с историей
"""
from .models import db, User, HistoryQuery, init_database
from .repository import UserRepository, HistoryRepository

__all__ = [
    'db', 'User', 'HistoryQuery', 'init_database',
    'UserRepository', 'HistoryRepository'
]