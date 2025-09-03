from django.contrib import admin
from .models import Industry, NewsArticle

@admin.register(Industry)
class IndustryAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'industry', 'published_at']
    list_filter = ['industry', 'published_at']
    search_fields = ['title', 'content']
    readonly_fields = ['created_at']
