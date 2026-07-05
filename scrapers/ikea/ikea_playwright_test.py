"""
Playwright ile IKEA sayfasını GERÇEK bir tarayıcıda açar, JavaScript'in
çalışıp ürünleri doldurmasını bekler, sonra render edilmiş HTML'i kaydeder.

Kurulum (bir kere yapman yeterli):
    pip3 install playwright
    python3 -m playwright install chromium

Çalıştırmak için:
    python3 ikea_playwright_test.py
"""

from playwright.sync_api import sync_playwright

URL = "https://www.ikea.com.tr/kategori/tekli-koltuklar?page=8"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)  # headless=False yaparsan tarayıcıyı görürsün
    page = browser.new_page()

    print(f"Sayfaya gidiliyor: {URL}")
    page.goto(URL, wait_until="networkidle", timeout=30000)

    # Çerez popup'ını kapat ("Tümünü Kabul Et" butonuna bas)
    try:
        page.click("text=Tümünü Kabul Et", timeout=5000)
        print("Çerez popup'ı kapatıldı.")
    except Exception:
        print("Çerez popup'ı bulunamadı (zaten kapalı olabilir).")

    # Konum seçim popup'ını kapat (Escape tuşu genelde modal'ları kapatır)
    page.keyboard.press("Escape")
    page.wait_for_timeout(500)

    # Ürün kartlarının yüklenmesi için biraz daha bekleyelim (JS'in datayı doldurması için)
    page.wait_for_timeout(2000)

    # lazy_load: true olduğu için ürünler scroll edildikçe yükleniyor olabilir.
    # Sayfayı birkaç kez aşağı kaydırıp her seferinde biraz bekleyelim.
    for i in range(8):
        page.mouse.wheel(0, 2000)
        page.wait_for_timeout(1000)
        print(f"Scroll {i+1}/8 yapıldı...")

    html = page.content()
    print(f"Render edilmiş HTML uzunluğu: {len(html)} karakter")

    keywords = ["Sepete Ekle", "LILLEHEM", "ROCKSJÖN", "product-item"]
    for kw in keywords:
        count = html.lower().count(kw.lower())
        print(f"  '{kw}' geçiyor mu: {count} kez")

    with open("ikea_rendered.html", "w", encoding="utf-8") as f:
        f.write(html)

    # Görsel olarak da görelim, sayfanın ekran görüntüsünü alalım
    page.screenshot(path="ikea_screenshot.png", full_page=True)

    browser.close()

print("\nRender edilmiş HTML 'ikea_rendered.html' dosyasına kaydedildi.")
print("Ekran görüntüsü 'ikea_screenshot.png' dosyasına kaydedildi.")