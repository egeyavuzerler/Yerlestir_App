"""
ikea_rendered.html dosyasından ürün verisini (isim, fiyat, link, ürün kodu)
çıkarıp JSON dosyasına kaydeder.

Kurulum:
    pip3 install beautifulsoup4

Çalıştırmak için:
    python3 parse_products.py
"""

import json
from bs4 import BeautifulSoup

INPUT_FILE = "ikea_rendered.html"
OUTPUT_FILE = "products.json"
BASE_URL = "https://www.ikea.com.tr"

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    html = f.read()

soup = BeautifulSoup(html, "html.parser")

product_divs = soup.find_all("div", class_="product-item")
print(f"{len(product_divs)} adet ürün kartı bulundu.")

products = []

for div in product_divs:
    sprcode = div.get("data-sprcode")

    title_tag = div.find("span", class_="title")
    title = title_tag.get_text(strip=True) if title_tag else None

    desc_tag = div.find("span", class_="desc")
    desc = desc_tag.get_text(strip=True) if desc_tag else None

    color_tag = div.find("span", class_="unit-color")
    color = color_tag.get_text(strip=True) if color_tag else None

    price_tag = div.find("span", class_="price")
    price = None
    if price_tag:
        # "17.600₺" gibi metni ayıklayıp sadece sayıyı alalım
        price_text = price_tag.get_text(strip=True)
        price = price_text.replace("₺", "").replace(".", "").strip()

    link_tag = div.find("a", class_="product-link")
    url = None
    if link_tag and link_tag.get("href"):
        href = link_tag["href"]
        url = href if href.startswith("http") else BASE_URL + href

    img_tag = div.find("img", src=lambda s: s and "mncdn.com" in s)
    image_url = img_tag["src"] if img_tag else None

    # Boş/tekrarlı kartları (data-sprcode'u olmayanları) atla
    if not sprcode:
        continue

    products.append({
        "sprcode": sprcode,
        "title": title,
        "description": desc,
        "color": color,
        "price": price,
        "url": url,
        "image_url": image_url,
    })

# Aynı üründen birden fazla kart gelmiş olabilir (sprcode tekrar edebilir), tekilleştirelim
seen = set()
unique_products = []
for p in products:
    if p["sprcode"] not in seen:
        seen.add(p["sprcode"])
        unique_products.append(p)

print(f"{len(unique_products)} adet tekil ürün bulundu.")

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(unique_products, f, ensure_ascii=False, indent=2)

print(f"\nSonuçlar '{OUTPUT_FILE}' dosyasına kaydedildi.")
print("\nİlk 3 ürün:")
for p in unique_products[:3]:
    print(f"  - {p['title']} {p['color']} | {p['price']}₺ | {p['url']}")
