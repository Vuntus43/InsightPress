import requests
from bs4 import BeautifulSoup
from news_parser.parsers.base import BaseParser
import datetime
import re

class ITAutomationNewsParser(BaseParser):
    """
    Парсер новостей с iot.ru/news
    """
    URL = "https://iot.ru/news/"
    INDUSTRY_NAME = "IT и промышленная автоматизация"

    def clean_text(self, text: str) -> str:
        return re.sub(r"\s+", " ", text).replace("\xa0", " ").strip()

    def parse_date(self, raw_date: str):
        try:
            raw_date = self.clean_text(raw_date)
            return datetime.datetime.strptime(raw_date, "%d.%m.%Y")
        except Exception as e:
            self.log_warning(f"Ошибка разбора даты '{raw_date}': {e}")
            return None

    def get_news(self):
        news_list = []
        headers = {"User-Agent": "Mozilla/5.0"}

        try:
            response = requests.get(self.URL, headers=headers, timeout=10)
            if response.status_code != 200:
                self.log_warning(f"Не удалось загрузить страницу: {self.URL}")
                return []

            soup = BeautifulSoup(response.text, "html.parser")
            articles = soup.select("article.feed__item")

            if not articles:
                self.log_warning("На странице не найдено ни одной статьи.")
                return []

            for article in articles:
                try:
                    link_tag = article.select_one("a.feed__item-title.feed__item-title_primary")
                    if not link_tag:
                        continue

                    relative_url = link_tag.get("href")
                    url = f"https://iot.ru{relative_url}" if relative_url.startswith("/") else relative_url
                    title = self.clean_text(link_tag.get_text())

                    date_tag = article.select_one("time.date")
                    published_at = self.parse_date(date_tag.get_text()) if date_tag else None
                    if not published_at:
                        continue

                    # Парсим контент статьи
                    article_resp = requests.get(url, headers=headers, timeout=10)
                    if article_resp.status_code != 200:
                        self.log_warning(f"Не удалось загрузить статью: {url}")
                        continue

                    article_soup = BeautifulSoup(article_resp.text, "html.parser")
                    content_block = article_soup.select_one("div.news__text")
                    if not content_block:
                        self.log_warning(f"Контент не найден: {url}")
                        continue

                    # Собираем текст: и <p>, и <span>, и <br>
                    raw_parts = []
                    for el in content_block.find_all(['p', 'span']):
                        text = self.clean_text(el.get_text())
                        if text:
                            raw_parts.append(text)

                    # Также разбираем <br> вручную, если они есть вне тегов
                    for br in content_block.find_all("br"):
                        if br.next_sibling and isinstance(br.next_sibling, str):
                            text = self.clean_text(br.next_sibling)
                            if text:
                                raw_parts.append(text)

                    content = " ".join(raw_parts).strip()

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

                    print("✅ Получена новость:", title)
                    news_list.append(news_item)

                except Exception as e:
                    self.log_warning(f"Ошибка обработки статьи: {e}")

        except Exception as e:
            self.log_warning(f"Ошибка загрузки списка новостей: {e}")

        return news_list

