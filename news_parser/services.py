from news.models import NewsArticle, Industry

def save_article(data):
    """
    Сохраняет новость, если она ещё не существует.
    """
    if NewsArticle.objects.filter(url=data["url"]).exists():
        return False

    # Ищем отрасль по названию
    industry_obj, created = Industry.objects.get_or_create(name=data["industry"])

    article = NewsArticle(
        title=data["title"],
        content=data["content"],
        url=data["url"],
        published_at=data["published_at"],
        industry=industry_obj,
    )
    article.save()
    return True
