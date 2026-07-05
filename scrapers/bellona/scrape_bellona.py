"""
bellona_categories.txt dosyasındaki TÜM kategorileri gezer, her birinde
sayfa sayfa (?tp=N) ilerleyip boş sayfaya kadar ürün toplar.

Çalıştırmak için:
    python3 scrape_istikbal.py

Not: JS'e gerek yok, düz requests kullanıyor, bu yüzden IKEA'dan çok
daha hızlı olacak.
"""

import json
import html
import time
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.bellona.com.tr"
CATEGORIES_FILE = "bellona_categories.txt"
OUTPUT_FILE = "bellona_products.json"
MAX_PAGES_PER_CATEGORY = 50  # güvenlik freni

EXCLUDE_SLUGS = [
    "120-gun-deneyimi", "dugun-paketi", "ev-tekstili", "evinde-gor",
    "direkt-teslimat", "indirimli-urunler", "online-ozel",
    "ihtiyaca-gore-yataklar", "sertlige-gore-yataklar",
    "teknolojiye-gore-yataklar", "tamamlayici-urunler", "yatak-ve-baza",
    "kahve-kosesi",
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9",
}


def parse_products_from_html(page_html, category_slug):
    soup = BeautifulSoup(page_html, "html.parser")
    showcases = soup.find_all("div", class_="showcase")

    products = []
    for div in showcases:
        config_str = div.get("data-prd-ga4-config")
        if not config_str:
            continue
        try:
            config = json.loads(html.unescape(config_str))
        except json.JSONDecodeError:
            continue

        product_id = div.get("data-product-id")
        img_tag = div.find("img")
        image_url = None
        if img_tag:
            image_url = img_tag.get("data-src") or img_tag.get("src")
            if image_url and image_url.startswith("//"):
                image_url = "https:" + image_url

        products.append({
            "product_id": product_id,
            "slug": config.get("slug"),
            "title": config.get("name"),
            "sku": config.get("sku"),
            "price": config.get("price"),
            "brand": config.get("brand"),
            "category_raw": config.get("category"),
            "category": category_slug,
            "url": f"{BASE_URL}/urun/{config.get('slug')}" if config.get("slug") else None,
            "image_url": image_url,
        })
    return products


def scrape_category(session, category_url):
    slug = category_url.rstrip("/").split("/")[-1]
    all_products = []
    seen_skus_this_category = set()

    for page_num in range(1, MAX_PAGES_PER_CATEGORY + 1):
        url = category_url if page_num == 1 else f"{category_url}?tp={page_num}"
        try:
            response = session.get(url, headers=HEADERS, timeout=15)
        except Exception as e:
            print(f"    HATA (sayfa {page_num}): {e}")
            break

        products = parse_products_from_html(response.text, slug)
        if not products:
            break

        # Bu sayfadaki ürünlerin HEPSİ daha önce görülmüşse (site aynı
        # sayfayı tekrar tekrar döndürüyor demektir), kategori bitmiştir.
        page_skus = {p.get("sku") or p.get("slug") for p in products}
        new_skus = page_skus - seen_skus_this_category
        if not new_skus:
            break

        seen_skus_this_category |= page_skus
        all_products.extend(products)
        time.sleep(0.2)

    return all_products


def main():
    with open(CATEGORIES_FILE, "r", encoding="utf-8") as f:
        category_urls = [
            line.strip() for line in f
            if line.strip() and line.strip().rstrip("/").split("/")[-1] not in EXCLUDE_SLUGS
        ]

    print(f"{len(category_urls)} kategori işlenecek.\n")

    session = requests.Session()
    all_products = {}  # sku -> product

    for idx, url in enumerate(category_urls, start=1):
        slug = url.rstrip("/").split("/")[-1]
        products = scrape_category(session, url)

        new_count = 0
        for prod in products:
            key = prod.get("sku") or prod.get("slug")
            if not key:
                continue
            if key in all_products:
                cats = all_products[key]["category"]
                if isinstance(cats, str):
                    cats = [cats]
                if slug not in cats:
                    cats.append(slug)
                all_products[key]["category"] = cats
            else:
                prod["category"] = [slug]
                all_products[key] = prod
                new_count += 1

        print(f"[{idx}/{len(category_urls)}] {slug}: {len(products)} ürün, "
              f"{new_count} yeni (toplam tekil: {len(all_products)})")

        # İlerlemeyi periyodik kaydet
        if idx % 10 == 0:
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                json.dump(list(all_products.values()), f, ensure_ascii=False, indent=2)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(list(all_products.values()), f, ensure_ascii=False, indent=2)

    print(f"\n{'='*50}")
    print(f"TAMAMLANDI: {len(all_products)} tekil ürün '{OUTPUT_FILE}' dosyasına kaydedildi.")


if __name__ == "__main__":
    main()
