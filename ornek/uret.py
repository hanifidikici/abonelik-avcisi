"""Uydurma bir yıllık kart ekstresi üretir. İşyeri adları ve tutarlar gerçek değildir.  python ornek/uret.py -> ornek/ekstre.csv"""
import os
import random
from datetime import date, timedelta

R = random.Random(12)
ABONE = [  # ad, ayın günü, [(başlangıç ayı, tutar)], son ay
    ("DIZIKUTUSU*UYELIK 4471 ISTANBUL TR", 4, [(1, 119.99), (6, 189.99)], 12), ("MUZIKAP PREMIUM 88213 IRL", 11, [(1, 59.99), (9, 79.99)], 12), ("BULUT DEPO 200GB 0012 LUX", 17, [(1, 39.99)], 12),
    ("FORMDA SPOR SALONU ISTANBUL", 1, [(1, 650), (7, 890)], 12), ("OYUN GECIDI AYLIK 7765", 22, [(3, 134.50)], 12), ("FOTOPRO EDITOR 5521 USA", 9, [(1, 249.90)], 12), ("GUNLUK HABER PLUS 104", 27, [(2, 45)], 12), ("DIL KURSUM ONLINE 3391", 14, [(1, 99.90)], 5)]
MARKET = ["KOSEDEKI MARKET", "MAHALLE FIRINI", "BENZIN ISTASYONU", "KAFE DURAK", "ECZANE SIFA", "KITAPCI", "PAZARYERI ALISVERIS", "LOKANTA USTA", "TAKSI", "KIRTASIYE"]


def tr(v):
    return f"{v:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def uret():
    s = [(date(2026, ay, gun), ad, next(t for b, t in reversed(f) if ay >= b)) for ad, gun, f, son in ABONE for ay in range(f[0][0], son + 1) if date(2026, ay, gun) <= date(2026, 12, 24)]
    s += [(date(2026, ay, 19) + timedelta(days=R.randint(-2, 2)), "ELEKTRIK DAGITIM FATURA", round(R.uniform(420, 980), 2)) for ay in range(1, 13)]
    s += [(date(2026, 1, 1) + timedelta(days=R.randint(0, 357)), f"{R.choice(MARKET)} {R.randint(100, 999)} ISTANBUL TR", round(R.uniform(25, 1400), 2)) for _ in range(310)]
    s += [(date(2026, ay, 25), "TELEFON TAKSIT %d/6" % ay, 2150.0) for ay in range(1, 7)]
    return sorted(s)


if __name__ == "__main__":
    y = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ekstre.csv")
    with open(y, "w", encoding="cp1254", newline="\r\n") as f:
        f.write("ÖRNEK KART EKSTRESİ;;;\nİşlem Tarihi;Açıklama;Tutar (TL);Kalan Bakiye\n")
        for i, (d, a, t) in enumerate(uret()):
            f.write(f"{d:%d.%m.%Y};{a};{tr(t)};{tr(40000 - i * 37.5)}\n")
    print(y)
