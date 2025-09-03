from django.shortcuts import render, get_object_or_404
from django.utils.dateparse import parse_date
from django.db.models import Q, Count
from news.models import NewsArticle, Industry
from analyzer.models import NewsTopic
import json
from django.utils.safestring import mark_safe

def home_view(request):
    industries = Industry.objects.all()
    articles = NewsArticle.objects.select_related('industry').all()

    # 🔍 Фильтрация
    q = request.GET.get("q", "").strip()
    sentiment = request.GET.get("sentiment")
    date_str = request.GET.get("date")
    sort = request.GET.get("sort")

    if q:
        articles = articles.filter(
            Q(title__icontains=q) |
            Q(summary__icontains=q) |
            Q(content__icontains=q)
        )

    if sentiment:
        articles = articles.filter(sentiment=sentiment)

    if date_str:
        date = parse_date(date_str)
        if date:
            articles = articles.filter(published_at__date=date)

    if sort == "date":
        articles = articles.order_by("-published_at")
    elif sort == "tone":
        articles = articles.order_by("sentiment")
    elif sort == "title":
        articles = articles.order_by("title")

    # ⚙️ Предзагрузка тем, чтобы не было N+1 запроса
    topics = NewsTopic.objects.select_related('topic').filter(news__in=articles)
    topic_map = {t.news_id: t.topic for t in topics}

    # Прикрепляем темы вручную (если нужно использовать `article.topic` в шаблоне)
    for article in articles:
        article.topic = topic_map.get(article.id)

    return render(request, "news/home.html", {
        "industries": industries,
        "articles": articles,
        "industry_slug": None  # Для фильтрации в base.html
    })

# def industry_view(request, slug):
#     industry = get_object_or_404(Industry, slug=slug)
#     industries = Industry.objects.all()
#     articles = NewsArticle.objects.filter(industry=industry)
#
#     # --- Фильтры ---
#     q = request.GET.get("q", "").strip()
#     sentiment = request.GET.get("sentiment")
#     date_str = request.GET.get("date")
#     sort = request.GET.get("sort")
#
#     if q:
#         articles = articles.filter(
#             Q(title__icontains=q) |
#             Q(summary__icontains=q) |
#             Q(content__icontains=q)
#         )
#
#     if sentiment:
#         articles = articles.filter(sentiment=sentiment)
#
#     if date_str:
#         date = parse_date(date_str)
#         if date:
#             articles = articles.filter(published_at__date=date)
#
#     if sort == "date":
#         articles = articles.order_by("-published_at")
#     elif sort == "tone":
#         articles = articles.order_by("sentiment")
#     elif sort == "title":
#         articles = articles.order_by("title")
#
#     # --- Данные для графика по датам ---
#     date_distribution = (
#         articles
#         .values("published_at__date")
#         .annotate(count=Count("id"))
#         .order_by("published_at__date")
#     )
#     date_labels = [str(d["published_at__date"]) for d in date_distribution]
#     date_counts = [d["count"] for d in date_distribution]
#
#     # --- Данные по тональности ---
#     sentiment_distribution = (
#         articles
#         .values("sentiment")
#         .annotate(count=Count("id"))
#         .order_by("sentiment")
#     )
#     sentiment_labels = [d["sentiment"] for d in sentiment_distribution]
#     sentiment_counts = [d["count"] for d in sentiment_distribution]
#
#     # --- Топ-5 тем ---
#     top_topics = (
#         NewsTopic.objects
#         .filter(news__in=articles, topic__isnull=False)
#         .values("topic__keywords")
#         .annotate(count=Count("id"))
#         .order_by("-count")[:5]
#     )
#
#     context = {
#         "industries": industries,
#         "selected_industry": industry.name,
#         "industry_slug": slug,
#         "articles": articles,
#         "top_topics": top_topics,
#         "date_labels": mark_safe(json.dumps(date_labels)),
#         "date_counts": mark_safe(json.dumps(date_counts)),
#         "sentiment_labels": mark_safe(json.dumps(sentiment_labels)),
#         "sentiment_counts": mark_safe(json.dumps(sentiment_counts)),
#     }
#     return render(request, "news/industry.html", context)


def industry_view(request, slug):
    industry = get_object_or_404(Industry, slug=slug)
    industries = Industry.objects.all()
    articles_qs = NewsArticle.objects.filter(industry=industry).select_related('industry')

    # --- Фильтры ---
    q = request.GET.get("q", "").strip()
    sentiment = request.GET.get("sentiment")
    date_str = request.GET.get("date")
    sort = request.GET.get("sort")

    if q:
        articles_qs = articles_qs.filter(
            Q(title__icontains=q) |
            Q(summary__icontains=q) |
            Q(content__icontains=q)
        )

    if sentiment:
        articles_qs = articles_qs.filter(sentiment=sentiment)

    if date_str:
        date = parse_date(date_str)
        if date:
            articles_qs = articles_qs.filter(published_at__date=date)

    if sort == "date":
        articles_qs = articles_qs.order_by("-published_at")
    elif sort == "tone":
        articles_qs = articles_qs.order_by("sentiment")
    elif sort == "title":
        articles_qs = articles_qs.order_by("title")

    # --- Темы ---
    topic_map = {
        t.news_id: t.topic for t in NewsTopic.objects.select_related("topic").filter(news__in=articles_qs)
    }

    articles = []
    for article in articles_qs:
        article.topic = topic_map.get(article.id)
        articles.append(article)

    # --- График по датам ---
    date_distribution = (
        articles_qs
        .values("published_at__date")
        .annotate(count=Count("id"))
        .order_by("published_at__date")
    )
    date_labels = [str(d["published_at__date"]) for d in date_distribution]
    date_counts = [d["count"] for d in date_distribution]

    # --- Тональность ---
    sentiment_distribution = (
        articles_qs
        .values("sentiment")
        .annotate(count=Count("id"))
        .order_by("sentiment")
    )
    sentiment_labels = [d["sentiment"] for d in sentiment_distribution]
    sentiment_counts = [d["count"] for d in sentiment_distribution]

    # --- Топ-5 тем ---
    top_topics = (
        NewsTopic.objects
        .filter(news__in=articles_qs, topic__isnull=False)
        .values("topic__keywords")
        .annotate(count=Count("id"))
        .order_by("-count")[:5]
    )

    context = {
        "industries": industries,
        "selected_industry": industry.name,
        "industry_slug": slug,
        "articles": articles,
        "top_topics": top_topics,
        "date_labels": mark_safe(json.dumps(date_labels)),
        "date_counts": mark_safe(json.dumps(date_counts)),
        "sentiment_labels": mark_safe(json.dumps(sentiment_labels)),
        "sentiment_counts": mark_safe(json.dumps(sentiment_counts)),
    }
    return render(request, "news/industry.html", context)


def news_detail_view(request, pk):
    article = get_object_or_404(NewsArticle, pk=pk)
    topic = NewsTopic.objects.filter(news=article).first()
    industries = Industry.objects.all()

    context = {
        "article": article,
        "topic": topic.topic.keywords if topic and topic.topic else None,
        "industries": industries,  # <--- передаём
    }
    return render(request, "news/news_detail.html", context)