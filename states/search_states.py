from telebot.handler_backends import State, StatesGroup


class SearchStates(StatesGroup):
    """
       Группа состояний для процесса поиска фильмов.

       Определяет состояния, в которых находится пользователь во время различных сценариев поиска.
    """
    # Поиск по названию
    waiting_name = State()

    # Поиск по рейтингу (высокий и низкий)
    waiting_rating_genre_high = State()
    waiting_rating_genre_low = State()
    waiting_rating_count_high = State()
    waiting_rating_count_low = State()

    # Поиск по бюджету (высокий и низкий)
    waiting_budget_amount_high = State()
    waiting_budget_amount_low = State()
    waiting_budget_count_high = State()
    waiting_budget_count_low = State()


class UserStates(StatesGroup):
    """
        Группа состояний для основных пользовательских действий.

        Состояния для базовых команд и взаимодействий с пользователем.
    """
    start = State()
    help = State()


class HistoryState(StatesGroup):
    """
        Группа состояний для работы с историей запросов.

        Определяет состояния, связанные с просмотром и управлением историей поиска.
    """
    viewing = State() # Состояние просмотра истории запросов пользователя