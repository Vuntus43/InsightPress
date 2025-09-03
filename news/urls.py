from django.urls import path
from .views import home_view, industry_view, news_detail_view

app_name = 'news'

urlpatterns = [
    path('', home_view, name='home'),
    path("industry/<slug:slug>/", industry_view, name="industry"),
    path('news/<int:pk>/', news_detail_view, name='news_detail'),

]
