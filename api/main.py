"""
Mobilya veritabanını sorgulayan basit API.

Çalıştırmak için:
    python3 -m uvicorn main:app --reload

Sonra tarayıcıda aç:
    http://127.0.0.1:8000/docs
(FastAPI otomatik olarak interaktif bir test arayüzü oluşturur)
"""

import psycopg2
import psycopg2.extras
from fastapi import FastAPI, Query
from typing import Optional, List

app = FastAPI(title="Mobilya API")

DB_NAME = "mobilya_db"


def get_connection():
    return psycopg2.connect(dbname=DB_NAME)


@app.get("/")
def root():
    return {"message": "Mobilya API çalışıyor. /docs adresinden test edebilirsin."}


@app.get("/products")
def get_products(
    min_price: Optional[float] = Query(None, description="Minimum fiyat (TL)"),
    max_price: Optional[float] = Query(None, description="Maksimum fiyat (TL)"),
    category: Optional[str] = Query(None, description="Kategori anahtar kelimesi (örn. 'koltuk')"),
    max_width: Optional[float] = Query(None, description="Maksimum genişlik (cm)"),
    max_depth: Optional[float] = Query(None, description="Maksimum derinlik (cm)"),
    max_height: Optional[float] = Query(None, description="Maksimum yükseklik (cm)"),
    store: Optional[str] = Query(None, description="Mağaza adı (örn. 'IKEA', 'İstikbal', 'Bellona')"),
    limit: int = Query(20, le=100, description="Kaç sonuç dönsün (max 100)"),
    offset: int = Query(0, description="Sayfalama için kaç sonuç atlansın"),
):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    conditions = []
    params = []

    if min_price is not None:
        conditions.append("price >= %s")
        params.append(min_price)
    if max_price is not None:
        conditions.append("price <= %s")
        params.append(max_price)
    if category is not None:
        conditions.append("EXISTS (SELECT 1 FROM unnest(categories) c WHERE c ILIKE %s)")
        params.append(f"%{category}%")
    if max_width is not None:
        conditions.append("width_cm IS NOT NULL AND width_cm <= %s")
        params.append(max_width)
    if max_depth is not None:
        conditions.append("depth_cm IS NOT NULL AND depth_cm <= %s")
        params.append(max_depth)
    if max_height is not None:
        conditions.append("height_cm IS NOT NULL AND height_cm <= %s")
        params.append(max_height)
    if store is not None:
        conditions.append("store ILIKE %s")
        params.append(store)

    where_clause = ("WHERE " + " AND ".join(conditions)) if conditions else ""

    query = f"""
        SELECT id, sprcode, title, price, url, image_url, categories,
               width_cm, depth_cm, height_cm, store
        FROM products
        {where_clause}
        ORDER BY id
        LIMIT %s OFFSET %s
    """
    params.extend([limit, offset])

    cur.execute(query, params)
    rows = cur.fetchall()

    # Toplam sonuç sayısını da verelim (sayfalama için faydalı)
    count_query = f"SELECT COUNT(*) FROM products {where_clause}"
    cur.execute(count_query, params[:-2])  # limit/offset olmadan
    total = cur.fetchone()["count"]

    cur.close()
    conn.close()

    return {"total": total, "count": len(rows), "results": rows}


@app.get("/products/{product_id}")
def get_product(product_id: int):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute("SELECT * FROM products WHERE id = %s", (product_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()

    if row is None:
        return {"error": "Ürün bulunamadı"}
    return row


@app.get("/stores")
def get_stores():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT store, COUNT(*) FROM products GROUP BY store ORDER BY store")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"store": r[0], "count": r[1]} for r in rows]


@app.get("/categories")
def get_categories():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT DISTINCT unnest(categories) AS category
        FROM products
        ORDER BY category
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [r[0] for r in rows]
