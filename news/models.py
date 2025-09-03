from django.db import models
from django.utils.text import slugify

SENTIMENT_CHOICES = [
    ("positive", "Положительная"),
    ("neutral", "Нейтральная"),
    ("negative", "Отрицательная"),
]

class Industry(models.Model):
    name = models.CharField("Отрасль", max_length=100, unique=True)
    slug = models.SlugField("Слаг", max_length=100, blank=True)

    class Meta:
        verbose_name = "Отрасль"
        verbose_name_plural = "Отрасли"

    def save(self, *args, **kwargs):
        if not self.slug or self.slug.strip() == "":
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class NewsArticle(models.Model):
    title = models.CharField("Заголовок", max_length=300)
    content = models.TextField("Содержимое статьи")
    url = models.URLField("Источник (URL)", unique=True)
    published_at = models.DateTimeField("Дата публикации")
    industry = models.ForeignKey(
        Industry,
        on_delete=models.CASCADE,
        related_name='articles',
        verbose_name="Отрасль"
    )
    created_at = models.DateTimeField("Добавлено в систему", auto_now_add=True)
    summary = models.TextField("Краткое содержание", blank=True, null=True)
    sentiment = models.CharField(
        max_length=10,
        choices=SENTIMENT_CHOICES,
        blank=True,
        null=True,
        verbose_name="Тональность"
    )
    class Meta:
        verbose_name = "Новость"
        verbose_name_plural = "Новости"
        ordering = ['-published_at']

    def __str__(self):
        return f"{self.title} ({self.published_at.date()})"
