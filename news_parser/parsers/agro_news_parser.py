import requests
from bs4 import BeautifulSoup
from news_parser.parsers.base import BaseParser
import datetime
import re

class AgroXXINewsParser(BaseParser):
    """
    Парсер новостей с agroxxi.ru/rossiiskie-agronovosti
    """
    URL = "https://www.agroxxi.ru/rossiiskie-agronovosti"
    INDUSTRY_NAME = "Сельское хозяйство и АПК"

    def clean_text(self, text):
        return re.sub(r"\s+", " ", text).replace("\xa0", " ").strip()

    def log_warning(self, message):
        print(f"[⚠️] {message}")

    def parse_date(self, raw_date):
        try:
            raw_date = self.clean_text(raw_date).lower()
            today = datetime.datetime.now()

            if "сегодня" in raw_date or "вчера" in raw_date:
                time_part = re.search(r"\d{1,2}:\d{2}", raw_date)
                hour, minute = map(int, time_part.group().split(":")) if time_part else (0, 0)

                if "сегодня" in raw_date:
                    date_obj = today
                else:  # "вчера"
                    date_obj = today - datetime.timedelta(days=1)

                return datetime.datetime(date_obj.year, date_obj.month, date_obj.day, hour, minute)

            # Обработка формата вида "9 июля 2025"
            match = re.match(r"(\d{1,2}) (\w+) (\d{4})", raw_date)
            if match:
                day, month_str, year = match.groups()
                months = {
                    "января": 1, "февраля": 2, "марта": 3, "апреля": 4,
                    "мая": 5, "июня": 6, "июля": 7, "августа": 8,
                    "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12,
                }
                month = months.get(month_str)
                if month:
                    return datetime.datetime(int(year), month, int(day))

            # Обработка нормального формата даты (на всякий случай)
            return datetime.datetime.strptime(raw_date, "%d.%m.%Y %H:%M")

        except Exception as e:
            self.log_warning(f"Ошибка разбора даты '{raw_date}': {e}")
            return None

    def get_news(self):
        news_list = []
        headers = {"User-Agent": "Mozilla/5.0"}

        try:
            resp = requests.get(self.URL, headers=headers, timeout=10)
            if resp.status_code != 200:
                self.log_warning(f"Не удалось загрузить страницу: {self.URL}")
                return news_list

            soup = BeautifulSoup(resp.text, "html.parser")
            articles = soup.select("article.slavecon")

            for article in articles:
                try:
                    a_tag = article.find("a", href=True)
                    date_div = article.select_one("div.slavecon-pubdate")
                    title_header = article.select_one("header.slavecon-title")

                    if not a_tag or not date_div or not title_header:
                        continue

                    url = "https://www.agroxxi.ru" + a_tag["href"]
                    title = self.clean_text(title_header.get_text())
                    published_at = self.parse_date(date_div.get_text())

                    if not published_at:
                        continue

                    # Получение статьи
                    art_resp = requests.get(url, headers=headers, timeout=10)
                    if art_resp.status_code != 200:
                        self.log_warning(f"Не удалось загрузить статью: {url}")
                        continue

                    art_soup = BeautifulSoup(art_resp.text, "html.parser")
                    content_block = art_soup.select_one("div.articleBody.con_text")

                    if not content_block:
                        self.log_warning(f"Контент не найден: {url}")
                        continue

                    paragraphs = []
                    for p in content_block.find_all("p"):
                        text = self.clean_text(p.get_text())
                        if text and "Источник:" not in text and "Оригинал статьи" not in text:
                            paragraphs.append(text)

                    content = " ".join(paragraphs).strip()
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
                    print("Получена новость:", news_item["title"])
                    news_list.append(news_item)

                except Exception as e:
                    self.log_warning(f"Ошибка парсинга статьи: {e}")

        except Exception as e:
            self.log_warning(f"Ошибка загрузки ленты: {e}")

        return news_list
