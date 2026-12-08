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
# ===============================================================



# import csv
# import re
# import time
# from urllib.parse import urljoin
# import requests
# from bs4 import BeautifulSoup

# START_URL = "http://books.toscrape.com"

# RATING_MAP = {
#     "One": 1,
#     "Two": 2,
#     "Three": 3,
#     "Four": 4,
#     "Five": 5,
# }


# def parse_book_details(session: requests.Session, book_url: str) -> dict:
#     """Парсить внутрішню сторінку книги для отримання опису, категорії, UPC та кількості."""
#     response = session.get(book_url, timeout=10)
#     response.raise_for_status()
#     response.encoding = "utf-8"

#     soup = BeautifulSoup(response.text, "html.parser")

#     # 1. Категорія (3-й елемент у навігаційному ланцюжку: Home > Books > Category > Title) 
#     # Береться з третього посилання у ul.breadcrumb (Home → Books → Назва категорії).
#     breadcrumb_links = soup.select("ul.breadcrumb li a")
#     category = breadcrumb_links[2].get_text(strip=True) if len(breadcrumb_links) > 2 else ""

#     # 2. Опис книги (йде одразу після <div id="product_description">)
#     # Опис (description): На сторінці книги сам текст опису знаходиться у звичайному тегу <p> без класів та ID, але він завжди стоїть одразу після <div id="product_description">. 
#     # Метод .find_next_sibling("p") надійно знаходить саме цей абзац (і коректно повертає порожній рядок для поодиноких книг без опису).
#     description = ""
#     desc_header = soup.select_one("div#product_description")
#     if desc_header:
#         desc_p = desc_header.find_next_sibling("p")
#         if desc_p:
#             description = desc_p.get_text(strip=True)

#     # 3. Таблиця Product Information (перетворюємо рядки <tr> у словник)
#     product_info = {}
#     for row in soup.select("table.table-striped tr"):
#         key = row.select_one("th").get_text(strip=True)
#         val = row.select_one("td").get_text(strip=True)
#         product_info[key] = val
#     # UPC та кількість (upc, stock_count): Таблиця Product Information парситься у словник, а регулярний вираз \((\d+)\s+available\) дістає точне число примірників з рядка на кшталт In stock (22 available).
#     upc = product_info.get("UPC", "")
#     availability_raw = product_info.get("Availability", "")

#     # Витягуємо чисту кількість у наявності з рядка виду "In stock (22 available)"
#     stock_match = re.search(r"\((\d+)\s+available\)", availability_raw)
#     stock_count = int(stock_match.group(1)) if stock_match else 0

#     return {
#         "category": category,
#         "upc": upc,
#         "stock_count": stock_count,
#         "description": description,
#     }


# def scrape_books(max_pages: int = 1) -> list[dict]:
#     books = []
#     current_url = START_URL
#     page = 1

#     # Використовуємо Session для перевикористання з'єднання
#     with requests.Session() as session:
#         while current_url and page <= max_pages:
#             print(f"Парсинг каталогу, сторінка {page}...")
#             response = session.get(current_url, timeout=10)
#             response.raise_for_status()
#             response.encoding = "utf-8"

#             soup = BeautifulSoup(response.text, "html.parser")
#             articles = soup.select("article.product_pod")

#             for idx, article in enumerate(articles, start=1):
#                 title = article.select_one("h3 a")["title"]
#                 price = article.select_one("p.price_color").get_text(strip=True)

#                 rating_classes = article.select_one("p.star-rating")["class"]
#                 rating = next(
#                     (RATING_MAP[c] for c in rating_classes if c in RATING_MAP), 0
#                 )

#                 relative_link = article.select_one("h3 a")["href"]
#                 book_url = urljoin(current_url, relative_link)

#                 print(f"  [{idx}/{len(articles)}] Завантаження деталей: {title[:40]}...")
#                 details = parse_book_details(session, book_url)

