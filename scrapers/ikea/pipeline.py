"""
IKEA Türkiye - Tam Mobilya Veri Toplama Pipeline'ı

Bu tek script şunları sırayla yapar:
  1. Ana sayfa + Mobilyalar sayfasından üst düzey kategorileri bulur
  2. Her kategoriyi ziyaret edip içindeki alt kategorileri bulur (2. seviye)
  3. Mobilya-dışı kategorileri (bahçe, yılbaşı, tekstil, oyuncak vb.) eler
  4. Kalan tüm kategorileri Playwright ile gezip (scroll-until-stable) ürün
     verisini (isim, fiyat, link, görsel, kategori) toplar
  5. Sonucu 'final_products.json' dosyasına kaydeder

Kurulum (bir kere):
    pip3 install requests beautifulsoup4 playwright
    python3 -m playwright install chromium

Çalıştırmak için:
    python3 pipeline.py

Ara çıktılar da kaydedilir (kontrol edebilmen için):
    categories_raw.txt       -> tüm bulunan kategoriler (filtre öncesi)
    categories_final.txt     -> filtrelenmiş, taranacak son liste
    final_products.json      -> nihai ürün verisi
"""

import json
import time
import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

BASE_URL = "https://www.ikea.com.tr"
TOP_LEVEL_PAGES = ["/", "/kategori/mobilyalar"]
MAX_SCROLLS = 60

RAW_CATEGORIES_FILE = "categories_raw.txt"
FINAL_CATEGORIES_FILE = "categories_final.txt"
OUTPUT_FILE = "final_products.json"

EXCLUDE_KEYWORDS = [
    "yilbasi", "hediye", "bahce", "dis-mekan", "balkon", "cardaklar",
    "evcil-hayvan", "zuccaciye", "ev-tekstili", "aydinlatma", "aksesuar",
    "ev-elektronigi", "gunluk-ihtiyaclar", "sarj-kablosu", "sarj-aletleri",
    "terlikler", "resimler", "lezzetleri", "deniz-ve-plaj", "mangal",
    "sensorlu-lambalar", "koleksiyon", "bistro", "banyo-urunleri",
    "sirt-minderi", "babalar-gunu", "cocuga-karne", "akilli-ev-sistemleri",
    "ev-duzenleme", "gardirop-duzenleme", "oda-cozumleri", "dekorasyon",
    "kilif", "kiliflar", "minderleri", "tekstili", "carsaflar", "ortuleri",
    "ortusu", "pedleri", "nevresim", "lambalari", "saatleri", "kutular",
    "sepetler", "kancalar", "kulplar", "askilari", "bataryalari",
    "eviyeleri", "oyuncaklari", "oyun-cadirlari", "oyuncu-ekipmanlari",
    "beslenme", "guvenlik-urunleri", "temizlik-urunleri", "montaj-ve-duzenleme",
    "skytta", "monitor-yukselticiler", "mumlar", "yemek-takimlari",
    "masa-takimlari", "servisler", "raylari",
]

EXCLUDE_EXACT_SLUGS = [
    "mobilyalar", "oturma-odasi-mobilyalari", "yatak-odasi-mobilyalari",
    "yemek-odasi-mobilyalari", "depolama-ve-organizasyon",
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9",
}


def normalize_link(href):
    href = href.strip()
    if not href:
        return None
    if href.startswith("http"):
        full_url = href
    else:
        full_url = BASE_URL + "/" + href.lstrip("/")
    full_url = full_url.split("#")[0].split("?")[0].strip()
    if not full_url.startswith(BASE_URL):
        return None
    return full_url


def is_excluded(url):
    slug = url.rstrip("/").split("/")[-1]
    if slug in EXCLUDE_EXACT_SLUGS:
        return True
    return any(kw in url for kw in EXCLUDE_KEYWORDS)


def find_category_links(session, path):
    url = BASE_URL + path
    response = session.get(url, headers=HEADERS, timeout=15)
    soup = BeautifulSoup(response.text, "html.parser")
    links = set()
    for a in soup.find_all("a", href=True):
        if "/kategori/" not in a["href"]:
            continue
        normalized = normalize_link(a["href"])
        if normalized:
            links.add(normalized)
    return links


def step1_find_top_level():
    print("=== ADIM 1: Üst düzey kategoriler bulunuyor ===")
    session = requests.Session()
    all_links = set()
    for path in TOP_LEVEL_PAGES:
        found = find_category_links(session, path)
        print(f"  {path}: {len(found)} link")
        all_links |= found
    print(f"Toplam üst düzey: {len(all_links)}\n")
    return all_links


