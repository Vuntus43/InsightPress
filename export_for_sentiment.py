from news.models import NewsArticle
from openpyxl import Workbook

wb = Workbook()
ws = wb.active
ws.title = "sentiment_dataset"

ws.append(["id", "title", "content", "sentiment"])

for article in NewsArticle.objects.filter(summary__isnull=False):
    content = article.content.strip().replace("\n", " ").replace("\r", " ")
    title = article.title.strip()
    ws.append([article.id, title, content, ""])


wb.save("sentiment_dataset.xlsx")
print("✅ Файл sentiment_dataset.xlsx успешно создан.")
