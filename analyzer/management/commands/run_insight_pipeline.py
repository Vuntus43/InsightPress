from django.core.management.base import BaseCommand, CommandError
from django.core.management import call_command


class Command(BaseCommand):
    help = 'Запускает полный пайплайн: парсинг, тональность, суммаризация, темы'

    def handle(self, *args, **options):
        steps = [
            ("📰 Сбор новостей (парсеры)", "collect_news"),
            ("🧠 Анализ тональности", "analyze_news"),
            ("📝 Суммаризация", "summarize_articles"),
            ("📚 Тематическое моделирование", "train_topic_model"),
        ]

        for description, command in steps:
            self.stdout.write(self.style.NOTICE(f"\n=== {description} ==="))
            try:
                call_command(command)
            except CommandError as e:
                self.stdout.write(self.style.ERROR(f"Ошибка при выполнении {command}: {e}"))
                continue

        self.stdout.write(self.style.SUCCESS("\n✅ Пайплайн завершён полностью."))
