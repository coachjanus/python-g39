# import csv
# import time
# from urllib.parse import urljoin
# import requests
# from bs4 import BeautifulSoup

# BASE_URL = "http://books.toscrape.com"
# START_URL = "http://books.toscrape.com"

# RATING_MAP = {
#     "One": 1,
#     "Two": 2,
#     "Three": 3,
#     "Four": 4,
#     "Five": 5,
# }


# def scrape_books(max_pages: int = 3) -> list[dict]:
#     books = []
#     current_url = START_URL
#     page = 1

#     while current_url and page <= max_pages:
#         print(f"Парсинг сторінки {page}: {current_url}")
#         response = requests.get(current_url, timeout=10)
#         response.raise_for_status()
#         # Вказуємо кодування явно, щоб уникнути проблем із символом фунта (£)
#         response.encoding = "utf-8"

#         soup = BeautifulSoup(response.text, "html.parser")
#         articles = soup.select("article.product_pod")

#         for article in articles:
#             # Повна назва знаходиться в атрибуті title тегу <a> всередині <h3>
#             title = article.select_one("h3 a")["title"]

#             # Ціна (наприклад, "£51.77")
#             price = article.select_one("p.price_color").get_text(strip=True)

#             # Наявність на складі
#             availability = article.select_one("p.instock.availability").get_text(
#                 strip=True
#             )

#             # Рейтинг зберігається як другий CSS-клас (наприклад, ["star-rating", "Three"])
#             rating_classes = article.select_one("p.star-rating")["class"]
#             rating = next(
#                 (RATING_MAP[c] for c in rating_classes if c in RATING_MAP), 0
#             )

#             # Посилання на сторінку книги
#             relative_link = article.select_one("h3 a")["href"]
#             book_url = urljoin(current_url, relative_link)

#             books.append({
#                 "title": title,
#                 "price": price,
#                 "availability": availability,
#                 "rating": rating,
#                 "url": book_url,
#             })

#         # Пошук кнопки "next" для переходу на наступну сторінку
#         next_btn = soup.select_one("li.next a")
#         if next_btn:
#             current_url = urljoin(current_url, next_btn["href"])
#             page += 1
#             time.sleep(0.5)  # Невелика затримка для ввічливого скрейпінгу
#         else:
#             break

#     return books


# def save_to_csv(books: list[dict], filename: str = "books.csv") -> None:
#     if not books:
#         return

#     with open(filename, mode="w", newline="", encoding="utf-8-sig") as file:
#         writer = csv.DictWriter(file, fieldnames=books[0].keys())
#         writer.writeheader()
#         writer.writerows(books)
#     print(f"Збережено {len(books)} книг у файл {filename}")



import csv
import re
import time
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

START_URL = "http://books.toscrape.com"

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


def parse_book_details(session: requests.Session, book_url: str) -> dict:
    """Парсить внутрішню сторінку книги для отримання опису, категорії, UPC та кількості."""
    response = session.get(book_url, timeout=10)
    response.raise_for_status()
    response.encoding = "utf-8"

    soup = BeautifulSoup(response.text, "html.parser")

    # 1. Категорія (3-й елемент у навігаційному ланцюжку: Home > Books > Category > Title) 
    # Береться з третього посилання у ul.breadcrumb (Home → Books → Назва категорії).
    breadcrumb_links = soup.select("ul.breadcrumb li a")
    category = breadcrumb_links[2].get_text(strip=True) if len(breadcrumb_links) > 2 else ""

    # 2. Опис книги (йде одразу після <div id="product_description">)
    # Опис (description): На сторінці книги сам текст опису знаходиться у звичайному тегу <p> без класів та ID, але він завжди стоїть одразу після <div id="product_description">. 
    # Метод .find_next_sibling("p") надійно знаходить саме цей абзац (і коректно повертає порожній рядок для поодиноких книг без опису).
    description = ""
    desc_header = soup.select_one("div#product_description")
    if desc_header:
        desc_p = desc_header.find_next_sibling("p")
        if desc_p:
            description = desc_p.get_text(strip=True)

    # 3. Таблиця Product Information (перетворюємо рядки <tr> у словник)
    product_info = {}
    for row in soup.select("table.table-striped tr"):
        key = row.select_one("th").get_text(strip=True)
        val = row.select_one("td").get_text(strip=True)
        product_info[key] = val
    # UPC та кількість (upc, stock_count): Таблиця Product Information парситься у словник, а регулярний вираз \((\d+)\s+available\) дістає точне число примірників з рядка на кшталт In stock (22 available).
    upc = product_info.get("UPC", "")
    availability_raw = product_info.get("Availability", "")

    # Витягуємо чисту кількість у наявності з рядка виду "In stock (22 available)"
    stock_match = re.search(r"\((\d+)\s+available\)", availability_raw)
    stock_count = int(stock_match.group(1)) if stock_match else 0

    return {
        "category": category,
        "upc": upc,
        "stock_count": stock_count,
        "description": description,
    }


def scrape_books(max_pages: int = 1) -> list[dict]:
    books = []
    current_url = START_URL
    page = 1

    # Використовуємо Session для перевикористання з'єднання
    with requests.Session() as session:
        while current_url and page <= max_pages:
            print(f"Парсинг каталогу, сторінка {page}...")
            response = session.get(current_url, timeout=10)
            response.raise_for_status()
            response.encoding = "utf-8"

            soup = BeautifulSoup(response.text, "html.parser")
            articles = soup.select("article.product_pod")

            for idx, article in enumerate(articles, start=1):
                title = article.select_one("h3 a")["title"]
                price = article.select_one("p.price_color").get_text(strip=True)

                rating_classes = article.select_one("p.star-rating")["class"]
                rating = next(
                    (RATING_MAP[c] for c in rating_classes if c in RATING_MAP), 0
                )

                relative_link = article.select_one("h3 a")["href"]
                book_url = urljoin(current_url, relative_link)

                print(f"  [{idx}/{len(articles)}] Завантаження деталей: {title[:40]}...")
                details = parse_book_details(session, book_url)

                books.append({
                    "title": title,
                    "category": details["category"],
                    "price": price,
                    "rating": rating,
                    "upc": details["upc"],
                    "stock_count": details["stock_count"],
                    "description": details["description"],
                    "url": book_url,
                })

                time.sleep(0.2)  # Невелика пауза між запитами

            next_btn = soup.select_one("li.next a")
            if next_btn:
                current_url = urljoin(current_url, next_btn["href"])
                page += 1
            else:
                break

    return books


def save_to_csv(books: list[dict], filename: str = "books_detailed.csv") -> None:
    if not books:
        return

    with open(filename, mode="w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=books[0].keys())
        writer.writeheader()
        writer.writerows(books)
    print(f"\nГотово! Збережено {len(books)} книг у файл {filename}")


def app():
    # Для тесту встановлено max_pages=1 (20 книг)
    scraped_data = scrape_books(max_pages=2)
    save_to_csv(scraped_data)

if __name__ == "__main__":
    # Змініть max_pages=50, щоб зібрати всі 1000 книг
    app()
# def app():
#     # Your existing code here
#     scraped_data = scrape_books(max_pages=10)
#     save_to_csv(scraped_data)