# ---------------------------------------------------------------
# KÜTÜPHANELER (hazır araç kutuları)
# ---------------------------------------------------------------
import os                                   # Dosya yolu işleri (dosya adı alma, dosya var mı bakma)
import tkinter as tk                        # Pencere, buton, etiket yapmak için ana kütüphane
from tkinter import filedialog, messagebox  # filedialog: dosya seç/kaydet penceresi, messagebox: hata kutusu
from typing import Callable                 # "Bu bir fonksiyon" demek için tip ipucu

import numpy as np                          # Fotoğrafı sayı tablosu olarak tutmak için
from PIL import Image, ImageTk              # Image: resim işleme, ImageTk: resmi tkinter'da göstermek için

from src.core import islemler as F          # Filtrelerin yazıldığı kendi dosyan. F.gri, F.negatif gibi kullanılır


class Uygulama:
    # -----------------------------------------------------------
    # __init__: Pencere açılırken BİR KERE çalışır, ekranı kurar
    # -----------------------------------------------------------
    def __init__(self, kok: tk.Tk) -> None:
        self.kok = kok                              # Ana pencereyi sınıfın içinde saklıyoruz
        self.kok.title("Mini Foto Filtre 🌸")       # Pencerenin üstündeki başlık
        self.kok.configure(bg="#fce4ec")            # Pencere arka plan rengi (açık pembe)

        # Fotoğrafın 3 farklı kopyasını tutuyoruz:
        self.orijinal: np.ndarray | None = None     # Dokunulmamış ilk hal. "Sıfırla" buna döner
        self.taban: np.ndarray | None = None        # Kaydırıcının üzerinde çalıştığı hal
        self.dizi: np.ndarray | None = None         # Ekranda gördüğün güncel hal
        self.tk_resim = None                        # tkinter'ın gösterdiği resim (referans tutmazsak ekrandan kaybolur)
        self.gecmis: list[np.ndarray] = []          # Geri Al için eski halleri biriktiren liste

        # 1) Görüntü alanı: fotoğrafın görüneceği etiket
        self.resim_etiketi = tk.Label(
            kok,
            bg="#f8bbd0",                           # Arka plan rengi
            fg="#880e4f",                           # Yazı rengi
            text="Fotoğraf açmak için 'Aç' butonuna tıklayın 🌸",  # Fotoğraf yokken görünen yazı
            font=("Segoe UI", 10),
            bd=2,                                   # Kenarlık kalınlığı
            relief="solid",                         # Kenarlık stili
            highlightbackground="#ec407a",
        )
        self.resim_etiketi.pack(padx=16, pady=(16, 10))  # pack: etiketi pencereye yerleştirir

        # 2) Üst buton sırası: dosya işlemleri ve geometrik işlemler
        # Her eleman (buton yazısı, tıklanınca çalışacak fonksiyon) şeklinde
        self._buton_cubugu([
            ("📂 Aç", self.ac),
            ("↩ Sıfırla", self.sifirla),
            ("↶ Geri Al", self.geri_al),
            # lambda: "tıklanınca çalıştır" demek. Lambda olmasa filtre program açılırken hemen çalışırdı
            ("↻ Döndür", lambda: self.uygula(F.dondur)),
            ("⇄ Aynala", lambda: self.uygula(F.aynala)),
            ("💾 Kaydet", self.kaydet),
        ])

        # 3) Temel renk filtreleri
        self._buton_cubugu([
            ("Gri", lambda: self.uygula(F.gri)),
            # d = o anki fotoğraf. +40 parlaklık ekler
            ("Parlak +", lambda: self.uygula(lambda d: F.parlaklik(d, 40))),
            ("Karart –", lambda: self.uygula(lambda d: F.parlaklik(d, -40))),
            ("Negatif", lambda: self.uygula(F.negatif)),
        ])

        # 4) Gelişmiş filtreler
        self._buton_cubugu([
            ("Eşikle", lambda: self.uygula(lambda d: F.esik(d, 128))),    # 128 üstü beyaz, altı siyah
            ("Sepya", lambda: self.uygula(F.sepya)),                      # Eski fotoğraf efekti
            ("Bulanık", lambda: self.uygula(lambda d: F.bulanik(d, 3))),  # 3 = bulanıklık gücü
            ("Kenar", lambda: self.uygula(F.kenar)),                      # Kenarları bulur
            ("Sobel", lambda: self.uygula(F.kenar_sobel)),                # Daha gelişmiş kenar bulma
            ("Keskinleştir", lambda: self.uygula(F.keskinlestir)),
        ])

        # 5) Damga satırı: yazı kutusu + buton yan yana
        damga_cerceve = tk.Frame(kok, bg="#fce4ec")   # Frame: içine birden fazla şey koyduğumuz kutu
        damga_cerceve.pack(pady=(8, 6))

        # Damga yazısının yazıldığı kutu
        self.damga_metni = tk.Entry(
            damga_cerceve,
            width=24,
            bg="#fff0f5",
            fg="#880e4f",
            insertbackground="#c2185b",             # Yanıp sönen imlecin rengi
            relief="flat",
            font=("Segoe UI", 10),
            highlightthickness=1,
            highlightbackground="#f48fb1",
            highlightcolor="#ec407a",
        )
        self.damga_metni.insert(0, "© Betül")        # Kutunun içindeki varsayılan yazı
        self.damga_metni.pack(side="left", ipady=6, padx=(0, 8))  # side="left": soldan sağa diz

        # "Damga Ekle" butonu
        tk.Button(
            damga_cerceve,
            text="Damga Ekle",
            command=self.damgala,                    # Tıklanınca damgala() çalışır
            bg="#ec407a",
            fg="white",
            activebackground="#d81b60",              # Tıklarken görünen renk
            activeforeground="white",
            relief="flat",
            padx=14,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",                          # Üstüne gelince el işareti çıkar
        ).pack(side="left")

        # 6) Canlı parlaklık kaydırıcısı
        kaydirici_cerceve = tk.Frame(kok, bg="#fce4ec")
        kaydirici_cerceve.pack(fill="x", padx=28, pady=(6, 4))

        tk.Label(
            kaydirici_cerceve,
            text="Parlaklık",
            bg="#fce4ec",
            fg="#880e4f",
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(0, 10))

        self.kaydirici = tk.Scale(
            kaydirici_cerceve,
            from_=-100,                              # En sol değer
            to=100,                                  # En sağ değer
            orient="horizontal",                     # Yatay kaydırıcı
            command=self.kaydir,                     # Her oynatışta kaydir() çalışır
            bg="#fce4ec",
            fg="#880e4f",
            troughcolor="#f8bbd0",                   # Kaydırıcı çizgisinin rengi
            activebackground="#ec407a",
            highlightthickness=0,
        )
        self.kaydirici.set(0)                        # Başlangıç değeri: 0
        self.kaydirici.pack(side="left", fill="x", expand=True)

        # 7) Alt durum çubuğu: kullanıcıya bilgi mesajı gösterir
        self.durum = tk.Label(
            kok,
            text="Hazır.",
            bg="#fce4ec",
            fg="#ad1457",
            anchor="w",                              # Yazıyı sola yasla
            font=("Segoe UI", 9),
        )
        self.durum.pack(fill="x", padx=16, pady=(6, 12))

        # Program açılınca ornek/manzara.png varsa otomatik yükle
        ornek_yol = os.path.join("ornek", "manzara.png")
        if os.path.exists(ornek_yol):
            self._yukle_yol(ornek_yol)

    # -----------------------------------------------------------
    # Yardımcı fonksiyon: (yazı, fonksiyon) listesinden buton sırası yapar
    # Tek tek buton yazmamak için var
    # -----------------------------------------------------------
    def _buton_cubugu(self, ogeler: list[tuple[str, Callable]]) -> None:
        cerceve = tk.Frame(self.kok, bg="#fce4ec")   # Butonları yan yana tutacak kutu
        cerceve.pack(pady=3)
        for metin, komut in ogeler:                  # Listedeki her çift için bir buton yap
            tk.Button(
                cerceve,
                text=metin,
                command=komut,
                bg="#f48fb1",
                fg="#4a0e2e",
                activebackground="#f06292",
                activeforeground="white",
                relief="flat",
                width=11,
                pady=6,
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
            ).pack(side="left", padx=3)

    # -----------------------------------------------------------
    # Verilen yoldaki fotoğrafı yükler
    # -----------------------------------------------------------
    def _yukle_yol(self, yol: str) -> None:
        try:
            self.orijinal = F.yukle(yol)             # Dosyayı sayı tablosuna çevirip al
        except Exception as e:                       # Açılamazsa program çökmesin
            messagebox.showerror("Hata", f"Fotoğraf açılamadı:\n{e}")
            return
        self.dizi = self.orijinal.copy()             # .copy(): kopya al, orijinal bozulmasın
        self.gecmis.clear()                          # Yeni fotoğraf, eski geçmiş silinir
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)                        # Kaydırıcıyı sıfıra çek
        self.goster()                                # Ekrana bas
        h, w = self.dizi.shape[:2]                   # Yükseklik ve genişlik
        ad = os.path.basename(yol)                   # Yoldan sadece dosya adını al
        self.durum.config(text=f"Açıldı: {ad} · {w}×{h} piksel")

    # -----------------------------------------------------------
    # Sayı tablosunu (dizi) resme çevirip ekrandaki etikete basar
    # Her değişiklikten sonra çağrılır, yoksa ekran güncellenmez
    # -----------------------------------------------------------
    def goster(self) -> None:
        if self.dizi is None:                        # Fotoğraf yoksa bir şey yapma
            return
        im = Image.fromarray(self.dizi.astype(np.uint8))   # Sayı tablosu -> resim (sayılar 0-255 tam sayı olmalı)
        self.tk_resim = ImageTk.PhotoImage(im)             # tkinter'ın anlayacağı formata çevir
        self.resim_etiketi.config(image=self.tk_resim, text="", width=im.width, height=im.height)

    # -----------------------------------------------------------
    # Bütün filtre butonlarının ortak kodu
    # fn = uygulanacak filtre fonksiyonu
    # -----------------------------------------------------------
    def uygula(self, fn) -> None:
        if self.dizi is None:                        # Fotoğraf açık değilse hiçbir şey yapma
            return
        self.gecmis.append(self.dizi.copy())         # Filtreden ÖNCEKİ hali geçmişe kaydet (Geri Al için)
        self.dizi = fn(self.dizi)                    # Filtreyi uygula
        self.taban = self.dizi.copy()                # Kaydırıcı artık bu yeni hal üzerinde çalışsın
        self.kaydirici.set(0)
        self.goster()
        self.durum.config(text="Filtre uygulandı. (Sıfırla ile orijinale dönebilirsiniz.)")

    # -----------------------------------------------------------
    # Kutudaki yazıyı fotoğrafa damga olarak basar
    # -----------------------------------------------------------
    def damgala(self) -> None:
        if self.dizi is None:
            return
        metin = self.damga_metni.get().strip() or "© Betül"  # Kutu boşsa varsayılan yazıyı kullan
        self.gecmis.append(self.dizi.copy())         # Geri Al için kaydet
        self.dizi = F.damga(self.dizi, metin)
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)
        self.goster()
        self.durum.config(text=f"Damga eklendi: “{metin}”")

    # -----------------------------------------------------------
    # Kaydırıcı her oynadığında çalışır
    # deger: kaydırıcının o anki değeri (yazı olarak gelir, int ile sayıya çeviriyoruz)
    # -----------------------------------------------------------
    def kaydir(self, deger: str) -> None:
        if self.taban is None:
            return
        # Her seferinde "taban" üzerine uyguluyoruz, ekrandaki üstüne değil.
        # Yoksa parlaklık üst üste biner ve fotoğraf bembeyaz olur
        self.dizi = F.parlaklik(self.taban, int(deger))
        self.goster()

    # -----------------------------------------------------------
    # "Aç" butonu: dosya seçme penceresi açar
    # -----------------------------------------------------------
    def ac(self) -> None:
        yol = filedialog.askopenfilename(
            filetypes=[("Görüntü Dosyaları", "*.png *.jpg *.jpeg *.bmp *.webp")]  # Sadece resim dosyalarını göster
        )
        if yol:                                      # Kullanıcı iptal etmediyse
            self._yukle_yol(yol)

    # -----------------------------------------------------------
    # "Sıfırla" butonu: orijinal fotoğrafa geri döner
    # -----------------------------------------------------------
    def sifirla(self) -> None:
        if self.orijinal is None:
            return
        self.gecmis.append(self.dizi.copy())         # Yanlışlıkla basılırsa Geri Al ile dönülebilsin
        self.dizi = self.orijinal.copy()
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)
        self.goster()
        self.durum.config(text="Orijinal görüntüye dönüldü.")

    # -----------------------------------------------------------
    # "Geri Al" butonu: son işlemi geri alır
    # -----------------------------------------------------------
    def geri_al(self) -> None:
        if not self.gecmis:                          # Liste boşsa geri alınacak bir şey yok
            self.durum.config(text="Geri alınacak bir işlem yok.")
            return
        self.dizi = self.gecmis.pop()                # pop(): listenin son elemanını çıkarıp verir
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)
        self.goster()
        self.durum.config(text=f"Son işlem geri alındı. (Kalan adım: {len(self.gecmis)})")

    # -----------------------------------------------------------
    # "Kaydet" butonu: fotoğrafı diske yazar
    # -----------------------------------------------------------
    def kaydet(self) -> None:
        if self.dizi is None:
            return
        yol = filedialog.asksaveasfilename(          # "Nereye kaydedeyim?" penceresi
            defaultextension=".png",                 # Uzantı yazılmazsa .png ekle
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")],
        )
        if yol:
            F.kaydet(self.dizi, yol)
            self.durum.config(text=f"Kaydedildi: {os.path.basename(yol)}")


# ---------------------------------------------------------------
# Programı başlatan fonksiyon (main.py bunu çağırır)
# ---------------------------------------------------------------
def calistir() -> None:
    kok = tk.Tk()          # Boş ana pencereyi oluştur
    Uygulama(kok)          # Bizim sınıfı bu pencerenin içine kur
    kok.mainloop()         # Pencereyi açık tut ve tıklamaları dinle (bu olmazsa pencere hemen kapanır)