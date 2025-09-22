"""
    Пакет для работы с внешними API.

    Модули:
        movie_api: Реализация API для работы с кинопоиском
        base_api: Базовый класс для API клиентов

    Классы:
        MovieAPI: Основной класс для поиска фильмов
        movie_api: Глобальный экземпляр MovieAPI
"""
from .movie_api import movie_api, MovieAPI

__all__ = ['movie_api', 'MovieAPI']