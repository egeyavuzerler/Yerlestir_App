"""
products_with_dimensions.json dosyasındaki tüm ürünleri PostgreSQL'deki
'products' tablosuna aktarır.

Kurulum:
    pip3 install psycopg2-binary

Çalıştırmak için:
    python3 import_to_db.py
"""

import json
import re
import psycopg2

INPUT_FILE = "products_with_dimensions.json"
DB_NAME = "mobilya_db"


def parse_price(price_str):
    """'17600' gibi bir string'i sayıya çevirir. Zaten temizlenmiş olabilir."""
    if not price_str:
        return None
    digits = re.sub(r"[^\d]", "", str(price_str))
    return int(digits) if digits else None


def parse_cm(value_str):
    """'60 cm' gibi bir string'den sadece sayıyı (float) çıkarır."""
    if not value_str:
        return None
    match = re.search(r"[\d.,]+", value_str)
    if not match:
        return None
    number = match.group().replace(",", ".")
    try:
        return float(number)
    except ValueError:
        return None


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        products = json.load(f)

    print(f"{len(products)} ürün veritabanına aktarılacak.\n")

    conn = psycopg2.connect(dbname=DB_NAME)
    cur = conn.cursor()

    inserted = 0
    updated = 0
    errors = 0

    for prod in products:
        dims = prod.get("dimensions") or {}

        # Boyut alanları ürüne göre farklı isimlerde gelebiliyor (Genişlik,
        # Derinlik, Yükseklik, Uzunluk). Uzunluk'u yükseklik olarak da
        # deneyelim çünkü bazı ürünlerde (masa tablası gibi) yükseklik yok.
        width = parse_cm(dims.get("Genişlik"))
        depth = parse_cm(dims.get("Derinlik"))
        height = parse_cm(dims.get("Yükseklik")) or parse_cm(dims.get("Uzunluk"))

        categories = prod.get("category") or []
        if isinstance(categories, str):
            categories = [categories]

        try:
            cur.execute("""
                INSERT INTO products (
                    sprcode, title, description, color, price, url,
                    image_url, categories, width_cm, depth_cm, height_cm,
                    dimensions_raw
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (sprcode) DO UPDATE SET
                    title = EXCLUDED.title,
                    price = EXCLUDED.price,
                    categories = EXCLUDED.categories,
                    width_cm = EXCLUDED.width_cm,
                    depth_cm = EXCLUDED.depth_cm,
                    height_cm = EXCLUDED.height_cm,
                    dimensions_raw = EXCLUDED.dimensions_raw
            """, (
                prod.get("sprcode"),
                prod.get("title"),
                prod.get("description"),
                prod.get("color"),
                parse_price(prod.get("price")),
                prod.get("url"),
                prod.get("image_url"),
                categories,
                width,
                depth,
                height,
                json.dumps(dims, ensure_ascii=False),
            ))
            inserted += 1
        except Exception as e:
            errors += 1
            print(f"  HATA ({prod.get('sprcode')}): {e}")
            conn.rollback()
            continue

        if inserted % 500 == 0:
            conn.commit()
            print(f"  {inserted} ürün işlendi...")

    conn.commit()
    cur.close()
    conn.close()

    print(f"\n{'='*50}")
    print(f"TAMAMLANDI: {inserted} ürün aktarıldı, {errors} hata oluştu.")


if __name__ == "__main__":
    main()