#                 books.append({
#                     "title": title,
#                     "category": details["category"],
#                     "price": price,
#                     "rating": rating,
#                     "upc": details["upc"],
#                     "stock_count": details["stock_count"],
#                     "description": details["description"],
#                     "url": book_url,
#                 })

#                 time.sleep(0.2)  # Невелика пауза між запитами

#             next_btn = soup.select_one("li.next a")
#             if next_btn:
#                 current_url = urljoin(current_url, next_btn["href"])
#                 page += 1
#             else:
#                 break

#     return books


# def save_to_csv(books: list[dict], filename: str = "books_detailed.csv") -> None:
#     if not books:
#         return

#     with open(filename, mode="w", newline="", encoding="utf-8-sig") as file:
#         writer = csv.DictWriter(file, fieldnames=books[0].keys())
#         writer.writeheader()
#         writer.writerows(books)
#     print(f"\nГотово! Збережено {len(books)} книг у файл {filename}")


# def scrape():
#     # Для тесту встановлено max_pages=1 (20 книг)
#     scraped_data = scrape_books(max_pages=1)
#     save_to_csv(scraped_data)

# if __name__ == "__main__":
#     # Змініть max_pages=50, щоб зібрати всі 1000 книг
#     scrape()
    
    
    
    

# ===============================================================

# import asyncio
# import csv
# import re
# import time
# from urllib.parse import urljoin
# import httpx
# from bs4 import BeautifulSoup

# BASE_CATALOGUE_URL = "http://books.toscrape.com"
# MAX_CONCURRENT_REQUESTS = 15  # Ліміт одночасних запитів

# RATING_MAP = {
#     "One": 1,
#     "Two": 2,
#     "Three": 3,
#     "Four": 4,
#     "Five": 5,
# }


# async def fetch_html(
#     client: httpx.AsyncClient, url: str, semaphore: asyncio.Semaphore
# ) -> str:
#     """Асинхронно завантажує HTML сторінки з урахуванням ліміту паралельних запитів."""
#     async with semaphore:
#         response = await client.get(url)
#         response.raise_for_status()
#         response.encoding = "utf-8"
#         return response.text


# def parse_catalogue_page(html: str, page_url: str) -> list[dict]:
#     """Витягує базову інформацію та посилання на книги зі сторінки каталогу."""
#     soup = BeautifulSoup(html, "html.parser")
#     books_preview = []

#     for article in soup.select("article.product_pod"):
#         title = article.select_one("h3 a")["title"]
#         price = article.select_one("p.price_color").get_text(strip=True)

#         rating_classes = article.select_one("p.star-rating")["class"]
#         rating = next(
#             (RATING_MAP[c] for c in rating_classes if c in RATING_MAP), 0
#         )

#         relative_link = article.select_one("h3 a")["href"]
#         book_url = urljoin(page_url, relative_link)

#         books_preview.append({
#             "title": title,
#             "price": price,
#             "rating": rating,
#             "url": book_url,
#         })

#     return books_preview


# def parse_book_details(html: str) -> dict:
#     """Витягує категорію, UPC, кількість у наявності та опис зі сторінки книги."""
#     soup = BeautifulSoup(html, "html.parser")

#     breadcrumb_links = soup.select("ul.breadcrumb li a")
#     category = (
#         breadcrumb_links[2].get_text(strip=True)
#         if len(breadcrumb_links) > 2
#         else ""
#     )

#     description = ""
#     desc_header = soup.select_one("div#product_description")
#     if desc_header:
#         desc_p = desc_header.find_next_sibling("p")
#         if desc_p:
#             description = desc_p.get_text(strip=True)

#     product_info = {}
#     for row in soup.select("table.table-striped tr"):
#         key = row.select_one("th").get_text(strip=True)
#         val = row.select_one("td").get_text(strip=True)
#         product_info[key] = val

#     upc = product_info.get("UPC", "")
#     availability_raw = product_info.get("Availability", "")
#     stock_match = re.search(r"\((\d+)\s+available\)", availability_raw)
#     stock_count = int(stock_match.group(1)) if stock_match else 0

#     return {
#         "category": category,
#         "upc": upc,
#         "stock_count": stock_count,
#         "description": description,
#     }


# async def process_book(
#     client: httpx.AsyncClient,
#     book_preview: dict,
#     semaphore: asyncio.Semaphore,
# ) -> dict:
#     """Завантажує сторінку книги та об'єднує базові дані з детальними."""
#     html = await fetch_html(client, book_preview["url"], semaphore)
#     details = parse_book_details(html)

#     return {
#         "title": book_preview["title"],
#         "category": details["category"],
#         "price": book_preview["price"],
#         "rating": book_preview["rating"],
#         "upc": details["upc"],
#         "stock_count": details["stock_count"],
#         "description": details["description"],
#         "url": book_preview["url"],
#     }


# async def scrape_all_books(total_pages: int = 50) -> list[dict]:
#     semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
#     limits = httpx.Limits(
#         max_keepalive_connections=MAX_CONCURRENT_REQUESTS,
#         max_connections=MAX_CONCURRENT_REQUESTS + 5,
#     )

#     async with httpx.AsyncClient(timeout=15.0, limits=limits) as client:
#         # Етап 1: Паралельний збір посилань з усіх сторінок каталогу
#         print(f"Етап 1: Завантаження {total_pages} сторінок каталогу...")
#         catalogue_urls = [
#             f"{BASE_CATALOGUE_URL}page-{page}.html"
#             for page in range(1, total_pages + 1)
#         ]

#         catalogue_tasks = [
#             fetch_html(client, url, semaphore) for url in catalogue_urls
#         ]
#         catalogue_htmls = await asyncio.gather(*catalogue_tasks)

#         all_previews = []
#         for url, html in zip(catalogue_urls, catalogue_htmls):
#             all_previews.extend(parse_catalogue_page(html, url))

#         # Етап 2: Паралельний парсинг внутрішніх сторінок усіх книг
#         print(f"Етап 2: Завантаження деталей для {len(all_previews)} книг...")
#         book_tasks = [
#             process_book(client, preview, semaphore)
#             for preview in all_previews
#         ]
#         books = await asyncio.gather(*book_tasks)

#     return list(books)


# def save_to_csv(books: list[dict], filename: str = "books_all.csv") -> None:
#     if not books:
#         return

#     with open(filename, mode="w", newline="", encoding="utf-8-sig") as file:
#         writer = csv.DictWriter(file, fieldnames=books[0].keys())
#         writer.writeheader()
#         writer.writerows(books)
#     print(f"Успішно збережено {len(books)} книг у {filename}")



# def scrape():
#     start_time = time.perf_counter()
    
#     # Збираємо всі 50 сторінок (1000 книг)
#     all_books = asyncio.run(scrape_all_books(total_pages=50))
#     save_to_csv(all_books)
    
#     elapsed = time.perf_counter() - start_time
#     print(f"Час виконання: {elapsed:.2f} сек.")

# # if __name__ == "__main__":
# #     # Змініть max_pages=50, щоб зібрати всі 1000 книг
# #     scrape()

# if __name__ == "__main__":
#     start_time = time.perf_counter()

#     # Збираємо всі 50 сторінок (1000 книг)
#     all_books = asyncio.run(scrape_all_books(total_pages=50))
#     save_to_csv(all_books)

#     elapsed = time.perf_counter() - start_time
#     print(f"Час виконання: {elapsed:.2f} сек.")
    

# ==============================================================================
# import asyncio
# import csv
# import random
# import re
# import time
# from urllib.parse import urljoin
# import httpx
# from bs4 import BeautifulSoup

# BASE_CATALOGUE_URL = "http://books.toscrape.com"
# MAX_CONCURRENT_REQUESTS = 15
# MAX_RETRIES = 4
# BASE_DELAY = 1.0  # Базова затримка перед повтором у секундах

# # HTTP-статуси, при яких є сенс повторити запит
# RETRYABLE_STATUS_CODES = {408, 429, 500, 502, 503, 504}

# RATING_MAP = {
#     "One": 1,
#     "Two": 2,
#     "Three": 3,
#     "Four": 4,
#     "Five": 5,
# }


# async def fetch_html(
#     client: httpx.AsyncClient,
#     url: str,
#     semaphore: asyncio.Semaphore,
#     max_retries: int = MAX_RETRIES,
# ) -> str:
#     """Асинхронно завантажує HTML з експоненційною затримкою при тимчасових збоях."""
#     for attempt in range(1, max_retries + 1):
#         try:
#             async with semaphore:
#                 response = await client.get(url)
#                 response.raise_for_status()
#                 response.encoding = "utf-8"
#                 return response.text

#         except httpx.HTTPStatusError as exc:
#             status = exc.response.status_code
#             # Повторюємо лише тимчасові помилки сервера або ліміти запитів (не 404)
#             if status not in RETRYABLE_STATUS_CODES or attempt == max_retries:
#                 raise
#             reason = f"HTTP {status}"

#         except httpx.RequestError as exc:
#             # Мережеві помилки: таймаут, розрив з'єднання, помилка DNS тощо
#             if attempt == max_retries:
#                 raise
#             reason = f"{type(exc).__name__}"

#         # Експоненційна затримка (1s -> 2s -> 4s...) + випадковий джитер (0..0.5s)
#         delay = BASE_DELAY * (2 ** (attempt - 1)) + random.uniform(0, 0.5)
#         print(
#             f"[Retry {attempt}/{max_retries}] {reason} для {url}. "
#             f"Повтор через {delay:.2f} сек..."
#         )
#         await asyncio.sleep(delay)

#     raise RuntimeError(f"Не вдалося завантажити {url} після {max_retries} спроб")


# def parse_catalogue_page(html: str, page_url: str) -> list[dict]:
#     """Витягує базову інформацію та посилання на книги зі сторінки каталогу."""
#     soup = BeautifulSoup(html, "html.parser")
#     books_preview = []

#     for article in soup.select("article.product_pod"):
#         title = article.select_one("h3 a")["title"]
#         price = article.select_one("p.price_color").get_text(strip=True)

#         rating_classes = article.select_one("p.star-rating")["class"]
#         rating = next(
#             (RATING_MAP[c] for c in rating_classes if c in RATING_MAP), 0
#         )

#         relative_link = article.select_one("h3 a")["href"]
#         book_url = urljoin(page_url, relative_link)

#         books_preview.append({
#             "title": title,
#             "price": price,
#             "rating": rating,
#             "url": book_url,
#         })

#     return books_preview


# def parse_book_details(html: str) -> dict:
#     """Витягує категорію, UPC, кількість у наявності та опис зі сторінки книги."""
#     soup = BeautifulSoup(html, "html.parser")

#     breadcrumb_links = soup.select("ul.breadcrumb li a")
#     category = (
#         breadcrumb_links[2].get_text(strip=True)
#         if len(breadcrumb_links) > 2
#         else ""
#     )

#     description = ""
#     desc_header = soup.select_one("div#product_description")
#     if desc_header:
#         desc_p = desc_header.find_next_sibling("p")
#         if desc_p:
#             description = desc_p.get_text(strip=True)

#     product_info = {}
#     for row in soup.select("table.table-striped tr"):
#         key = row.select_one("th").get_text(strip=True)
#         val = row.select_one("td").get_text(strip=True)
#         product_info[key] = val

#     upc = product_info.get("UPC", "")
#     availability_raw = product_info.get("Availability", "")
#     stock_match = re.search(r"\((\d+)\s+available\)", availability_raw)
#     stock_count = int(stock_match.group(1)) if stock_match else 0

#     return {
#         "category": category,
#         "upc": upc,
#         "stock_count": stock_count,
#         "description": description,
#     }


# async def process_book(
#     client: httpx.AsyncClient,
#     book_preview: dict,
#     semaphore: asyncio.Semaphore,
# ) -> dict:
#     """Завантажує сторінку книги та об'єднує базові дані з детальними."""
#     html = await fetch_html(client, book_preview["url"], semaphore)
#     details = parse_book_details(html)

#     return {
#         "title": book_preview["title"],
#         "category": details["category"],
#         "price": book_preview["price"],
#         "rating": book_preview["rating"],
#         "upc": details["upc"],
#         "stock_count": details["stock_count"],
#         "description": details["description"],
#         "url": book_preview["url"],
#     }


# async def scrape_all_books(total_pages: int = 50) -> list[dict]:
#     semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
#     limits = httpx.Limits(
#         max_keepalive_connections=MAX_CONCURRENT_REQUESTS,
#         max_connections=MAX_CONCURRENT_REQUESTS + 5,
#     )

#     async with httpx.AsyncClient(timeout=15.0, limits=limits) as client:
#         # Етап 1: Паралельний збір посилань зі сторінок каталогу
#         print(f"Етап 1: Завантаження {total_pages} сторінок каталогу...")
#         catalogue_urls = [
#             f"{BASE_CATALOGUE_URL}page-{page}.html"
#             for page in range(1, total_pages + 1)
#         ]

#         catalogue_tasks = [
#             fetch_html(client, url, semaphore) for url in catalogue_urls
#         ]
#         catalogue_results = await asyncio.gather(
#             *catalogue_tasks, return_exceptions=True
#         )

#         all_previews = []
#         for url, result in zip(catalogue_urls, catalogue_results):
#             if isinstance(result, Exception):
#                 print(f"[Помилка каталогу] Пропущено {url}: {result}")
#                 continue
#             all_previews.extend(parse_catalogue_page(result, url))

#         # Етап 2: Паралельний парсинг внутрішніх сторінок книг
#         print(f"Етап 2: Завантаження деталей для {len(all_previews)} книг...")
#         book_tasks = [
#             process_book(client, preview, semaphore)
#             for preview in all_previews
#         ]
#         book_results = await asyncio.gather(*book_tasks, return_exceptions=True)

#         books = []
#         failed_count = 0
#         for preview, result in zip(all_previews, book_results):
#             if isinstance(result, Exception):
#                 failed_count += 1
#                 print(f"[Помилка книги] Не вдалося завантажити {preview['url']}: {result}")
#             else:
#                 books.append(result)

#         if failed_count:
#             print(f"Завершено з пропусками: не вдалося завантажити {failed_count} книг.")

#     return books


# def save_to_csv(books: list[dict], filename: str = "books_all.csv") -> None:
#     if not books:
#         return

#     with open(filename, mode="w", newline="", encoding="utf-8-sig") as file:
#         writer = csv.DictWriter(file, fieldnames=books[0].keys())
#         writer.writeheader()
#         writer.writerows(books)
#     print(f"Успішно збережено {len(books)} книг у {filename}")

# def scrape():
#     start_time = time.perf_counter()

#     all_books = asyncio.run(scrape_all_books(total_pages=50))
#     save_to_csv(all_books)

#     elapsed = time.perf_counter() - start_time
#     print(f"Час виконання: {elapsed:.2f} сек.")

# if __name__ == "__main__":
#     scrape()
#     print(f"Час виконання: {elapsed:.2f} сек.")
    
# ====================================================================

# import asyncio
# import csv
# import random
# import re
# import time
# from urllib.parse import urljoin
# import httpx
# from bs4 import BeautifulSoup
# from tqdm import tqdm

# BASE_CATALOGUE_URL = "https://books.toscrape.com/catalogue/"
# # BASE_CATALOGUE_URL = "https://toscrape.com"

# MAX_CONCURRENT_REQUESTS = 15
# MAX_RETRIES = 4
# BASE_DELAY = 1.0

# RETRYABLE_STATUS_CODES = {408, 429, 500, 502, 503, 504}

# RATING_MAP = {
#     "One": 1,
#     "Two": 2,
#     "Three": 3,
#     "Four": 4,
#     "Five": 5,
# }


