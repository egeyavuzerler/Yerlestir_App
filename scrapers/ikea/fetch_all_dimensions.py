"""
clean_products.json'daki HER ürünün detay sayfasına gidip "Ebatlar"
bilgisini çeker, ürüne "dimensions" alanı olarak ekler.

Hız için aynı anda birden fazla istek gönderir (paralel/thread).

Kurulum:
    pip3 install requests beautifulsoup4

Çalıştırmak için:
    python3 fetch_all_dimensions.py

Not: ~8800 ürün için tahmini süre 5-15 dakika (internet hızına bağlı).
İlerleme her 100 üründe bir diske kaydedilir, yarıda kesilse bile veri
kaybolmaz.
"""

import json
import re
import time
import requests
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed

INPUT_FILE = "clean_products.json"
OUTPUT_FILE = "products_with_dimensions.json"
MAX_WORKERS = 10  # aynı anda kaç istek gönderilecek
SAVE_EVERY = 200  # kaç üründe bir ilerlemeyi diske kaydet

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9",
}


def extract_dimensions(html):
    soup = BeautifulSoup(html, "html.parser")
    dims_div = soup.find("div", class_="dimensions-detail")
    if not dims_div:
        return {}
    result = {}
    for p in dims_div.find_all("p"):
        text = p.get_text(strip=True)
        match = re.match(r"([^:]+):\s*(.+)", text)
        if match:
            label, value = match.groups()
            result[label.strip()] = value.strip()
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
