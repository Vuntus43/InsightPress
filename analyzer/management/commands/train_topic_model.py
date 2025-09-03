from django.core.management.base import BaseCommand
from news.models import NewsArticle
from analyzer.services import topic_modeling

class Command(BaseCommand):
    help = "Обучает или загружает LDA-модель и анализирует темы"

    def handle(self, *args, **options):
        self.stdout.write("Загрузка новостей...")
        news_qs = NewsArticle.objects.all()
        documents = [f"{news.title} {news.content}" for news in news_qs]

        if not documents:
            self.stdout.write(self.style.WARNING("Нет новостей для анализа."))
            return

        self.stdout.write(f"Найдено новостей: {len(documents)}")

        lda_model, dictionary, corpus = topic_modeling.load_lda_model()
        if lda_model and dictionary and corpus:
            self.stdout.write("📦 Загружена сохранённая модель.")
            # 🔐 Обрабатываем только те новости, на которых была обучена модель
            num_docs = len(corpus)
            news_qs = news_qs[:num_docs]
        else:
            self.stdout.write("🔄 Обучаем новую модель...")
            lda_model, corpus, dictionary, _, news_qs = topic_modeling.train_lda_model(documents, news_qs)
            topic_modeling.save_lda_model(lda_model, dictionary, corpus)
            self.stdout.write("💾 Модель сохранена.")

        self.stdout.write("Сохранение тем в БД...")
        topic_modeling.save_topics_to_db(lda_model)

        self.stdout.write("Присвоение тем новостям...")
        topic_modeling.assign_topics_to_news(lda_model, corpus, news_qs)

        self.stdout.write(self.style.SUCCESS("🎯 Тематический анализ завершён."))
