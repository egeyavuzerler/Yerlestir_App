import requests

URL = "https://www.istikbal.com.tr/urun/lexus-8262-2li-sandalye"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
    "Connection": "keep-alive",
    "Referer": "https://www.istikbal.com.tr/",
}

session = requests.Session()
response = session.get(URL, headers=headers, timeout=15)

with open("istikbal_raw.html", "w", encoding="utf-8") as f:
    f.write(response.text)

print(f"Status: {response.status_code}, uzunluk: {len(response.text)}")
