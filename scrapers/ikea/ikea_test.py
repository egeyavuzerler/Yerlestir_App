import requests

URL = "https://www.ikea.com.tr/urun/lagkapten-beyaz-cok-renkli-140x60-cm-calisma-masasi-tablasi-10607395"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Referer": "https://www.ikea.com.tr/",
    "Upgrade-Insecure-Requests": "1",
}

session = requests.Session()
response = session.get(URL, headers=headers, timeout=15)

print(f"Status code: {response.status_code}")
print(f"Content length: {len(response.text)} karakter")

keywords = ["Genişlik", "Uzunluk", "Kalınlık", "Ebatlar", "cm"]
for kw in keywords:
    count = response.text.lower().count(kw.lower())
    print(f"  '{kw}' geçiyor mu: {count} kez")

with open("ikea_raw.html", "w", encoding="utf-8") as f:
    f.write(response.text)

print("\nHTML 'ikea_raw.html' dosyasına kaydedildi.")
