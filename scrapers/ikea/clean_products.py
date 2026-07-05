"""
final_products.json dosyasındaki ürünleri, kategori bilgisine bakarak
mobilya-dışı olanları (mutfak eşyası, tekstil, aydınlatma, dekor, oyuncak,
evcil hayvan ürünü, bitki, elektronik vb.) eleyerek temizler.

Çalıştırmak için:
    python3 clean_products.py
"""

import json

INPUT_FILE = "final_products.json"
OUTPUT_FILE = "clean_products.json"

# Bu kelimelerden biri ürünün kategorilerinden BİRİNDE bile geçse,
# ve ürünün hiçbir kategorisi "mobilya" değilse, ürün elenir.
NON_FURNITURE_KEYWORDS = [
    # Aydınlatma
    "abajur", "ampul", "avize", "lamba", "spot-lambalar",
    # Mutfak eşyası / sofra
    "bardak", "surahi", "catal-bicak", "tabak", "sofra-urunleri",
    "servis-ve-sunum", "yemek-hazirlama", "yemek-saklama", "saklama-kaplari",
    "bulasik-urunleri", "cay-ve-kahve", "tepsiler", "catal", "kasiklar",
    # Tekstil / perde / halı
    "havlu", "battaniye", "kirlent", "tul-perde", "perdeler", "kumaslar",
    "hali", "halilar",
    # Duvar dekoru / süs
    "saatler", "posterler", "tablolar", "cerceve", "duvar-susleri",
    "duvar-sticker", "vazolar", "mumluklar", "ev-kokulari", "panolar",
    "yazi-tahtalari",
    # Oyuncak
    "oyuncaklar", "pelus-oyuncaklar", "bebek-bakim",
    # Evcil hayvan
    "kedi-", "kopek-", "hayvan-bakim",
    # Bitki / bahçe
    "canli-bitkiler", "yapay-bitki", "cicek-sulama", "ciceklik-saksilik",
    "saksi-altliklari", "seralar", "budama-makaslari",
    # Yiyecek / market
    "isvec-gida", "isvec-restorani",
    # Elektronik / kablo
    "ses-sistemleri", "hava-temizleyicileri", "coklu-prizler",
    "kablo-duzenleyiciler", "piller",
    # Banyo (lavabo/musluk/ayna - dolap değil sabit tesisat)
    "banyo-lavabolari", "banyo-tezgahlari", "banyo-aynalari",
    "duvar-aynalari", "aynalar", "dus-urunleri", "bataryalar",
    # Diğer ıvır zıvır
    "piknik-urunleri", "plaj-havlulari", "cantalar", "hurclar", "brandalar",
    "cam-agaclari",
]


def is_furniture_product(product):
    categories = product.get("category", [])
    if isinstance(categories, str):
        categories = [categories]

    # Eğer HERHANGİ bir kategorisi mobilya-dışı bir kelime içeriyorsa VE
    # başka hiçbir kategorisi "temiz" değilse, ürünü ele.
    has_non_furniture = any(
        any(kw in cat for kw in NON_FURNITURE_KEYWORDS) for cat in categories
    )
    has_furniture = any(
        not any(kw in cat for kw in NON_FURNITURE_KEYWORDS) for cat in categories
    )
    # Sadece mobilya-dışı kategorilerde görünüyorsa ele; en az bir "temiz"
    # kategorisi varsa (başka kategoride mobilya olarak da geçiyorsa) tut.
    return has_furniture or not has_non_furniture


with open(INPUT_FILE, "r", encoding="utf-8") as f:
    products = json.load(f)

print(f"Başlangıç: {len(products)} ürün")

kept = [p for p in products if is_furniture_product(p)]
removed = [p for p in products if not is_furniture_product(p)]

print(f"Kalan (mobilya): {len(kept)}")
print(f"Elenen (mobilya-dışı): {len(removed)}")

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(kept, f, ensure_ascii=False, indent=2)

print(f"\nTemiz veri '{OUTPUT_FILE}' dosyasına kaydedildi.")

# Elenen ürünlerin hangi kategorilerden geldiğini özetleyelim (kontrol için)
removed_categories = {}
for p in removed:
    cats = p.get("category", [])
    if isinstance(cats, str):
        cats = [cats]
    for c in cats:
        removed_categories[c] = removed_categories.get(c, 0) + 1

print("\nElenen ürünlerin geldiği kategoriler (üründen çok olanlar üstte):")
for cat, count in sorted(removed_categories.items(), key=lambda x: -x[1])[:30]:
    print(f"  {cat}: {count}")
