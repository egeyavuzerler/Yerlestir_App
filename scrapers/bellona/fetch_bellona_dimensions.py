"""
bellona_products.json'daki her ürünün detay sayfasına gidip
'product-specs-table' içindeki Genişlik/Derinlik/Yükseklik bilgisini çeker.

Kurulum:
    pip3 install requests beautifulsoup4

Çalıştırmak için:
    python3 fetch_istikbal_dimensions.py
"""

import json
import requests
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed

INPUT_FILE = "bellona_products.json"
OUTPUT_FILE = "bellona_products_with_dimensions.json"
MAX_WORKERS = 10
SAVE_EVERY = 100

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9",
}

DIMENSION_LABELS = {"Genişlik", "Derinlik", "Yükseklik", "Uzunluk", "Çap", "Ayak Yüksekliği"}


def extract_dimensions(html):
    soup = BeautifulSoup(html, "html.parser")
    result = {}

    for table_div in soup.find_all("div", class_="product-specs-table"):
        for row in table_div.find_all("tr"):
            cells = row.find_all("td")
            if len(cells) != 3:
                continue
            label = cells[0].get_text(strip=True)
            value = cells[2].get_text(strip=True)
            if not value:
                continue
            # Bellona'da "Genişlik (cm)" gibi ek parantez olabilir,
            # İstikbal'de düz "Genişlik" olabilir. İçeriyor mu diye bakalım.
            for dim_key in DIMENSION_LABELS:
                if label.startswith(dim_key):
                    result[dim_key] = value
                    break

    return result


def fetch_dimensions_for_product(product, session):
    url = product.get("url")
    if not url:
        return product, {}
    try:
        response = session.get(url, headers=HEADERS, timeout=15)
        dims = extract_dimensions(response.text)
        return product, dims
    except Exception:
        return product, {}


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        products = json.load(f)

    print(f"{len(products)} ürün işlenecek.\n")

    session = requests.Session()
    completed = 0
    success_count = 0

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {
            executor.submit(fetch_dimensions_for_product, prod, session): prod
            for prod in products
        }

        for future in as_completed(futures):
            product, dims = future.result()
            product["dimensions"] = dims
            if dims:
                success_count += 1

            completed += 1
            if completed % 50 == 0 or completed == len(products):
                print(f"  {completed}/{len(products)} işlendi "
                      f"({success_count} tanesinde boyut bulundu)")

            if completed % SAVE_EVERY == 0:
                with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                    json.dump(products, f, ensure_ascii=False, indent=2)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*50}")
    print(f"TAMAMLANDI: {len(products)} üründen {success_count} tanesinde "
          f"boyut bilgisi bulundu.")
    print(f"Sonuç '{OUTPUT_FILE}' dosyasına kaydedildi.")


if __name__ == "__main__":
    main()