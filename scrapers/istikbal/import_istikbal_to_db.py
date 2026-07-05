"""
istikbal_products_with_dimensions.json dosyasındaki ürünleri, aynı
PostgreSQL 'products' tablosuna (IKEA ile aynı tablo) store='İstikbal'
olarak aktarır.

Kurulum:
    pip3 install psycopg2-binary

Çalıştırmak için:
    python3 import_istikbal_to_db.py
"""

import json
import re
import psycopg2

INPUT_FILE = "istikbal_products_with_dimensions.json"
DB_NAME = "mobilya_db"


def parse_cm(value_str):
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
    errors = 0

    for prod in products:
        dims = prod.get("dimensions") or {}

        width = parse_cm(dims.get("Genişlik"))
        depth = parse_cm(dims.get("Derinlik"))
        height = parse_cm(dims.get("Yükseklik")) or parse_cm(dims.get("Uzunluk"))

        categories = prod.get("category") or []
        if isinstance(categories, str):
            categories = [categories]

        # sprcode olarak sku'yu, yoksa product_id'yi kullanıyoruz
        sprcode = prod.get("sku") or prod.get("product_id") or prod.get("slug")
        if not sprcode:
            continue

        price = prod.get("price")
        try:
            price = round(float(price), 2) if price is not None else None
        except (ValueError, TypeError):
            price = None

        try:
            cur.execute("""
                INSERT INTO products (
                    sprcode, title, description, color, price, url,
                    image_url, categories, width_cm, depth_cm, height_cm,
                    dimensions_raw, store
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (sprcode) DO UPDATE SET
                    title = EXCLUDED.title,
                    price = EXCLUDED.price,
                    categories = EXCLUDED.categories,
                    width_cm = EXCLUDED.width_cm,
                    depth_cm = EXCLUDED.depth_cm,
                    height_cm = EXCLUDED.height_cm,
                    dimensions_raw = EXCLUDED.dimensions_raw
            """, (
                sprcode,
                prod.get("title"),
                None,  # description yok istikbal'de
                None,  # color ayrı alan değil, isimde geçebilir
                price,
                prod.get("url"),
                prod.get("image_url"),
                categories,
                width,
                depth,
                height,
                json.dumps(dims, ensure_ascii=False),
                "İstikbal",
            ))
            inserted += 1
        except Exception as e:
            errors += 1
            print(f"  HATA ({sprcode}): {e}")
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
