"""
    Базовый класс для работы с Kinopoisk API.

    Содержит общую логику для выполнения HTTP запросов и обработки ошибок.
    Предоставляет методы для форматирования данных о фильмах.

    Классы:
        APIError: Базовое исключение для ошибок API
        BaseKinopoiskAPI: Абстрактный базовый класс для API кинопоиска

    Исключения:
        APIError: Вызывается при ошибках взаимодействия с API
"""
import requests
from typing import Optional, List, Dict, Any
from config import config
from utils.logger import get_logger

logger = get_logger(__name__)


class APIError(Exception):
    """Базовое исключение для ошибок API."""
    pass


class BaseKinopoiskAPI:
    """
        Базовый класс для работы с Kinopoisk API.

        Атрибуты:
            BASE_URL (str): Базовый URL для запросов к API фильмов
            SEARCH_URL (str): URL для поисковых запросов
            headers (dict): Заголовки HTTP запросов
            timeout (int): Таймаут запросов в секундах

        Методы:
            make_request: Выполняет HTTP запрос к API
            format_movie_data: Форматирует данные о фильмах для вывода
    """
    BASE_URL = "https://api.kinopoisk.dev/v1.4/movie"
    SEARCH_URL = "https://api.kinopoisk.dev/v1.4/movie/search"

    def __init__(self):
        """Инициализирует API клиент с настройками из конфигурации."""
        self.headers = {
            "accept": "application/json",
            "X-API-KEY": config.RAPID_API_KEY,
        }
        self.timeout = 30

    def make_request(self, url: str, params: Dict[str, Any]) -> Optional[List[Dict]]:
        """
            Выполняет HTTP GET запрос к API.

            Args:
                url (str): URL для запроса
                params (Dict[str, Any]): Параметры запроса

            Returns:
                Optional[List[Dict]]: Список фильмов или None при ошибке

            Raises:
                Логирует ошибки, но не вызывает исключения для устойчивости
        """
        try:
            response = requests.get(
                url,
                params=params,
                headers=self.headers,
                timeout=self.timeout
            )

            if response.status_code != 200:
                logger.error(f"API error: {response.status_code} - {response.text}")
                return None

            data = response.json()
            return data.get("docs", [])

        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            return None
        except ValueError as e:
            logger.error(f"JSON parsing failed: {e}")
            return None

    def format_movie_data(self, data: List[Dict]) -> List[str]:
        """
            Форматирует сырые данные о фильмах в читаемый текст.

            Args:
                data (List[Dict]): Список словарей с данными о фильмах

            Returns:
                List[str]: Список отформатированных строк с информацией о фильмах
        """
        formatted_data = []

        for movie in data:
            try:
                name = movie.get("name") or "Нет информации"
                alternative_name = movie.get("alternativeName") or "Нет информации"
                en_name = movie.get("enName") or "Нет информации"
                type_movie = movie.get("type") or "Нет информации"
                year = movie.get("year") or "Нет информации"
                description = movie.get("description") or "Нет информации"
                short_description = movie.get("shortDescription") or "Нет информации"
                length = movie.get("movieLength") or "0"
                movie_id = movie.get("id") or "Нет информации"

                formatted_text = (
                    f"🎬 Название: {name}\n\n"
                    f"📝 Альтернативное название: {alternative_name}\n\n"
                    f"🌍 Английское название: {en_name}\n\n"
                    f"📺 Тип: {type_movie}\n\n"
                    f"📅 Год выпуска: {year}\n\n"
                    f"📖 Описание: {description}\n\n"
                    f"ℹ️ Краткое описание: {short_description}\n\n"
                    f"⏱️ Длительность: {length} минут\n\n"
                    f"🔗 Ссылка на фильм: https://www.kinopoisk.ru/film/{movie_id}/"
                )
                formatted_data.append(formatted_text)

            except Exception as e:
                logger.error(f"Error formatting movie data: {e}")
                continue

        return formatted_data
