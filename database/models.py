"""
    Модуль моделей базы данных.

    Определяет ORM модели для работы с SQLite с использованием Peewee.

    Модели:
        User: Информация о пользователях бота
        HistoryQuery: История поисковых запросов пользователей

    Функции:
        create_tables: Создает таблицы в базе данных
        init_database: Инициализирует базу данных
"""
from peewee import *
from config import config
import datetime
import locale

# Установка локали для корректного отображения дат
try:
    locale.setlocale(locale.LC_ALL, 'ru_RU.UTF-8')
except:
    pass

db = SqliteDatabase(config.DB_PATH)

class BaseModel(Model):
    """Абстрактная базовая модель для всех моделей приложения."""
    class Meta:
        database = db

class User(BaseModel):
    """
        Модель пользователя Telegram.

        Атрибуты:
            user_id (int): Уникальный ID пользователя в Telegram
            first_name (str): Имя пользователя
            last_name (str): Фамилия пользователя (опционально)
            username (str): Username пользователя (опционально)
            created_at (datetime): Дата и время регистрации
    """
    user_id = IntegerField(unique=True)
    first_name = CharField(max_length=100, null=True)
    last_name = CharField(max_length=100, null=True)
    username = CharField(max_length=50, null=True)
    created_at = DateTimeField(default=datetime.datetime.now)

    class Meta:
        table_name = 'users'

    def __str__(self):
        """Строковое представление пользователя."""
        return f"User: {self.username or self.first_name}, ID: {self.user_id}"

class HistoryQuery(BaseModel):
    """
        Модель истории поисковых запросов.

        Атрибуты:
            user (ForeignKey): Ссылка на пользователя
            search_type (str): Тип поиска (by_name, high_rating, etc.)
            query_data (str): JSON строка с данными запроса
            results_count (int): Количество найденных результатов
            created_at (datetime): Время выполнения запроса
    """
    user = ForeignKeyField(User, backref='queries')
    search_type = CharField()  # 'by_name', 'high_rating', 'low_rating', 'high_budget', 'low_budget'
    query_data = CharField()   # JSON строка с данными запроса
    results_count = IntegerField(default=0)
    created_at = DateTimeField(default=datetime.datetime.now)

    class Meta:
        table_name = 'history_queries'
        indexes = (
            (('user', 'created_at'), False),
        )

    def __str__(self):
        """Человекочитаемое представление запроса истории."""
        from json import loads
        try:
            data = loads(self.query_data)
            if self.search_type == 'by_name':
                return f"🔍 Поиск по названию: '{data['query']}'\n📊 Найдено: {self.results_count}"
            elif self.search_type == 'high_rating':
                return f"⭐ Высокий рейтинг: '{data['genre']}'\n📊 Найдено: {self.results_count}"
            elif self.search_type == 'low_rating':
                return f"📉 Низкий рейтинг: '{data['genre']}'\n📊 Найдено: {self.results_count}"
            elif self.search_type == 'high_budget':
                return f"💰 Высокий бюджет: от ${data['min_budget']:,}\n📊 Найдено: {self.results_count}"
            elif self.search_type == 'low_budget':
                return f"💸 Низкий бюджет: до ${data['max_budget']:,}\n📊 Найдено: {self.results_count}"
        except:
            return f"Запрос от {self.created_at.strftime('%d.%m.%Y %H:%M')}"

def create_tables():
    """Создает все таблицы в базе данных, если они не существуют."""
    with db:
        db.create_tables([User, HistoryQuery])

def init_database():
    """Инициализирует базу данных, создавая необходимые таблицы."""
    create_tables()
