import logging
import sys


def get_logger(name: str) -> logging.Logger:
    """
        Создает и настраивает логгер с указанным именем.

        Настраивает логгер для вывода в консоль и записи в файл с форматированием.
        Если логгер с таким именем уже существует, возвращает существующий экземпляр.

        Args:
            name (str): Имя логгера (обычно __name__ модуля)

        Returns:
            logging.Logger: Настроенный экземпляр логгера
    """
    logger = logging.getLogger(name)

    if not logger.handlers:
        logger.setLevel(logging.INFO)

        # Форматтер
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

        # Обработчик для вывода в консоль
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # Обработчик для записи в файл
        file_handler = logging.FileHandler('bot.log', encoding='utf-8')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger
