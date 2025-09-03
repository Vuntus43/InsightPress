from abc import ABC, abstractmethod

class BaseParser(ABC):
    """
    Абстрактный базовый класс для всех парсеров.
    """

    @abstractmethod
    def get_news(self):
        """
        Метод должен вернуть список новостей:
        [
            {
                "title": '...',
                "content": '...',
                "url": '...',
                "published_at": '...',
                "industry": '...'
            },
            ...
        ]
        """
        pass

    def log_warning(self, message):
        print(f"[⚠️ WARNING] {message}")
