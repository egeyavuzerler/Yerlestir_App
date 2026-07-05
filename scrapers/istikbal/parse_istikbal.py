"""
İstikbal kategori sayfasındaki ürünleri, her ürün kartının içindeki
data-prd-ga4-config JSON attribute'undan çeker (isim, fiyat, sku, kategori).

Çalıştırmak için:
    pip3 install requests beautifulsoup4
    python3 parse_istikbal.py
"""

import json
import html
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.istikbal.com.tr"
TEST_URL = "https://www.istikbal.com.tr/kategori/koltuk-takimlari"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9",
}


def parse_products_from_html(page_html):
    soup = BeautifulSoup(page_html, "html.parser")
    showcases = soup.find_all("div", class_="showcase")

    products = []
    for div in showcases:
        config_str = div.get("data-prd-ga4-config")
        if not config_str:
            continue
        try:
            # HTML entity'lerini (varsa) çözüp JSON parse edelim
            config = json.loads(html.unescape(config_str))
        except json.JSONDecodeError:
            continue

        product_id = div.get("data-product-id")

        # Görsel URL'sini kart içinden bulmaya çalışalım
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
            "url": f"{BASE_URL}/urun/{config.get('slug')}" if config.get("slug") else None,
            "image_url": image_url,
        })
    return products


if __name__ == "__main__":
    response = requests.get(TEST_URL, headers=HEADERS, timeout=15)
    products = parse_products_from_html(response.text)

    print(f"Sayfa 1: {len(products)} ürün bulundu.\n")
    for p in products[:5]:
        print(f"  {p['title']} | {p['price']} TL | {p['url']}")

    # 2. sayfayı da kontrol edelim, gerçekten farklı ürünler mi geliyor
    response2 = requests.get(TEST_URL + "?tp=2", headers=HEADERS, timeout=15)
    products2 = parse_products_from_html(response2.text)
    print(f"\nSayfa 2: {len(products2)} ürün bulundu.\n")
    for p in products2[:5]:
        print(f"  {p['title']} | {p['price']} TL | {p['url']}")