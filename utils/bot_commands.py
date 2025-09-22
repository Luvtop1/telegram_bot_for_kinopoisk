from telebot.types import BotCommand
from config import config

def set_default_commands(bot):
    """
        Устанавливает команды бота по умолчанию из конфигурации.

        Создает меню команд бота на основе списка DEFAULT_COMMANDS из конфигурации.
        Команды будут отображаться в интерфейсе пользователя как быстрые команды.

        Args:
            bot: Экземпляр телеграм бота для установки команд

        Returns:
            None
    """
    bot.set_my_commands(
        [BotCommand(*i) for i in config.DEFAULT_COMMANDS]
    )
