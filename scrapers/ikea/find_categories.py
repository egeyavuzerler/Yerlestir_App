"""
IKEA sitesindeki tüm /kategori/ linklerini bulup listeler.
Amaç: mobilya kategorilerinin tam listesini elde etmek (koltuk, masa, sandalye, vb.)

Kurulum:
    pip3 install requests beautifulsoup4

Çalıştırmak için:
    python3 find_categories.py
"""

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.ikea.com.tr"

# Hem ana sayfayı hem "tüm mobilyalar" sayfasını deneyelim, ikisi de menü içerebilir
PAGES_TO_CHECK = [
    "/",
    "/kategori/mobilyalar",
]

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9",
}

all_category_links = set()

session = requests.Session()

for path in PAGES_TO_CHECK:
    url = BASE_URL + path
    print(f"\nKontrol ediliyor: {url}")
    response = session.get(url, headers=headers, timeout=15)
    print(f"  Status: {response.status_code}, uzunluk: {len(response.text)}")

    soup = BeautifulSoup(response.text, "html.parser")
    links = soup.find_all("a", href=True)

    found_here = 0
    for link in links:
        href = link["href"]
        if "/kategori/" in href:
            full_url = href if href.startswith("http") else BASE_URL + href
            if full_url not in all_category_links:
                all_category_links.add(full_url)
                found_here += 1

    print(f"  Bu sayfada {found_here} yeni kategori linki bulundu.")

print(f"\n{'='*50}")
print(f"TOPLAM {len(all_category_links)} benzersiz kategori linki bulundu:\n")
for link in sorted(all_category_links):
    print(f"  {link}")

with open("category_links.txt", "w", encoding="utf-8") as f:
    for link in sorted(all_category_links):
        f.write(link + "\n")

print(f"\nListe 'category_links.txt' dosyasına kaydedildi.")
