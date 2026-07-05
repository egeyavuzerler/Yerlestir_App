"""
İstikbal sitesindeki tüm /kategori/ linklerini bulup listeler.

Çalıştırmak için:
    python3 find_istikbal_categories.py
"""

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.istikbal.com.tr"
PAGES_TO_CHECK = ["/", "/kategori/koltuk-takimlari", "/kategori/yatak-odasi"]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9",
}

all_links = set()
session = requests.Session()

for path in PAGES_TO_CHECK:
    url = BASE_URL + path
    try:
        response = session.get(url, headers=HEADERS, timeout=15)
    except Exception as e:
        print(f"HATA ({url}): {e}")
        continue

    print(f"{url}: status {response.status_code}, uzunluk {len(response.text)}")

    soup = BeautifulSoup(response.text, "html.parser")
    found_here = 0
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if "/kategori/" not in href:
            continue
        full_url = href if href.startswith("http") else BASE_URL + href
        full_url = full_url.split("?")[0].split("#")[0].strip()
        if full_url not in all_links:
            all_links.add(full_url)
            found_here += 1
    print(f"  {found_here} yeni kategori linki bulundu.")

print(f"\nTOPLAM: {len(all_links)} benzersiz kategori linki\n")
for link in sorted(all_links):
    print(f"  {link}")

with open("istikbal_categories.txt", "w", encoding="utf-8") as f:
    for link in sorted(all_links):
        f.write(link + "\n")

print("\nListe 'istikbal_categories.txt' dosyasına kaydedildi.")
