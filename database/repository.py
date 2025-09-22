from typing import Optional, List
from peewee import DoesNotExist
from .models import User, HistoryQuery
import json

class UserRepository:
    """
        Репозиторий для работы с пользователями в базе данных.
        Предоставляет методы для создания и получения пользователей.
    """
    @staticmethod
    def get_or_create_user(user_id: int, **kwargs) -> User:
        """
            Получить или создать пользователя
            Args:
                user_id (int): Уникальный идентификатор пользователя
                **kwargs: Дополнительные параметры для создания пользователя
            Returns:
                User: Существующий или созданный пользователь
        """
        try:
            user = User.get(User.user_id == user_id)
        except DoesNotExist:
            user = User.create(user_id=user_id, **kwargs)
        return user

    @staticmethod
    def get_user(user_id: int) -> Optional[User]:
        """
            Получить пользователя по ID
            Args:
                user_id (int): Уникальный идентификатор пользователя
            Returns:
                Optional[User]: Объект пользователя или None, если не найден
        """
        try:
            return User.get(User.user_id == user_id)
        except DoesNotExist:
            return None

class HistoryRepository:
    """
        Репозиторий для работы с историей поисковых запросов.
        Предоставляет методы для управления историей запросов пользователей.
    """
    @staticmethod
    def add_query(user: User, search_type: str, query_data: dict, results_count: int = 0) -> HistoryQuery:
        """
            Добавить запрос в историю

            Args:
                user (User): Объект пользователя
                search_type (str): Тип поиска
                query_data (dict): Данные запроса (сериализуются в JSON)
                results_count (int, optional): Количество найденных результатов. По умолчанию 0.

            Returns:
                HistoryQuery: Созданная запись истории
        """
        return HistoryQuery.create(
            user=user,
            search_type=search_type,
            query_data=json.dumps(query_data),
            results_count=results_count
        )

    @staticmethod
    def get_user_history(user: User, limit: int = 10) -> List[HistoryQuery]:
        """
            Получить историю запросов пользователя

            Args:
                user (User): Объект пользователя
                limit (int, optional): Максимальное количество записей. По умолчанию 10.

            Returns:
                List[HistoryQuery]: Список записей истории, отсортированных по дате (новые сначала)
        """
        return (HistoryQuery
                .select()
                .where(HistoryQuery.user == user)
                .order_by(HistoryQuery.created_at.desc())
                .limit(limit))

    @staticmethod
    def clear_user_history(user: User) -> int:
        """
            Очистить историю пользователя

            Args:
                user (User): Объект пользователя

            Returns:
                int: Количество удаленных записей
        """
        return HistoryQuery.delete().where(HistoryQuery.user == user).execute()
