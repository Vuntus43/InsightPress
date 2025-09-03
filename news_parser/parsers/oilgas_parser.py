import requests
from bs4 import BeautifulSoup
from news_parser.parsers.base import BaseParser
from datetime import datetime
from django.utils.timezone import make_aware
import time


class OilGasParser(BaseParser):
    """
    Парсер новостей с сайта oilcapital.ru (Нефтехимия и Нефтегаз)
    """

    BASE_URL = "https://oilcapital.ru"
    NEWS_URL = "https://oilcapital.ru/news"

    MONTHS_RU = {
        "января": 1, "февраля": 2, "марта": 3, "апреля": 4,
        "мая": 5, "июня": 6, "июля": 7, "августа": 8,
        "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12
    }

    def get_news(self):
        news_list = []
        headers = {"User-Agent": "Mozilla/5.0"}

        response = requests.get(self.NEWS_URL, headers=headers)
        if response.status_code != 200:
            print(f"⚠️ Не удалось получить страницу, статус {response.status_code}")
            return news_list

        soup = BeautifulSoup(response.text, "html.parser")

        # Объединяем десктопные и мобильные карточки
        desktop_articles = soup.find_all("div", class_="mb-8")
        mobile_articles = soup.find_all("a", class_="block")
        all_articles = desktop_articles + mobile_articles

        for article in all_articles:
            title_tag = None
            date_tag = None
            link_tag = None

            # Десктопная карточка
            if article.find("div", class_="DesktopListItem_title__zM5AO"):
                title_tag = article.find("div", class_="DesktopListItem_title__zM5AO")
                date_tag = article.find("div", class_="DesktopListItem_date__6zapE")
                link_tag = article.find("a", href=True)

            # Мобильная карточка
            elif article.find("div", class_="MobileListItem_title__RbW1"):
                title_tag = article.find("div", class_="MobileListItem_title__RbW1")
                date_tag = article.find("div", class_="MobileListItem_time__Mc1D4")
                link_tag = article if article.has_attr("href") else None

            if not title_tag or not date_tag or not link_tag:
                continue

            title = title_tag.text.strip()
            date_text = date_tag.text.strip()
            url = link_tag['href']
            if not url.startswith("http"):
                url = self.BASE_URL + url

            try:
                day, month_str, time_str = date_text.replace(",", "").split()
                day = int(day)
                month = self.MONTHS_RU.get(month_str.lower())
                if not month:
                    raise ValueError(f"Неизвестный месяц: {month_str}")
                dt_str = f"{datetime.now().year}-{month:02d}-{day:02d} {time_str}"
                published_at = make_aware(datetime.strptime(dt_str, "%Y-%m-%d %H:%M"))
            except Exception as e:
                print(f"⚠️ Ошибка парсинга даты: {e}")
                continue

            content = self._fetch_article_content(url, headers)

            news_item = {
                "title": title,
                "content": content,
                "url": url,
                "published_at": published_at,
                "industry": "Нефтехимия и Нефтегаз",
            }
            news_list.append(news_item)
            time.sleep(0.5)

        return news_list

    def _fetch_article_content(self, url, headers):
        try:
            response = requests.get(url, headers=headers)
            if response.status_code != 200:
                return ""

            soup = BeautifulSoup(response.text, "html.parser")
            content_block = soup.select_one("div.content-blocks.kind-common")
            if not content_block:
                print(f"⚠️ Контент не найден для {url}")
                return ""

            paragraphs = []
            for tag in content_block.find_all(["p", "div"]):
                class_attr = tag.get("class", [])
                if tag.name == "p" or "Common_common__yQJS3" in class_attr:
                    text = tag.get_text(strip=True)
                    if text:
                        paragraphs.append(text)

            return "\n".join(paragraphs)

        except Exception as e:
            print(f"⚠️ Ошибка получения контента: {e}")
            return ""
