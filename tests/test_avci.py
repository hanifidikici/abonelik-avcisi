"""python -m unittest  (repo kökünden)"""
import os
import subprocess
import sys
import unittest
from datetime import date, timedelta

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [KOK, os.path.join(KOK, "ornek")]
import avci as a  # noqa: E402
import uret  # noqa: E402


class Coz(unittest.TestCase):
    def test_tutar(self):
        for s, v in {"1.234,56": 1234.56, "-149,99 TL": -149.99, "149.99": 149.99, "(75,00)": -75, "1,234.50": 1234.5, "12.500": 12500, "₺ 89,9": 89.9, "250": 250, "75,00-": -75}.items():
            self.assertAlmostEqual(a.tutar_coz(s), v, msg=s)
        for s in ("", "ABC", "12.03.2026", None, "12 34 x"):
            self.assertIsNone(a.tutar_coz(s))

    def test_tarih(self):
        for s in ("24.12.2026", "24/12/2026 10:22", "2026-12-24", "24.12.26"):
            self.assertEqual(a.gun_coz(s), date(2026, 12, 24))
        self.assertIsNone(a.gun_coz("31.02.2026"))

    def test_anahtar_kod_ve_sehir_atar(self):
        self.assertEqual(a.anahtar("DIZIKUTUSU*ÜYELİK 4471 ISTANBUL TR"), a.anahtar("dizikutusu*uyelik 9983 Ankara"))

    def test_sutunlar_ve_bakiye(self):
        h = a.hareketler([["Tarih", "Bakiye", "Açıklama", "Borç", "Alacak"], ["01.01.2026", "5.000,00", "KIRTASIYE", "40,00", ""], ["02.01.2026", "9.000,00", "MAAS", "", "4.000,00"], ["03.01.2026", "8.900,00", "KAFE", "100,00", ""]])
        self.assertEqual([(x.aciklama, x.tutar) for x in h], [("KIRTASIYE", 40), ("KAFE", 100)])

    def test_eksi_harcamadir(self):
        h = a.hareketler([["Date", "Description", "Amount"], ["2026-01-01", "SHOP", "-10.00"], ["2026-01-02", "SALARY", "900.00"], ["2026-01-05", "SHOP", "-12.00"]])
        self.assertEqual([x.tutar for x in h], [10, 12])


class Bul(unittest.TestCase):
    def test_ornek(self):
        h = [a.Hareket(*x) for x in uret.uret()]
        ab, fat = a.bul(h)
        aktif = {a.anahtar(x["ad"]): x for x in ab if not x["durmus"]}
        self.assertEqual(len(aktif), 7)
        self.assertEqual([a.anahtar(x["ad"]) for x in ab if x["durmus"]], ["dil kursum online"])
        self.assertEqual([(g.month, e, y) for g, e, y in aktif["dizikutusu uyelik"]["zam"]], [(6, 119.99, 189.99)])
        self.assertEqual([a.anahtar(x["ad"]) for x in fat], ["elektrik dagitim fatura"])
        self.assertFalse(any("TAKSIT" in x["ad"] for x in ab + fat))

    def test_yillik_ve_haftalik(self):
        h = [a.Hareket(date(2025, 3, 3), "ALAN ADI YENILEME", 500), a.Hareket(date(2026, 3, 4), "ALAN ADI YENILEME", 700)] + [a.Hareket(date(2026, 1, 1) + timedelta(days=7 * i), "SU BAYI", 60) for i in range(9)]
        d = {a.anahtar(x["ad"]): x["donem"] for x in a.bul(h)[0]}
        self.assertEqual(d, {"alan adi yenileme": "yıllık", "su bayi": "haftalık"})

    def test_duzensiz_alisveris_abonelik_degil(self):
        g = [date(2026, 1, 1) + timedelta(days=x) for x in (0, 3, 40, 47, 99, 180, 190)]
        self.assertEqual(a.bul([a.Hareket(x, "MARKET", 100) for x in g]), ([], []))

    def test_komut(self):
        r = subprocess.run([sys.executable, os.path.join(KOK, "avci.py"), os.path.join(KOK, "ornek", "ekstre.csv")], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("7 abonelik", r.stdout)


if __name__ == "__main__":
    unittest.main()
