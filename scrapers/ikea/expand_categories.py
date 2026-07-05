"""
furniture_categories.txt'deki her kategori sayfasını ziyaret edip, içinde
başka /kategori/ linki var mı diye bakar (hub/vitrin sayfalarının alt
kategorilerini bulmak için). Bulduklarını mevcut listeye ekler.

Kurulum:
    pip3 install requests beautifulsoup4

Çalıştırmak için:
    python3 expand_categories.py
"""

import time
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.ikea.com.tr"
INPUT_FILE = "furniture_categories.txt"
OUTPUT_FILE = "furniture_categories_expanded.txt"

# Alt kategorilerde de mobilya-dışı şeyler çıkabilir, aynı filtreyi uygulayalım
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

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9",
}

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    existing_links = set(line.strip() for line in f if line.strip())

print(f"Mevcut kategori sayısı: {len(existing_links)}")

new_links = set()
session = requests.Session()

for idx, url in enumerate(sorted(existing_links), start=1):
    try:
        response = session.get(url, headers=headers, timeout=15)
    except Exception as e:
        print(f"  [{idx}] HATA ({url}): {e}")
        continue

    soup = BeautifulSoup(response.text, "html.parser")
    links = soup.find_all("a", href=True)

    found_here = 0
    for link in links:
        href = link["href"].strip()
        if "/kategori/" not in href:
            continue
        if href.startswith("http"):
            full_url = href
        else:
            full_url = BASE_URL + ("/" + href.lstrip("/"))
        full_url = full_url.split("#")[0].split("?")[0].strip()

        if any(kw in full_url for kw in EXCLUDE_KEYWORDS):
            continue
        if full_url not in existing_links and full_url not in new_links:
            new_links.add(full_url)
            found_here += 1

    print(f"  [{idx}/{len(existing_links)}] {url.split('/')[-1]}: {found_here} yeni alt kategori bulundu.")
    time.sleep(0.3)  # siteye nazik davranalım

all_links = existing_links | new_links

print(f"\n{'='*50}")
print(f"Önceki: {len(existing_links)}, Yeni bulunan: {len(new_links)}, Toplam: {len(all_links)}")

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    for link in sorted(all_links):
        f.write(link + "\n")

print(f"\nSonuç '{OUTPUT_FILE}' dosyasına kaydedildi.")
print("\nYeni bulunan kategoriler:")
for link in sorted(new_links):
    print(f"  {link}")