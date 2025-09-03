import requests
from bs4 import BeautifulSoup
from news_parser.parsers.base import BaseParser
import datetime
import re

class MetalInfoParser(BaseParser):
    """
    Парсер новостей с сайта Metalinfo.ru
    """
    URL = "https://www.metalinfo.ru/ru/news/"

    MONTHS_RU = {
        "января": 1,
        "февраля": 2,
        "марта": 3,
        "апреля": 4,
        "мая": 5,
        "июня": 6,
        "июля": 7,
        "августа": 8,
        "сентября": 9,
        "октября": 10,
        "ноября": 11,
        "декабря": 12
    }

    def parse_date(self, date_str):
        try:
            date_str = date_str.replace("г.", "").replace("\xa0", " ").strip()
            date_str = re.sub(r"\s+", " ", date_str)

            parts = date_str.split(",")
            date_part = parts[0].strip()
            time_part = parts[1].strip() if len(parts) > 1 else "00:00"

            day, month_ru, year = date_part.split()
            month = self.MONTHS_RU.get(month_ru.lower())
            if not month:
                raise ValueError(f"Неизвестный месяц: {month_ru}")

            hour, minute = map(int, time_part.split(":"))

            return datetime.datetime(int(year), month, int(day), hour, minute)

        except Exception as e:
            print(f"Ошибка разбора даты '{date_str}': {e}")
            return None

    def get_news(self):
        news_list = []
        headers = {"User-Agent": "Mozilla/5.0"}

        response = requests.get(self.URL, headers=headers, timeout=10, verify=False)
        if response.status_code != 200:
            print(f"Не удалось получить страницу, статус {response.status_code}")
            return news_list

        soup = BeautifulSoup(response.text, "html.parser")
        articles = soup.select("div.news-block")

        for article in articles:
            title_tag = article.select_one("h2.news-title")
            link_tag = article.select_one("a")
            content_tag = article.select_one("div.news-annotation")
            date_tag = article.select_one("small.news-date")

            if not title_tag or not link_tag or not date_tag:
                continue

            title = title_tag.text.strip()
            url = "https://www.metalinfo.ru" + link_tag.get("href", "")
            content = content_tag.text.strip() if content_tag else ""

            published_at_raw = date_tag.text.strip()
            print(f"Сырая дата: {published_at_raw}")

            published_at = self.parse_date(published_at_raw)

            if not published_at:
                print(f"⚠️ Пропуск новости без даты: {title}")
                continue

            news_item = {
                "title": title,
                "content": content,
                "url": url,
                "published_at": published_at,
                "industry": "Металлургия",
            }

            news_list.append(news_item)

        return news_list
