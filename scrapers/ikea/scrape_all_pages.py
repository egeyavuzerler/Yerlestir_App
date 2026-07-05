"""
IKEA "Tekli Koltuklar" kategorisindeki TÜM ürünleri tek sayfada, sayfa
sonuna gelene kadar scroll ederek toplar. (?page= parametresine gerek yok,
her şey lazy-load ile aynı sayfada geliyor.)

Kurulum:
    pip3 install playwright beautifulsoup4
    python3 -m playwright install chromium

Çalıştırmak için:
    python3 scrape_all_pages.py
"""

import json
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

BASE_URL = "https://www.ikea.com.tr"
CATEGORY_PATH = "/kategori/tekli-koltuklar"
OUTPUT_FILE = "all_products.json"
MAX_SCROLLS = 60  # güvenlik freni


def parse_products_from_html(html):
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
        })
    return products


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        url = f"{BASE_URL}{CATEGORY_PATH}"
        print(f"Sayfaya gidiliyor: {url}")
        page.goto(url, wait_until="networkidle", timeout=30000)

        try:
            page.click("text=Tümünü Kabul Et", timeout=5000)
        except Exception:
            pass

        page.wait_for_timeout(1500)

        last_height = 0
        stable_count = 0  # yükseklik kaç kez üst üste değişmedi

        for i in range(MAX_SCROLLS):
            page.mouse.wheel(0, 3000)
            page.wait_for_timeout(1200)

            current_height = page.evaluate("document.body.scrollHeight")
            print(f"Scroll {i+1}: sayfa yüksekliği = {current_height}px")

            if current_height == last_height:
                stable_count += 1
                if stable_count >= 3:
                    print("Yükseklik 3 kez üst üste değişmedi, sona ulaşıldı.")
                    break
            else:
                stable_count = 0

            last_height = current_height

        html = page.content()
        browser.close()

    products = parse_products_from_html(html)

    # Tekilleştir
    seen = {}
    for p_ in products:
        seen[p_["sprcode"]] = p_
    unique_products = list(seen.values())

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(unique_products, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*50}")
    print(f"TOPLAM: {len(unique_products)} tekil ürün '{OUTPUT_FILE}' dosyasına kaydedildi.")


if __name__ == "__main__":
    main()