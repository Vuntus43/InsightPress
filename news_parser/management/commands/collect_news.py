from django.core.management.base import BaseCommand
from news_parser.parsers.metalinfo_parser import MetalInfoParser
from news_parser.parsers.food_parser import FoodParser
from news_parser.parsers.oilgas_parser import OilGasParser
from news_parser.parsers.energy_parser import EnergoNewsParser
from news_parser.parsers.transport_parser import TransportNewsParser
from news_parser.parsers.construction_parser import LarDevNewsParser
from news_parser.parsers.mechanical_engineering_parser import MashinostroenieNewsParser
from news_parser.parsers.chemical_industry_parser import ChemIndustryNewsParser
from news_parser.parsers.agro_news_parser import AgroXXINewsParser
from news_parser.parsers.automatic_parser import ITAutomationNewsParser
from news_parser.services import save_article


class Command(BaseCommand):
    help = "Собирает новости из всех подключённых источников"

    def handle(self, *args, **kwargs):
        parsers = [
            MetalInfoParser(),
            FoodParser(),
            OilGasParser(),
            EnergoNewsParser(),
            TransportNewsParser(),
            MashinostroenieNewsParser(),
            LarDevNewsParser(),
            ChemIndustryNewsParser(),
            AgroXXINewsParser(),
            ITAutomationNewsParser(),
        ]

        total_created = 0
        total_skipped = 0

        for parser in parsers:
            self.stdout.write(self.style.NOTICE(f"Запуск парсера: {parser.__class__.__name__}"))

            news_list = parser.get_news()
            self.stdout.write(f"Найдено новостей: {len(news_list)}")

            created, skipped = 0, 0
            for news in news_list:
                print(f"Получена новость: {news}")
                if save_article(news):
                    created += 1
                else:
                    skipped += 1

            self.stdout.write(f"Добавлено: {created}, Пропущено: {skipped}")
            total_created += created
            total_skipped += skipped

        self.stdout.write(self.style.SUCCESS(
            f"Парсинг завершён: всего добавлено {total_created}, пропущено {total_skipped}"
        ))
