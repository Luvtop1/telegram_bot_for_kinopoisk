"""
    Специализированный API клиент для поиска фильмов.

    Наследует базовый функционал от BaseKinopoiskAPI и добавляет
    специфические методы для различных типов поиска фильмов.

    Классы:
        MovieAPI: Основной класс для поиска фильмов с фильтрами

    Методы поиска:
        search_by_name: Поиск по названию
        search_by_filters: Универсальный поиск с фильтрами
        search_high_rating: Фильмы с высоким рейтингом
        search_low_rating: Фильмы с низким рейтингом
        search_high_budget: Фильмы с высоким бюджетом
        search_low_budget: Фильмы с низким бюджетом
"""
from typing import Dict, Any, List, Optional
from .base_api import BaseKinopoiskAPI
from utils.logger import get_logger

logger = get_logger(__name__)


class MovieAPI(BaseKinopoiskAPI):
    """
        API клиент для расширенного поиска фильмов.

        Предоставляет методы для поиска фильмов по различным критериям:
        названию, рейтингу, бюджету и другим параметрам.

        Наследует:
            BaseKinopoiskAPI: Базовый функционал работы с API
    """
    def search_by_name(self, query: str, limit: int = 10) -> Optional[List[Dict]]:
        """
            Поиск фильмов по названию или ключевым словам.
            Args:
                query (str): Поисковый запрос (название фильма)
                limit (int, optional): Максимальное количество результатов. Defaults to 10.
            Returns:
                Optional[List[Dict]]: Список найденных фильмов или None
        """
        params = {
            "query": query,
            "limit": limit,
        }
        return self.make_request(self.SEARCH_URL, params)

    def search_by_filters(self, filters: Dict[str, Any]) -> Optional[List[Dict]]:
        """
            Универсальный поиск фильмов с применением фильтров.

            Args:
                filters (Dict[str, Any]): Словарь с параметрами фильтрации:
                    - genre: Жанр фильма
                    - budget_range: Диапазон бюджета (min, max)
                    - rating_range: Диапазон рейтинга IMDB
                    - year_range: Диапазон годов выпуска
                    - sort_field: Поле для сортировки
                    - sort_type: Тип сортировки (1 - по возрастанию, -1 - по убыванию)
                    - limit: Лимит результатов

            Returns:
                Optional[List[Dict]]: Отсортированный список фильмов или None
        """
        params = {
            "limit": filters.get("limit", 10),
            "notNullFields": ["name", "poster.url", "year", "rating.imdb", "rating.kp"],
            "selectFields": ["poster", "name", "type", "year", "rating", "genres", "movieLength", "id"]
        }

        if filters.get("genre"):
            params["genres.name"] = filters["genre"]
        if filters.get("budget_range"):
            min_budget, max_budget = filters["budget_range"]
            if min_budget and max_budget:
                params["budget.value"] = f"{min_budget}-{max_budget}"
            elif min_budget:
                params["budget.value"] = f"{min_budget}-"
            elif max_budget:
                params["budget.value"] = f"-{max_budget}"
        if filters.get("rating_range"):
            params["rating.imdb"] = filters["rating_range"]
        if filters.get("year_range"):
            params["year"] = filters["year_range"]
        if filters.get("sort_field"):
            params["sortField"] = filters["sort_field"]
            params["sortType"] = filters.get("sort_type", "-1")

        return self.make_request(self.BASE_URL, params)

    def search_high_rating(self, genre: str, limit: int = 10) -> Optional[List[Dict]]:
        """
            Поиск фильмов с высоким рейтингом IMDB (6-10) по жанру.

            Args:
                genre (str): Жанр для поиска (например, "фантастика", "комедия")
                limit (int, optional): Количество результатов. Defaults to 10.

            Returns:
                Optional[List[Dict]]: Список фильмов, отсортированных по рейтингу (убывание)
        """
        filters = {
            "genre": genre,
            "limit": limit,
            "rating_range": "6-10",
            "sort_field": "rating.imdb",
            "sort_type": "-1",
            "year_range": "1874-2050"
        }
        return self.search_by_filters(filters)

    def search_low_rating(self, genre: str, limit: int = 10) -> Optional[List[Dict]]:
        """
            Поиск фильмов с низким рейтингом IMDB (1-6) по жанру.

            Args:
                genre (str): Жанр для поиска
                limit (int, optional): Количество результатов. Defaults to 10.

            Returns:
                Optional[List[Dict]]: Список фильмов, отсортированных по рейтингу (возрастание)
        """
        filters = {
            "genre": genre,
            "limit": limit,
            "rating_range": "1-6",
            "sort_field": "rating.imdb",
            "sort_type": "1",
            "year_range": "1874-2050"
        }
        return self.search_by_filters(filters)

    def search_high_budget(self, min_budget: int, limit: int = 10) -> Optional[List[Dict]]:
        """
            Поиск фильмов с бюджетом выше указанного значения.

            Args:
                min_budget (int): Минимальный бюджет в долларах
                limit (int, optional): Количество результатов. Defaults to 10.

            Returns:
                Optional[List[Dict]]: Список фильмов, отсортированных по бюджету (убывание)
        """
        filters = {
            "limit": limit,
            "budget_range": (min_budget, None),
            "sort_field": "budget.value",
            "sort_type": "-1",
            "year_range": "1874-2050"
        }
        return self.search_by_filters(filters)

    def search_low_budget(self, max_budget: int, limit: int = 10) -> Optional[List[Dict]]:
        """
            Поиск фильмов с бюджетом ниже указанного значения.

            Args:
                max_budget (int): Максимальный бюджет в долларах
                limit (int, optional): Количество результатов. Defaults to 10.

            Returns:
                Optional[List[Dict]]: Список фильмов, отсортированных по бюджету (возрастание)
        """
        filters = {
            "limit": limit,
            "budget_range": (None, max_budget),
            "sort_field": "budget.value",
            "sort_type": "1",
            "year_range": "1874-2050"
        }
        return self.search_by_filters(filters)


# Единый экземпляр API для использования во всем приложении
movie_api = MovieAPI()
