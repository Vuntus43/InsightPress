import requests
from bs4 import BeautifulSoup
from datetime import datetime
from news_parser.parsers.base import BaseParser


class FoodParser(BaseParser):
    INDUSTRY = "Пищевая промышленность"
    URL = "https://www.agroinvestor.ru/news/"

    def get_news(self):
        news_list = []

        try:
            response = requests.get(self.URL, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")

            items = soup.select("div.news__item.news__item--small")
            print(f"🔍 Найдено карточек: {len(items)}")

            for item in items:
                try:
                    info = item.select_one("div.news__item-info")
                    a_tag = info.select_one("a.news__item-desc")
                    title = a_tag.select_one("h3").get_text(strip=True)
                    url = "https://www.agroinvestor.ru" + a_tag["href"]

                    # Переход на страницу новости
                    article_response = requests.get(url, timeout=10)
                    article_response.raise_for_status()
                    article_soup = BeautifulSoup(article_response.text, "html.parser")

                    content_div = article_soup.select_one("div.article__body")
                    if not content_div:
                        print(f"⚠ Пропущено: контент не найден ({url})")
                        continue

                    content = content_div.get_text(separator="\n", strip=True)

                    # Дата публикации
                    date_div = article_soup.select_one("div.article__date")
                    if date_div:
                        date_str = date_div.get_text(strip=True)
                        published_at = self.parse_date(date_str)
                    else:
                        published_at = datetime.now()

                    news_list.append({
                        "title": title,
                        "url": url,
                        "published_at": published_at,
                        "content": content,
                        "industry": self.INDUSTRY,
                    })

                except Exception as e:
                    print(f"⚠ Ошибка при обработке карточки: {e}")
                    continue

        except Exception as e:
            print(f"❌ Ошибка при запросе главной страницы: {e}")

        return news_list

    def parse_date(self, date_str):
        """
        Пример строки: '30 июля 2025'
        """
        months = {
            "января": 1, "февраля": 2, "марта": 3, "апреля": 4, "мая": 5, "июня": 6,
            "июля": 7, "августа": 8, "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12
        }
        try:
            parts = date_str.strip().split()
            if len(parts) == 3:
                day = int(parts[0])
                month = months.get(parts[1].lower(), 1)
                year = int(parts[2])
                return datetime(year, month, day)
        except Exception:
            pass
        return datetime.now()