# async def fetch_html(
#     client: httpx.AsyncClient,
#     url: str,
#     semaphore: asyncio.Semaphore,
#     max_retries: int = MAX_RETRIES,
# ) -> str:
#     """Асинхронно завантажує HTML з експоненційною затримкою при тимчасових збоях."""
#     for attempt in range(1, max_retries + 1):
#         try:
#             async with semaphore:
#                 response = await client.get(url)
#                 response.raise_for_status()
#                 response.encoding = "utf-8"
#                 return response.text

#         except httpx.HTTPStatusError as exc:
#             status = exc.response.status_code
#             if status not in RETRYABLE_STATUS_CODES or attempt == max_retries:
#                 raise
#             reason = f"HTTP {status}"

#         except httpx.RequestError as exc:
#             if attempt == max_retries:
#                 raise
#             reason = f"{type(exc).__name__}"

#         delay = BASE_DELAY * (2 ** (attempt - 1)) + random.uniform(0, 0.5)
#         tqdm.write(
#             f"[Retry {attempt}/{max_retries}] {reason} для {url}. "
#             f"Повтор через {delay:.2f} сек..."
#         )
#         await asyncio.sleep(delay)

#     raise RuntimeError(f"Не вдалося завантажити {url} після {max_retries} спроб")


# def parse_catalogue_page(html: str, page_url: str) -> list[dict]:
#     """Витягує базову інформацію та посилання на книги зі сторінки каталогу."""
#     soup = BeautifulSoup(html, "html.parser")
#     books_preview = []

#     for article in soup.select("article.product_pod"):
#         title = article.select_one("h3 a")["title"]
#         price = article.select_one("p.price_color").get_text(strip=True)

#         rating_classes = article.select_one("p.star-rating")["class"]
#         rating = next(
#             (RATING_MAP[c] for c in rating_classes if c in RATING_MAP), 0
#         )

#         relative_link = article.select_one("h3 a")["href"]
#         book_url = urljoin(page_url, relative_link)

#         books_preview.append({
#             "title": title,
#             "price": price,
#             "rating": rating,
#             "url": book_url,
#         })

#     return books_preview


# def parse_book_details(html: str) -> dict:
#     """Витягує категорію, UPC, кількість у наявності та опис зі сторінки книги."""
#     soup = BeautifulSoup(html, "html.parser")

#     breadcrumb_links = soup.select("ul.breadcrumb li a")
#     category = (
#         breadcrumb_links[2].get_text(strip=True)
#         if len(breadcrumb_links) > 2
#         else ""
#     )

#     description = ""
#     desc_header = soup.select_one("div#product_description")
#     if desc_header:
#         desc_p = desc_header.find_next_sibling("p")
#         if desc_p:
#             description = desc_p.get_text(strip=True)

#     product_info = {}
#     for row in soup.select("table.table-striped tr"):
#         key = row.select_one("th").get_text(strip=True)
#         val = row.select_one("td").get_text(strip=True)
#         product_info[key] = val

#     upc = product_info.get("UPC", "")
#     availability_raw = product_info.get("Availability", "")
#     stock_match = re.search(r"\((\d+)\s+available\)", availability_raw)
#     stock_count = int(stock_match.group(1)) if stock_match else 0

#     return {
#         "category": category,
#         "upc": upc,
#         "stock_count": stock_count,
#         "description": description,
#     }


# async def fetch_catalogue_page(
#     client: httpx.AsyncClient,
#     page_num: int,
#     url: str,
#     semaphore: asyncio.Semaphore,
# ) -> tuple[int, str, str]:
#     """Повертає (номер_сторінки, url, html) для збереження порядку сторінок."""
#     html = await fetch_html(client, url, semaphore)
#     return page_num, url, html


# async def process_book(
#     client: httpx.AsyncClient,
#     order_index: int,
#     book_preview: dict,
#     semaphore: asyncio.Semaphore,
# ) -> tuple[int, dict]:
#     """Повертає кортеж (порядковий_індекс, словник_даних_книги)."""
#     html = await fetch_html(client, book_preview["url"], semaphore)
#     details = parse_book_details(html)

