"""Banka ekstresinde düzenli tekrar eden ödemeleri bulur: abonelikler, zamlar, yıllık toplam. Dosya bilgisayarınızda kalır.

  python avci.py ekstre.csv
  python avci.py ocak.csv subat.csv mart.csv ...     birden çok dosya birleştirilir
  python avci.py ekstre.xlsx                          (pip install openpyxl)

En az üç aylık hareket gerekir; bir yıllık ekstre en iyi sonucu verir.
"""
from __future__ import annotations

import argparse
import csv
import io
import os
import re
import statistics
import sys
from collections import defaultdict, namedtuple
from datetime import date, datetime

Hareket = namedtuple("Hareket", "gun aciklama tutar")
TARIH = [(re.compile(r"^(\d{1,2})[./-](\d{1,2})[./-](\d{4})"), "gay"), (re.compile(r"^(\d{4})[./-](\d{1,2})[./-](\d{1,2})"), "yag"), (re.compile(r"^(\d{1,2})[./-](\d{1,2})[./-](\d{2})\b"), "ga2")]
DONEM = [("haftalık", 7, 1, 4, 52), ("aylık", 30.4, 5, 3, 12), ("üç aylık", 91, 9, 3, 4), ("yıllık", 365, 12, 2, 1)]  # ad, gün, tolerans, en az tekrar, yılda kaç
KDUZ = str.maketrans("ÇĞİÖŞÜçğıöşüâîû", "CGIOSUcgiosuaiu")
ATLA = re.compile(r"\b(maas|havale|eft|fast|para (cekme|yatirma)|atm|virman|odeme(niz)? icin tesekkur|kredi karti odemesi|iade|taksit)\b")
YER = re.compile(r"\b(istanbul|ankara|izmir|bursa|antalya|kocaeli|adana|konya|dublin|amsterdam|london|luxembourg|tr|tur|irl|nld|gbr|lux|usa|com|www|http|ltd|sti|as|inc|bv)\b")


def duz(s: str) -> str:
    return s.translate(KDUZ).lower()


def gun_coz(s) -> date | None:
    if isinstance(s, datetime):
        return s.date()
    if isinstance(s, date):
        return s
    s = str(s or "").strip()
    for d, b in TARIH:
        m = d.match(s)
        if m:
            a, x, c = map(int, m.groups())
            try:
                return date(a, x, c) if b == "yag" else date(c + (2000 if b == "ga2" else 0), x, a)
            except ValueError:
                return None
    return None


def tutar_coz(s) -> float | None:
    """'1.234,56', '-149,99 TL', '149.99', '(75,00)' biçimleri."""
    if isinstance(s, (int, float)) and not isinstance(s, bool):
        return float(s)
    s = re.sub(r"(TL|TRY|₺|\s|\xa0|\+)", "", str(s or ""), flags=re.I)
    m = re.fullmatch(r"(-|\()?(\d{1,3}(?:[.,]\d{3})+|\d+)(?:([.,])(\d{1,2}))?(\)|-)?", s)
    if not m:
        return None
    v = float(re.sub(r"[.,]", "", m[2]) + "." + (m[4] or "0"))
    return -v if m[1] or m[5] else v


def oku(yol: str) -> list[list]:
    if yol.lower().endswith((".xlsx", ".xlsm")):
        try:
            import openpyxl
        except ImportError:
            raise ValueError("Excel dosyası için: pip install openpyxl (ya da CSV olarak kaydedin)") from None
        return [list(r) for r in openpyxl.load_workbook(yol, read_only=True, data_only=True).active.iter_rows(values_only=True)]
    with open(yol, "rb") as f:
        ham = f.read()
    try:
        metin = ham.decode("utf-8-sig")
    except UnicodeDecodeError:
        metin = ham.decode("cp1254", "replace")
    ay = max(";\t|,", key=lambda c: sum(min(s.count(c), 12) for s in metin.splitlines()[:40]))
    return list(csv.reader(io.StringIO(metin), delimiter=ay))


def hareketler(satirlar: list[list]) -> list[Hareket]:
    """Sütunları içerikten bulur; bakiye sütununu tutar sanmaz."""
    en = max((len(s) for s in satirlar), default=0)
    veri = [s + [""] * (en - len(s)) for s in satirlar if any(gun_coz(h) for h in s)]
    if not veri:
        raise ValueError("tarih sütunu bulunamadı")
    bas = next((s for s in satirlar if sum(bool(re.search(r"tarih|aciklama|tutar|borc|islem|date|amount|description", duz(str(h or "")))) for h in s) >= 2), [])
    ad = [duz(str(h or "")) for h in bas] + [""] * en
    t = max(range(en), key=lambda i: sum(gun_coz(s[i]) is not None for s in veri))
    sayi = [i for i in range(en) if i != t and sum(tutar_coz(s[i]) is not None for s in veri) >= max(1, .25 * len(veri)) and not re.search(r"bakiye|balance|puan|taksit|dekont|fis|no\b", ad[i])]
    metin = max((i for i in range(en) if i != t and i not in sayi), key=lambda i: sum(len(str(s[i] or "")) for s in veri) * (3 if re.search(r"aciklama|description|isyeri", ad[i]) else 1))
    borc = next((i for i in sayi if re.search(r"borc|debit|harcama", ad[i])), None)
    tut = borc if borc is not None else next((i for i in sayi if re.search(r"tutar|amount", ad[i])), sayi[0] if sayi else None)
    if tut is None:
        raise ValueError("tutar sütunu bulunamadı")
    h = [Hareket(gun_coz(s[t]), re.sub(r"\s+", " ", str(s[metin] or "")).strip(), tutar_coz(s[tut])) for s in veri]
    h = [x for x in h if x.gun and x.tutar]
    if borc is None and any(x.tutar < 0 for x in h):
        eksi = sum(x.tutar < 0 for x in h) >= .3 * len(h)  # hesap hareketi: harcama eksi; kart ekstresi: iade eksi
        h = [x._replace(tutar=-x.tutar) for x in h if x.tutar < 0] if eksi else [x for x in h if x.tutar > 0]
    return [x._replace(tutar=abs(x.tutar)) for x in h]


