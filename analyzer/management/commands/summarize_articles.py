from django.core.management.base import BaseCommand
from news.models import NewsArticle
from analyzer.services.summarization import summarize_text


class Command(BaseCommand):
    help = "Генерация краткого содержания новостей (экстрактивная суммаризация)"

    def handle(self, *args, **options):
        articles = NewsArticle.objects.filter(summary__isnull=True).exclude(content="")

        if not articles.exists():
            self.stdout.write("❗️ Нет новостей для суммаризации.")
            return

        total = articles.count()
        success = 0

        for article in articles:
            self.stdout.write(f"\n🔹 {article.title} ({article.published_at.date()})")

            summary = summarize_text(article.content, num_sentences=3)

            if summary.strip().lower().startswith("недостаточно содержательного текста"):
                self.stdout.write("⚠️ Пропущено: недостаточно содержательного текста.")
                continue

            article.summary = summary
            article.save(update_fields=["summary"])
            self.stdout.write("✅ Суммаризация сохранена.")
            success += 1

        self.stdout.write(self.style.SUCCESS(f"\n🎉 Завершено: {success} из {total} суммаризаций сохранено."))
