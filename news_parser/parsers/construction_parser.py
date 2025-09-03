import requests
from bs4 import BeautifulSoup
from news_parser.parsers.base import BaseParser
import datetime
import re

class LarDevNewsParser(BaseParser):
    """
    Парсер новостей с сайта lar-dev.ru/news/ (Строительство и девелопмент)
    """
    URL = "https://lar-dev.ru/news/"
    INDUSTRY_NAME = "Строительство и девелопмент"

    def clean_text(self, text):
        return re.sub(r"\s+", " ", text).replace("\xa0", " ").strip()

    def parse_date(self, date_str):
        try:
            return datetime.datetime.strptime(date_str.strip(), "%d.%m.%Y")
        except Exception as e:
            self.log_warning(f"⚠️ Ошибка разбора даты '{date_str}': {e}")
            return None

    def extract_full_text(self, html_block):
        # Удалим скрипты и стили
        for tag in html_block(['script', 'style']):
            tag.decompose()

        # Преобразуем <br> в перенос строки
        for br in html_block.find_all('br'):
            br.replace_with('\n')

        # Удалим возможную аннотацию (первый <p> или <span>, если короткий)
        all_elements = html_block.find_all(['p', 'span'])
        if all_elements and len(all_elements[0].get_text(strip=True)) < 200:
            all_elements[0].decompose()

        # Получаем весь текст
        return self.clean_text(html_block.get_text(separator="\n", strip=True))

    def get_news(self):
        news_list = []
        headers = {"User-Agent": "Mozilla/5.0"}

        try:
            response = requests.get(self.URL, headers=headers, timeout=10)
            if response.status_code != 200:
                self.log_warning(f"⚠️ Не удалось загрузить страницу: {self.URL}")
                return news_list

            soup = BeautifulSoup(response.text, "html.parser")
            articles = soup.select("li.news-preview")

            for article in articles:
                try:
                    title_tag = article.select_one("p.news-preview__header")
                    date_tag = article.select_one("p.news-preview__date")
                    link_tag = article.select_one("a.news-preview__next.btn")

                    if not (title_tag and date_tag and link_tag):
                        continue

                    title = self.clean_text(title_tag.get_text())
                    date = self.parse_date(date_tag.get_text())
                    url = "https://lar-dev.ru" + link_tag["href"]

                    # Получение контента
                    article_response = requests.get(url, headers=headers, timeout=10)
                    if article_response.status_code != 200:
                        self.log_warning(f"⚠️ Не удалось открыть статью: {url}")
                        continue

                    article_soup = BeautifulSoup(article_response.text, "html.parser")
                    content_block = article_soup.select_one("div.tnews__text")
                    if not content_block:
                        self.log_warning(f"⚠️ Контент не найден: {url}")
                        continue

                    content = self.extract_full_text(content_block)
                    if not content:
                        self.log_warning(f"⚠️ Пустой контент: {url}")
                        continue

                    news_item = {
                        "title": title,
                        "url": url,
                        "published_at": date,
                        "content": content,
                        "industry": self.INDUSTRY_NAME,
                    }
                    news_list.append(news_item)
                except Exception as e:
                    self.log_warning(f"⚠️ Ошибка парсинга статьи: {e}")
        except Exception as e:
            self.log_warning(f"⚠️ Ошибка загрузки списка статей: {e}")

        return news_list
