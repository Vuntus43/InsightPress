import requests
from bs4 import BeautifulSoup
from news_parser.parsers.base import BaseParser
import datetime
import re


class EnergoNewsParser(BaseParser):
    """
    Парсер новостей с сайта novostienergetiki.ru
    """
    URL = "https://novostienergetiki.ru/"
    INDUSTRY_NAME = "Энергетика"

    MONTHS_RU = {
        "январь": 1, "февраль": 2, "март": 3, "апрель": 4, "май": 5, "июнь": 6,
        "июль": 7, "август": 8, "сентябрь": 9, "октябрь": 10, "ноябрь": 11, "декабрь": 12
    }

    def clean_text(self, text):
        return re.sub(r"\s+", " ", text).replace("\xa0", " ").strip()

    def parse_date(self, date_str):
        try:
            # Удаляем лишнее: всё до запятой и после слэша
            if ',' in date_str:
                date_str = date_str.split(',', 1)[1].strip()
            if '/' in date_str:
                date_str = date_str.split('/', 1)[0].strip()

            # Ожидается: "4 Июль 2025"
            day, month_ru, year = date_str.split()

            month = self.MONTHS_RU.get(month_ru.lower())
            if not month:
                raise ValueError(f"Неизвестный месяц: {month_ru}")

            return datetime.datetime(int(year), month, int(day))

        except Exception as e:
            print(f"⚠️ Ошибка разбора даты '{date_str}': {e}")
            return None

    def get_news(self):
        news_list = []
        headers = {"User-Agent": "Mozilla/5.0"}

        response = requests.get(self.URL, headers=headers)
        if response.status_code != 200:
            print(f"Не удалось получить главную страницу, статус {response.status_code}")
            return news_list

        soup = BeautifulSoup(response.text, "html.parser")
        articles = soup.select("div.featuredSmallPost")[:10]

        for article in articles:
            try:
                link_tag = article.select_one("h2.bigPostTitle a")
                date_tag = article.select_one("span.featuredPostMeta")
                if not link_tag or not date_tag:
                    continue

                title = self.clean_text(link_tag.text)
                url = link_tag["href"].strip()
                date_str = self.clean_text(date_tag.text)
                published_at = self.parse_date(date_str)

                if not published_at:
                    continue

                # Переход на статью
                article_response = requests.get(url, headers=headers)
                if article_response.status_code != 200:
                    print(f"⚠️ Не удалось открыть статью: {url}")
                    continue

                article_soup = BeautifulSoup(article_response.text, "html.parser")
                content_block = article_soup.select_one("div.post")
                if not content_block:
                    print(f"⚠️ Контент не найден для {url}")
                    continue

                paragraphs = content_block.find_all("p")
                content = " ".join([
                    self.clean_text(p.get_text())
                    for p in paragraphs if self.clean_text(p.get_text())
                ])

                if not content:
                    print(f"⚠️ Пустой контент у {url}")
                    continue

                news_item = {
                    "title": title,
                    "url": url,
                    "published_at": published_at,
                    "content": content,
                    "industry": self.INDUSTRY_NAME,
                }
                news_list.append(news_item)

            except Exception as e:
                print(f"⚠️ Ошибка парсинга статьи: {e}")

        return news_list
