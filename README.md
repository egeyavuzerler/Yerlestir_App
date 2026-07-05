# Yerleştir

Türkiye'deki mobilya mağazalarını tarayıp, kullanıcının fiyat/boyut kriterlerine
göre filtreleyebildiği ve seçilen mobilyayı AR (artırılmış gerçeklik) ile kendi
odasına yerleştirebildiği bir mobil uygulama.

## Proje Yapısı

```
Yerlestir_App/
├── ios/                    # iOS uygulaması (Swift + RealityKit + RoomPlan)
├── scrapers/                # Mağaza veri toplama scriptleri
│   ├── ikea/                 # IKEA Türkiye scraper'ı (Playwright tabanlı)
│   ├── istikbal/              # İstikbal scraper'ı (statik HTML tabanlı)
│   └── bellona/               # Bellona scraper'ı (statik HTML tabanlı)
└── api/                      # FastAPI backend (ürünleri sorgulama)
```

## Veri Toplama

Her mağaza klasöründe kategori keşfi, ürün listesi çekme, boyut bilgisi çekme
ve veritabanına aktarma scriptleri sırasıyla bulunur. Detaylar için her
klasördeki scriptlerin başındaki docstring'lere bakabilirsin.

## API

`api/main.py` dosyası, PostgreSQL'deki `products` tablosunu sorgulayan bir
FastAPI uygulamasıdır. Çalıştırmak için:

```bash
cd api
pip install fastapi uvicorn psycopg2-binary
python3 -m uvicorn main:app --reload
```

## iOS Uygulaması

`ios/Yerlestir.xcodeproj` dosyasını Xcode ile aç. ARKit/RealityKit
kullanıldığı için gerçek bir iOS cihazında (Simulator'da kamera çalışmaz)
test edilmesi gerekir.

## Durum

- [x] IKEA veri toplama (~8800 ürün)
- [x] İstikbal veri toplama (~1200 ürün)
- [x] Bellona veri toplama (~1250 ürün)
- [x] Sorgulanabilir API
- [ ] AR / kamera entegrasyonu (devam ediyor)
- [ ] Diğer mağazaların eklenmesi (Doğtaş, Enza Home, vb.)
