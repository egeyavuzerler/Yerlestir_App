"""
category_links.txt dosyasındaki linkleri, mobilya-dışı kategorileri
anahtar kelimeyle eleyerek süzer.

Çalıştırmak için:
    python3 filter_categories.py
"""

INPUT_FILE = "category_links.txt"
OUTPUT_FILE = "furniture_categories.txt"

# Bu kelimelerden herhangi biri URL'de geçiyorsa, o kategori mobilya
# dışı sayılıp elenir (bahçe, yılbaşı, hediye, dekor aksesuarları vb.)
EXCLUDE_KEYWORDS = [
    "yilbasi", "hediye", "bahce", "dis-mekan", "balkon", "cardaklar",
    "evcil-hayvan", "zuccaciye", "ev-tekstili", "aydinlatma", "aksesuar",
    "ev-elektronigi", "gunluk-ihtiyaclar", "sarj-kablosu", "terlikler",
    "resimler", "lezzetleri", "deniz-ve-plaj", "mangal", "sensorlu-lambalar",
    "koleksiyon", "bistro", "banyo-urunleri", "sirt-minderi", "babalar-gunu",
    "cocuga-karne", "akilli-ev-sistemleri", "ev-duzenleme",
    "gardirop-duzenleme", "oda-cozumleri", "dekorasyon", "bebek-urunleri",
    "bebek-odasi-setleri", "cocuk-urunleri", "banyo-mobilyasi-setleri",
]

# Bunlar gibi "genel/şemsiye" kategorileri de eleyelim, çünkü içindeki
# alt kategoriler (koltuklar, masalar vb.) zaten ayrı ayrı listede var,
# bunları da çekersek ürünler tekrar tekrar gelir.
EXCLUDE_EXACT = [
    "https://www.ikea.com.tr/kategori/mobilyalar",
    "https://www.ikea.com.tr/kategori/mobilyalar?maxPrice=5000#listeleme",
    "https://www.ikea.com.tr/kategori/oturma-odasi-mobilyalari",
    "https://www.ikea.com.tr/kategori/yatak-odasi-mobilyalari",
    "https://www.ikea.com.tr/kategori/yemek-odasi-mobilyalari",
    "https://www.ikea.com.tr/kategori/depolama-ve-organizasyon",
    "https://www.ikea.com.tr/kategori/dis-mekan-urunleri?maxPrice=1000#listeleme",
]

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    all_links = [line.strip() for line in f if line.strip()]

kept = []
excluded = []

for link in all_links:
    if link in EXCLUDE_EXACT:
        excluded.append(link)
        continue
    if any(kw in link for kw in EXCLUDE_KEYWORDS):
        excluded.append(link)
        continue
    kept.append(link)

print(f"Toplam: {len(all_links)}")
print(f"Elendi: {len(excluded)}")
print(f"Kalan (mobilya kategorileri): {len(kept)}\n")

print("--- KALAN KATEGORİLER ---")
for link in kept:
    print(f"  {link}")

print("\n--- ELENEN KATEGORİLER (kontrol için) ---")
for link in excluded:
    print(f"  {link}")

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    for link in kept:
        f.write(link + "\n")

print(f"\nSonuç '{OUTPUT_FILE}' dosyasına kaydedildi.")
