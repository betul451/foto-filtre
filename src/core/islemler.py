import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def yukle(yol: str) -> np.ndarray:
    """Dosyadan oku, RGB'ye çevir, numpy dizisi döndür."""
    return np.array(Image.open(yol).convert("RGB"))


def kaydet(d: np.ndarray, yol: str) -> None:
    """numpy dizisini dosyaya yaz."""
    Image.fromarray(d.astype(np.uint8)).save(yol)


def gri(d: np.ndarray) -> np.ndarray:
    """Gri tonlama: ağırlıklı ortalama (0.299 R + 0.587 G + 0.114 B)."""
    g = 0.299 * d[:, :, 0] + 0.587 * d[:, :, 1] + 0.114 * d[:, :, 2]
    g = g.astype(np.uint8)
    return np.stack([g, g, g], axis=2)


def parlaklik(d: np.ndarray, miktar: int) -> np.ndarray:
    """Her piksele 'miktar' ekle/çıkar (clip ile taşmayı önle)."""
    sonuc = d.astype(np.int16) + miktar
    return np.clip(sonuc, 0, 255).astype(np.uint8)


def negatif(d: np.ndarray) -> np.ndarray:
    """Negatif: her değeri 255'ten çıkar."""
    return (255 - d).astype(np.uint8)


def esik(d: np.ndarray, t: int = 128) -> np.ndarray:
    """Eşikleme: t'den büyükse beyaz, değilse siyah."""
    g = gri(d)[:, :, 0]
    bw = np.where(g >= t, 255, 0).astype(np.uint8)
    return np.stack([bw, bw, bw], axis=2)


def sepya(d: np.ndarray) -> np.ndarray:
    """Sepya: eski fotoğraf tonu."""
    r, g, b = d[:, :, 0], d[:, :, 1], d[:, :, 2]
    yr = 0.393 * r + 0.769 * g + 0.189 * b
    yg = 0.349 * r + 0.686 * g + 0.168 * b
    yb = 0.272 * r + 0.534 * g + 0.131 * b
    out = np.stack([yr, yg, yb], axis=2)
    return np.clip(out, 0, 255).astype(np.uint8)


def dondur(d: np.ndarray) -> np.ndarray:
    """90° saat yönünde döndür."""
    return np.rot90(d, k=-1).copy()


def aynala(d: np.ndarray) -> np.ndarray:
    """Yatay aynalama (sağ-sol)."""
    return np.fliplr(d).copy()


def bulanik(d: np.ndarray, yaricap: float = 3) -> np.ndarray:
    """Bulanıklaştırma (Gauss)."""
    im = Image.fromarray(d.astype(np.uint8)).filter(ImageFilter.GaussianBlur(yaricap))
    return np.array(im)


def kenar(d: np.ndarray) -> np.ndarray:
    """Pillow'un hazır FIND_EDGES kenar bulma filtresi."""
    im = Image.fromarray(d.astype(np.uint8)).convert("L").filter(ImageFilter.FIND_EDGES)
    k = np.array(im).astype(np.uint8)
    return np.stack([k, k, k], axis=2)


def kenar_sobel(d: np.ndarray) -> np.ndarray:
    """Sobel kenar bulma (3x3 konvolüsyon - saf NumPy)."""
    g = gri(d)[:, :, 0].astype(np.float32)

    # Yatay (Gx) ve dikey (Gy) Sobel çekirdekleri (kernel)
    kx = np.array([[-1, 0, 1],
                   [-2, 0, 2],
                   [-1, 0, 1]], dtype=np.float32)
    ky = np.array([[-1, -2, -1],
                   [0, 0, 0],
                   [1, 2, 1]], dtype=np.float32)

    # Kenarlarda boyut düşmemesi için 1 piksellik çerçeve (padding) ekle
    pad = np.pad(g, pad_width=1, mode="edge")
    h, w = g.shape
    gx = np.zeros_like(g)
    gy = np.zeros_like(g)

    # 3x3 kayan pencere ile konvolüsyon
    for i in range(3):
        for j in range(3):
            pencere = pad[i:i + h, j:j + w]
            gx += kx[i, j] * pencere
            gy += ky[i, j] * pencere

    # Gradyan büyüklüğü
    buyukluk = np.sqrt(gx ** 2 + gy ** 2)
    sonuc = np.clip(buyukluk, 0, 255).astype(np.uint8)
    return np.stack([sonuc, sonuc, sonuc], axis=2)


def keskinlestir(d: np.ndarray) -> np.ndarray:
    """Keskinleştirme (Pillow SHARPEN)."""
    im = Image.fromarray(d.astype(np.uint8)).filter(ImageFilter.SHARPEN)
    return np.array(im)


def damga(d: np.ndarray, metin: str = "© Foto Filtre") -> np.ndarray:
    """Görüntünün sağ-alt köşesine yarı saydam metin damgası basar."""
    im = Image.fromarray(d.astype(np.uint8)).convert("RGBA")
    h, w = d.shape[0], d.shape[1]
    punto = max(14, w // 16)
    try:
        font = ImageFont.truetype("arialbd.ttf", punto)
    except OSError:
        font = ImageFont.load_default()

    katman = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ciz = ImageDraw.Draw(katman)
    sol, ust, sag, alt = ciz.textbbox((0, 0), metin, font=font)
    tw, th = sag - sol, alt - ust
    pay = punto // 3
    x, y = w - tw - 2 * pay - 6, h - th - 2 * pay - 6
    ciz.rectangle([x - pay, y - pay, x + tw + pay, y + th + pay],
                  fill=(0, 0, 0, 110))
    ciz.text((x - sol, y - ust), metin, fill=(255, 255, 255, 235), font=font)

    return np.array(Image.alpha_composite(im, katman).convert("RGB"))


