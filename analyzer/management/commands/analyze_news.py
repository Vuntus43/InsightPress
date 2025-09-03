from django.core.management.base import BaseCommand
from news.models import NewsArticle
from analyzer.services.sentiment import predict_sentiment

class Command(BaseCommand):
    help = 'Анализ тональности новостей'

    def handle(self, *args, **kwargs):
        articles = NewsArticle.objects.filter(sentiment__isnull=True)

        if not articles.exists():
            self.stdout.write('✔️ Все новости уже проанализированы.')
            return

        for article in articles:
            sentiment = predict_sentiment(article.content)
            article.sentiment = sentiment
            article.save(update_fields=['sentiment'])
            self.stdout.write(f'✅ Обработано: {article.id} — {sentiment}')

        self.stdout.write('🎉 Готово: тональность присвоена всем новым новостям.')
