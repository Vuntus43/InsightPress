import requests
from bs4 import BeautifulSoup
from news_parser.parsers.base import BaseParser
import datetime
import re

class ChemIndustryNewsParser(BaseParser):
    """
    Парсер новостей с mashnews.ru/ximicheskaya-promyishlennost.html
    """
    URL = "https://mashnews.ru/ximicheskaya-promyishlennost.html"
    INDUSTRY_NAME = "Химическая промышленность"

    def clean_text(self, text):
        return re.sub(r"\s+", " ", text).replace("\xa0", " ").strip()

    def log_warning(self, message):
        print(f"[⚠️] {message}")

    def parse_date(self, date_str):
        try:
            date_str = self.clean_text(date_str)  # Пример: "11 июля 2025 | 17:59"
            date_part, time_part = date_str.split("|")
            day, month_ru, year = date_part.strip().split()
            hour, minute = map(int, time_part.strip().split(":"))

            MONTHS_RU = {
                "янв": 1, "фев": 2, "мар": 3, "апр": 4, "мая": 5, "июн": 6,
                "июл": 7, "авг": 8, "сен": 9, "окт": 10, "ноя": 11, "дек": 12
            }

            month = MONTHS_RU.get(month_ru.lower())
            if not month:
                raise ValueError(f"Неизвестный месяц: {month_ru}")

            return datetime.datetime(int(year), month, int(day), hour, minute)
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
            cards = soup.select("div.col-6.col-md-3.col-lg-2")

            for card in cards:
                try:
                    a_tag = card.find("a", href=True)
                    title_tag = card.select_one("div.article-title")
                    date_tag = card.select_one("div.article-date")

                    if not a_tag or not title_tag or not date_tag:
                        continue

                    url = "https://mashnews.ru/" + a_tag["href"].lstrip("/")
                    title = self.clean_text(title_tag.text)
                    date_str = date_tag.text.strip()
                    published_at = self.parse_date(date_str)

                    if not published_at:
                        continue

                    # Получение контента
                    article_resp = requests.get(url, headers=headers, timeout=10)
                    if article_resp.status_code != 200:
                        self.log_warning(f"Не удалось открыть статью: {url}")
                        continue

                    article_soup = BeautifulSoup(article_resp.text, "html.parser")
                    content_blocks = article_soup.select("div.content")
                    if not content_blocks:
                        self.log_warning(f"Контент не найден: {url}")
                        continue

                    paragraphs = []
                    for block in content_blocks:
                        for p in block.find_all("p"):
                            text = p.get_text(strip=True)
                            if not text:
                                continue
                            if p.find("i") or "иллюстрац" in text.lower() or "фото:" in text.lower():
                                continue
                            paragraphs.append(self.clean_text(text))

                    content = " ".join(paragraphs)
                    if not content:
                        self.log_warning(f"Пустой контент: {url}")
                        continue

                    news_item = {
                        "title": title,
                        "url": url,
                        "published_at": published_at,
                        "content": content,
                        "industry": self.INDUSTRY_NAME,
                    }
                    print("Получена новость:", news_item)
                    news_list.append(news_item)

                except Exception as e:
                    self.log_warning(f"Ошибка парсинга карточки: {e}")

        except Exception as e:
            self.log_warning(f"Ошибка при загрузке главной страницы: {e}")

        return news_list
