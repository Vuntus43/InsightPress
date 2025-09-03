from django.db import models
from news.models import NewsArticle


class Topic(models.Model):
    name = models.CharField(max_length=255)
    keywords = models.TextField()

    def __str__(self):
        return self.name


class NewsTopic(models.Model):
    news = models.OneToOneField(NewsArticle, on_delete=models.CASCADE)
    topic = models.ForeignKey(Topic, null=True, on_delete=models.SET_NULL)
    topic_distribution = models.JSONField()

    def __str__(self):
        return f"{self.news.title[:60]} → {self.topic.name if self.topic else 'Без темы'}"
