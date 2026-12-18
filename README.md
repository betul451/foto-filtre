# Mini Foto Filtre

Python, NumPy, Pillow ve Tkinter kullanılarak geliştirilmiş katmanlı mimariye sahip masaüstü görüntü işleme uygulaması.

## Özellikler

- **Dosya & Geometrik İşlemler:** Fotoğraf açma, kaydetme, sıfırlama, 90° saat yönünde döndürme, yatay aynalama
- **İşlem Geçmişi (Undo):** Uygulanan adımları `Geri Al` butonuyla adım adım geri alma
- **Temel Renk ve Işık Filtreleri:** Gri tonlama, parlaklık artırma/azaltma, canlı parlaklık kaydırıcısı, negatif
- **Gelişmiş Filtreler:** Eşikleme (siyah-beyaz), sepya, bulanıklaştırma (`GaussianBlur`), keskinleştirme (`SHARPEN`), kenar bulma (`FIND_EDGES`)
- **Sobel Kenar Bulma (Konvolüsyon):** Saf NumPy ile 3×3 yatay ve dikey çekirdek (kernel) gezdirerek gradyan tabanlı kenar çıkarma
- **Damga (Watermark):** Yarı saydam alpha katmanı kullanarak görüntü üzerine özel metin damgası ekleme

## Proje Yapısı

```text
foto_filtre/
├── main.py                  # Uygulama giriş noktası
├── ornek/
│   └── manzara.png          # Örnek test fotoğrafı (isteğe bağlı)
├── src/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   └── islemler.py      # Saf görüntü işleme fonksiyonları (NumPy + Pillow)
│   └── gui/
│       ├── __init__.py
│       └── uygulama.py      # Tkinter grafik arayüzü
├── .gitignore
└── README.md