def anahtar(aciklama: str) -> str:
    s = re.sub(r"\S*\d\S*", " ", duz(aciklama))
    return " ".join(YER.sub(" ", re.sub(r"[^a-z ]", " ", s)).split()[:4])


def bul(h: list[Hareket]) -> tuple[list[dict], list[dict]]:
    """(abonelikler, tutarı değişen düzenli ödemeler) döndürür."""
    grup = defaultdict(list)
    for x in h:
        k = anahtar(x.aciklama)
        if k and not ATLA.search(duz(x.aciklama)):
            grup[k].append(x)
    bitis, abone, fatura = max(x.gun for x in h), [], []
    for k, g in grup.items():
        g.sort(key=lambda x: x.gun)
        tek = [g[0]] + [b for a, b in zip(g, g[1:]) if b.gun != a.gun]
        if len(tek) < 2:
            continue
        ara = [(b.gun - a.gun).days for a, b in zip(tek, tek[1:])]
        orta = statistics.median(ara)
        d = next((d for d in DONEM if abs(orta - d[1]) <= d[2] and len(tek) >= d[3]), None)
        if not d or sum(abs(x - d[1]) <= d[2] for x in ara) < .7 * len(ara):
            continue
        tut = [x.tutar for x in tek]
        farkli = len({round(t) for t in tut})
        kayit = dict(ad=tek[-1].aciklama, donem=d[0], tutar=tut[-1], kez=len(tek), ilk=tek[0].gun, son=tek[-1].gun, yillik=tut[-1] * d[4], odenen=sum(tut), durmus=(bitis - tek[-1].gun).days > d[1] * 1.5,
                     zam=[(b.gun, a.tutar, b.tutar) for a, b in zip(tek, tek[1:]) if b.tutar > a.tutar * 1.02])
        (abone if farkli <= max(2, len(tek) // 3) else fatura).append(kayit)
    return sorted(abone, key=lambda x: (x["durmus"], -x["yillik"])), sorted(fatura, key=lambda x: -x["yillik"])


def para(v: float, kurus: bool = True) -> str:
    return (f"{v:,.2f}" if kurus else f"{v:,.0f}").replace(",", "_").replace(".", ",").replace("_", ".")


def rapor(abone: list[dict], fatura: list[dict], h: list[Hareket]) -> str:
    aktif = [x for x in abone if not x["durmus"]]
    out = [f"{len(h)} hareket, {min(x.gun for x in h):%d.%m.%Y} - {max(x.gun for x in h):%d.%m.%Y}", "", f"{len(aktif)} abonelik"]
    for x in aktif:
        out.append(f"  {x['ad'][:34]:<34} {para(x['tutar']):>10} TL  {x['donem']:<9} yılda {para(x['yillik'], False):>7} TL")
        if x["zam"]:
            ilk, son = x["zam"][0][1], x["zam"][-1][2]
            out.append(f"      zam: {para(ilk)} -> {para(son)} TL (%{100 * (son / ilk - 1):.0f}), " + ", ".join(f"{g:%m.%Y}" for g, _, _ in x["zam"]))
    aylik = sum(x["yillik"] for x in aktif) / 12
    out += ["", f"ayda {para(aylik)} TL, yılda {para(aylik * 12, False)} TL"]
    if any(x["durmus"] for x in abone):
        out += ["", "durmuş görünenler: " + ", ".join(f"{x['ad'][:28]} (son {x['son']:%d.%m.%Y})" for x in abone if x["durmus"])]
    if fatura:
        out += ["", "tutarı değişen düzenli ödemeler (fatura olabilir):"] + [f"  {x['ad'][:34]:<34} son {para(x['tutar'])} TL, {x['donem']}" for x in fatura]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    for akis in (sys.stdout, sys.stderr):
        akis.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Ekstredeki abonelikleri ve zamları bulur.")
    ap.add_argument("dosya", nargs="+", help="CSV ya da XLSX ekstre")
    a = ap.parse_args(argv)
    h = []
    for y in a.dosya:
        try:
            h += hareketler(oku(y))
        except (OSError, ValueError) as e:
            print(f"{os.path.basename(y)}: {e}", file=sys.stderr)
            return 1
    h = list(dict.fromkeys(h))  # çakışan dönemlerdeki aynı satırlar
    if not h:
        print("harcama satırı bulunamadı", file=sys.stderr)
        return 1
    print(rapor(*bul(h), h))
    return 0


if __name__ == "__main__":
    sys.exit(main())
