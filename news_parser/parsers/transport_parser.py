import requests
from bs4 import BeautifulSoup
from news_parser.parsers.base import BaseParser
import datetime
import re

class TransportNewsParser(BaseParser):
    """
    Парсер новостей с сайта infranews.ru (Транспорт и логистика)
    """
    URL = "https://www.infranews.ru/category/novosti/"
    INDUSTRY_NAME = "Транспорт и логистика"

    MONTHS_RU = {
        "января": 1, "февраля": 2, "марта": 3, "апреля": 4, "мая": 5, "июня": 6,
        "июля": 7, "августа": 8, "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12
    }

    def clean_text(self, text):
        return re.sub(r"\s+", " ", text).replace("\xa0", " ").strip()

    def parse_date(self, date_str):
        try:
            # Пример строки: "11 июля, 2025, 12:31"
            date_str = self.clean_text(date_str)
            parts = date_str.split(",")
            if len(parts) != 3:
                raise ValueError("Некорректный формат даты")

            day_str, month_ru = parts[0].strip().split()
            day = int(day_str)
            month = self.MONTHS_RU.get(month_ru.lower())
            year = int(parts[1].strip())
            hour, minute = map(int, parts[2].strip().split(":"))

            return datetime.datetime(year, month, day, hour, minute)

        except Exception as e:
            self.log_warning(f"Ошибка разбора даты '{date_str}': {e}")
            return None

    def get_news(self):
        news_list = []
        headers = {"User-Agent": "Mozilla/5.0"}

        try:
            response = requests.get(self.URL, headers=headers, timeout=10)
            if response.status_code != 200:
                self.log_warning(f"Не удалось загрузить страницу: {self.URL}")
                return news_list

            soup = BeautifulSoup(response.text, "html.parser")
            articles = soup.select("li.post-item.clearfix")

            for article in articles:
                try:
                    link_tag = article.select_one("h2.custom-font a")
                    date_tag = article.select_one("span.meta")
                    if not link_tag or not date_tag:
                        continue

                    url = link_tag["href"].strip()
                    title = self.clean_text(link_tag.get_text())
                    date_str = date_tag.get_text(strip=True)
                    published_at = self.parse_date(date_str)

                    if not published_at:
                        continue

                    # Запрос контента
                    article_response = requests.get(url, headers=headers, timeout=10)
                    if article_response.status_code != 200:
                        self.log_warning(f"⚠️ Не удалось открыть статью: {url}")
                        continue

                    article_soup = BeautifulSoup(article_response.text, "html.parser")
                    content_block = article_soup.select_one("div.single-review-content.clearfix")
                    if not content_block:
                        self.log_warning(f"⚠️ Контент не найден: {url}")
                        continue

                    paragraphs = content_block.find_all("p")
                    content = " ".join(self.clean_text(p.get_text()) for p in paragraphs)
                    if not content:
                        self.log_warning(f"⚠️ Пустой контент: {url}")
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
                    self.log_warning(f"⚠️ Ошибка парсинга статьи: {e}")

        except Exception as e:
            self.log_warning(f"⚠️ Ошибка при загрузке списка статей: {e}")

        return news_list
