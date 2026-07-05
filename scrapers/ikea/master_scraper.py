"""
furniture_categories.txt dosyasındaki TÜM kategorileri sırayla gezer,
her birinde sona kadar scroll edip ürünleri toplar, hepsini tek bir
'master_products.json' dosyasında birleştirir.

Her ürüne hangi kategori(ler)de bulunduğu bilgisini de ekler.

Kurulum:
    pip3 install playwright beautifulsoup4
    python3 -m playwright install chromium

Çalıştırmak için:
    python3 master_scraper.py

Not: Bu işlem 15-20 dakika sürebilir (48 kategori x ~20 saniye).
İlerleme her kategoriden sonra diske kaydedilir, yarıda kesilirse
'master_products.json' o ana kadarki veriyi içerir.
"""

import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

BASE_URL = "https://www.ikea.com.tr"
CATEGORIES_FILE = "furniture_categories.txt"
OUTPUT_FILE = "master_products.json"
MAX_SCROLLS = 60


def parse_products_from_html(html, category_slug):
    soup = BeautifulSoup(html, "html.parser")
    product_divs = soup.find_all("div", class_="product-item")

    products = []
    for div in product_divs:
        sprcode = div.get("data-sprcode")
        if not sprcode:
            continue

        title_tag = div.find("span", class_="title")
        title = title_tag.get_text(strip=True) if title_tag else None

        desc_tag = div.find("span", class_="desc")
        desc = desc_tag.get_text(strip=True) if desc_tag else None

        color_tag = div.find("span", class_="unit-color")
        color = color_tag.get_text(strip=True) if color_tag else None

        price_tag = div.find("span", class_="price")
        price = None
        if price_tag:
            price_text = price_tag.get_text(strip=True)
            price = price_text.replace("₺", "").replace(".", "").strip()

        link_tag = div.find("a", class_="product-link")
        url = None
        if link_tag and link_tag.get("href"):
            href = link_tag["href"]
            url = href if href.startswith("http") else BASE_URL + href

        img_tag = div.find("img", src=lambda s: s and "mncdn.com" in s)
        image_url = img_tag["src"] if img_tag else None

        products.append({
            "sprcode": sprcode,
            "title": title,
            "description": desc,
            "color": color,
            "price": price,
            "url": url,
            "image_url": image_url,
            "category": category_slug,
        })
    return products


def scrape_category(page, category_url, accept_cookies=False):
    print(f"\n--- Kategori: {category_url} ---")
    page.goto(category_url, wait_until="networkidle", timeout=30000)

    if accept_cookies:
        try:
            page.click("text=Tümünü Kabul Et", timeout=5000)
        except Exception:
            pass

    page.wait_for_timeout(1200)

    last_height = 0
    stable_count = 0

    for i in range(MAX_SCROLLS):
        page.mouse.wheel(0, 3000)
        page.wait_for_timeout(1000)

        current_height = page.evaluate("document.body.scrollHeight")

        if current_height == last_height:
            stable_count += 1
            if stable_count >= 3:
                break
        else:
            stable_count = 0

        last_height = current_height

    html = page.content()
    return html


def save_progress(all_products):
    result = list(all_products.values())
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


def main():
    with open(CATEGORIES_FILE, "r", encoding="utf-8") as f:
        category_urls = [line.strip() for line in f if line.strip()]

    print(f"{len(category_urls)} kategori işlenecek.\n")

    all_products = {}  # sprcode -> product dict

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for idx, category_url in enumerate(category_urls, start=1):
            category_slug = category_url.rstrip("/").split("/")[-1]

            try:
                html = scrape_category(page, category_url, accept_cookies=(idx == 1))
                products = parse_products_from_html(html, category_slug)
            except Exception as e:
                print(f"  HATA: {e}, bu kategori atlanıyor.")
                continue

            new_count = 0
            for prod in products:
                if prod["sprcode"] in all_products:
                    # Ürün başka kategoride de varsa, kategori listesine ekle
                    existing_cats = all_products[prod["sprcode"]]["category"]
                    if isinstance(existing_cats, str):
                        existing_cats = [existing_cats]
                    if category_slug not in existing_cats:
                        existing_cats.append(category_slug)
                    all_products[prod["sprcode"]]["category"] = existing_cats
                else:
                    prod["category"] = [category_slug]
                    all_products[prod["sprcode"]] = prod
                    new_count += 1

            print(f"  [{idx}/{len(category_urls)}] {len(products)} ürün bulundu, {new_count} tanesi yeni. "
                  f"(Toplam tekil: {len(all_products)})")

            # Her kategoriden sonra ilerlemeyi kaydet (yarıda kesilirse veri kaybolmasın)
            save_progress(all_products)

        browser.close()

    print(f"\n{'='*50}")
    print(f"TAMAMLANDI: {len(all_products)} tekil ürün '{OUTPUT_FILE}' dosyasına kaydedildi.")


if __name__ == "__main__":
    main()
