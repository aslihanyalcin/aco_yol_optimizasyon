# İstanbul Tarihi Mekanlar: Karınca Kolonisi ile Rota Optimizasyonu

**Senaryo 6:** Bir tur şirketi için İstanbul'daki 15 tarihi mekanı minimum mesafeyle gezen,
başladığı noktaya dönen rota.

## Kullanılan servisler
- **Nominatim (OpenStreetMap):** koordinatlar
- **OSRM:** sürüş mesafesi matrisi ve yol çizgisi
- **Folium:** harita

API anahtarı gerekmez. Servislere erişilemezse yaklaşık yedek koordinatlar ve kuş uçuşu
mesafe kullanılır; arayüz bunu uyarı olarak gösterir.

## Kurulum ve çalıştırma
    pip install -r requirements.txt
    streamlit run main.py

## Kullanım
Sol menüden karınca sayısı, iterasyon, α, β, buharlaşma oranı ve başlangıç noktasını seçip
**Algoritmayı başlat** düğmesine basın.

## ACO yöntemi
Karınca, i noktasından j noktasına `feromon^α * (1/mesafe)^β` ile orantılı olasılıkla gider.
Her iterasyonda feromon `(1-ρ)` ile buharlaşır, her tur `Q/L` kadar feromon bırakır,
en iyi tur ayrıca ödüllendirilir (elit karınca).

## Yapı
- `main.py` arayüz, `config.py` ayarlar
- `data/` mekanlar
- `core/` haversine, mesafe matrisi, ACO
- `visual/` grafikler
- `aco_istanbul.ipynb` adım adım anlatım

## Sınırlamalar
Mesafeler araç yoluna göredir (yaya ve vapur ulaşımı optimize edilmez). Ziyaret süreleri ve
trafik hesaba katılmadığından turun 1 güne sığacağı garanti değildir. ACO sezgiseldir;
her çalıştırmada mutlak en kısa tur garanti edilmez.