def step2_expand_subcategories(top_level_links):
    print("=== ADIM 2: Alt kategoriler taranıyor ===")
    session = requests.Session()
    all_links = set(top_level_links)
    initial_list = sorted(top_level_links)

    for idx, url in enumerate(initial_list, start=1):
        try:
            found = find_category_links(session, url.replace(BASE_URL, ""))
        except Exception as e:
            print(f"  [{idx}/{len(initial_list)}] HATA ({url}): {e}")
            continue
        new_ones = found - all_links
        all_links |= found
        if new_ones:
            print(f"  [{idx}/{len(initial_list)}] {url.split('/')[-1]}: +{len(new_ones)}")
        time.sleep(0.2)

    print(f"Toplam (genişletilmiş): {len(all_links)}\n")
    return all_links


def step3_filter(all_links):
    print("=== ADIM 3: Mobilya-dışı kategoriler eleniyor ===")
    kept = sorted(u for u in all_links if not is_excluded(u))
    print(f"Kalan: {len(kept)} / {len(all_links)}\n")
    return kept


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
            price = price_tag.get_text(strip=True).replace("₺", "").replace(".", "").strip()
        link_tag = div.find("a", class_="product-link")
        url = None
        if link_tag and link_tag.get("href"):
            href = link_tag["href"]
            url = href if href.startswith("http") else BASE_URL + href
        img_tag = div.find("img", src=lambda s: s and "mncdn.com" in s)
        image_url = img_tag["src"] if img_tag else None
        products.append({
            "sprcode": sprcode, "title": title, "description": desc,
            "color": color, "price": price, "url": url, "image_url": image_url,
        })
    return products


def scrape_category(page, category_url, accept_cookies=False):
    page.goto(category_url, wait_until="domcontentloaded", timeout=20000)
    if accept_cookies:
        try:
            page.click("text=Tümünü Kabul Et", timeout=5000)
        except Exception:
            pass
    page.wait_for_timeout(1200)

    last_height = 0
    stable_count = 0
    for _ in range(MAX_SCROLLS):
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

    return page.content()


def step4_scrape_all(category_urls):
    print("=== ADIM 4: Kategoriler taranıp ürün verisi toplanıyor ===")
    print(f"{len(category_urls)} kategori işlenecek. Bu epey sürebilir, sabırlı ol.\n")

    all_products = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for idx, category_url in enumerate(category_urls, start=1):
            slug = category_url.rstrip("/").split("/")[-1]
            try:
                html = scrape_category(page, category_url, accept_cookies=(idx == 1))
                products = parse_products_from_html(html, slug)
            except Exception as e:
                print(f"  [{idx}/{len(category_urls)}] {slug}: HATA ({e}), atlanıyor.")
                continue

            new_count = 0
            for prod in products:
                code = prod["sprcode"]
                if code in all_products:
                    cats = all_products[code]["category"]
                    if slug not in cats:
                        cats.append(slug)
                else:
                    prod["category"] = [slug]
                    all_products[code] = prod
                    new_count += 1

            print(f"  [{idx}/{len(category_urls)}] {slug}: {len(products)} ürün, "
                  f"{new_count} yeni (toplam tekil: {len(all_products)})")

            # Her kategoriden sonra ilerlemeyi kaydet
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                json.dump(list(all_products.values()), f, ensure_ascii=False, indent=2)

        browser.close()

    return all_products


def main():
    top_level = step1_find_top_level()
    expanded = step2_expand_subcategories(top_level)

    with open(RAW_CATEGORIES_FILE, "w", encoding="utf-8") as f:
        for link in sorted(expanded):
            f.write(link + "\n")

    final_categories = step3_filter(expanded)

    with open(FINAL_CATEGORIES_FILE, "w", encoding="utf-8") as f:
        for link in final_categories:
            f.write(link + "\n")

    print(f"Taranacak son kategori listesi '{FINAL_CATEGORIES_FILE}' dosyasına kaydedildi.")
    print(f"({len(final_categories)} kategori, tahmini süre: {len(final_categories) * 20 // 60} dakika)\n")

    answer = input("Listeyi incele, sonra taramaya başlamak için Enter'a bas (iptal için Ctrl+C): ")

    all_products = step4_scrape_all(final_categories)

    print(f"\n{'='*50}")
    print(f"TAMAMLANDI: {len(all_products)} tekil ürün '{OUTPUT_FILE}' dosyasına kaydedildi.")


if __name__ == "__main__":
    main()