#     book_data = {
#         "title": book_preview["title"],
#         "category": details["category"],
#         "price": book_preview["price"],
#         "rating": book_preview["rating"],
#         "upc": details["upc"],
#         "stock_count": details["stock_count"],
#         "description": details["description"],
#         "url": book_preview["url"],
#     }
#     return order_index, book_data


# async def scrape_all_books(total_pages: int = 50) -> list[dict]:
#     semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
#     limits = httpx.Limits(
#         max_keepalive_connections=MAX_CONCURRENT_REQUESTS,
#         max_connections=MAX_CONCURRENT_REQUESTS + 5,
#     )
    
#     # headers = {
#     #     "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
#     # }
#     default_headers = {
#         "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
#     }


#     async with httpx.AsyncClient(
#         timeout=15.0, 
#         limits=limits,
#         headers=default_headers,
#         http2=False,
#         follow_redirects=True,
#         ) as client:
#         # Етап 1: Збір сторінок каталогу зі збереженням номера кожної сторінки
#         catalogue_tasks = [
#             fetch_catalogue_page(
#                 client,
#                 page,
#                 f"{BASE_CATALOGUE_URL}page-{page}.html",
#                 semaphore,
#             )
#             for page in range(1, total_pages + 1)
#         ]

#         pages_data: list[tuple[int, list[dict]]] = []
#         with tqdm(
#             total=len(catalogue_tasks),
#             desc="Етап 1/2: Каталог",
#             unit="стор.",
#             colour="cyan",
#         ) as pbar:
#             for coro in asyncio.as_completed(catalogue_tasks):
#                 try:
#                     page_num, url, html = await coro
#                     pages_data.append((page_num, parse_catalogue_page(html, url)))
#                 except Exception as exc:
#                     tqdm.write(f"[Помилка каталогу] Пропущено сторінку: {exc}")
#                 finally:
#                     pbar.update(1)

#         # Сортуємо сторінки каталогу за номером (1 -> 50) і розгортаємо в єдиний список
#         pages_data.sort(key=lambda item: item[0])
#         all_previews = [
#             book for _, page_books in pages_data for book in page_books
#         ]

#         # Етап 2: Парсинг внутрішніх сторінок із прив'язкою до початкового індексу
#         book_tasks = [
#             process_book(client, idx, preview, semaphore)
#             for idx, preview in enumerate(all_previews)
#         ]

#         indexed_books: list[tuple[int, dict]] = []
#         failed_count = 0
#         with tqdm(
#             total=len(book_tasks),
#             desc="Етап 2/2: Книги  ",
#             unit="кн.",
#             colour="green",
#         ) as pbar:
#             for coro in asyncio.as_completed(book_tasks):
#                 try:
#                     indexed_book = await coro
#                     indexed_books.append(indexed_book)
#                 except Exception as exc:
#                     failed_count += 1
#                     tqdm.write(f"[Помилка книги] Не вдалося завантажити: {exc}")
#                 finally:
#                     pbar.update(1)

#         if failed_count:
#             print(f"Завершено з пропусками: не вдалося завантажити {failed_count} книг.")

#     # Відновлюємо початковий порядок книг за індексом
#     indexed_books.sort(key=lambda item: item[0])
#     return [book_data for _, book_data in indexed_books]


# def save_to_csv(books: list[dict], filename: str = "books_all.csv") -> None:
#     if not books:
#         return

#     with open(filename, mode="w", newline="", encoding="utf-8-sig") as file:
#         writer = csv.DictWriter(file, fieldnames=books[0].keys())
#         writer.writeheader()
#         writer.writerows(books)
#     print(f"Успішно збережено {len(books)} книг у {filename}")


# def scrape():
#     start_time = time.perf_counter()

#     all_books = asyncio.run(scrape_all_books(total_pages=50))
#     save_to_csv(all_books)

#     elapsed = time.perf_counter() - start_time
#     print(f"Час виконання: {elapsed:.2f} сек.")

# if __name__ == "__main__":
#     scrape()
