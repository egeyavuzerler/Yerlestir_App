"""
Bir IKEA ürün sayfasından "Ebatlar" bölümündeki gerçek ürün boyutlarını
(Paket Ölçüleri DEĞİL) çeker.

Çalıştırmak için:
    python3 test_dimensions.py
"""

import re
import requests
from bs4 import BeautifulSoup

TEST_URL = "https://www.ikea.com.tr/urun/lagkapten-beyaz-cok-renkli-140x60-cm-calisma-masasi-tablasi-10607395"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9",
}


def extract_dimensions(html):
    soup = BeautifulSoup(html, "html.parser")

    # "Ebatlar" başlığının hemen ardından gelen dimensions-detail div'ini bul
    dims_div = soup.find("div", class_="dimensions-detail")
    if not dims_div:
        return {}

    result = {}
    for p in dims_div.find_all("p"):
        text = p.get_text(strip=True)
        # "Genişlik: 60 cm" gibi bir metni "Genişlik" -> "60 cm" olarak ayır
        match = re.match(r"([^:]+):\s*(.+)", text)
        if match:
            label, value = match.groups()
            result[label.strip()] = value.strip()
    return result


response = requests.get(TEST_URL, headers=headers, timeout=15)
dimensions = extract_dimensions(response.text)

print("Bulunan boyutlar:")
for label, value in dimensions.items():
    print(f"  {label}: {value}")
