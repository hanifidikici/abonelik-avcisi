# abonelik-avcisi

Banka ya da kart ekstresinde düzenli tekrar eden ödemeleri bulan bir Python aracı. Abonelikleri, sessizce gelen zamları ve yıllık toplamı gösterir. Ekstreniz bilgisayarınızda kalır, internete bağlanmaz.

```
7 abonelik
  FORMDA SPOR SALONU ISTANBUL            890,00 TL  aylık     yılda  10.680 TL
      zam: 650,00 -> 890,00 TL (%37), 07.2026
  DIZIKUTUSU*UYELIK 4471 ISTANBUL TR     189,99 TL  aylık     yılda   2.280 TL
      zam: 119,99 -> 189,99 TL (%58), 06.2026
  ...
ayda 1.629,37 TL, yılda 19.552 TL

durmuş görünenler: DIL KURSUM ONLINE 3391 (son 14.05.2026)
```

Örnekteki işyerleri ve tutarlar uydurma.

## Kullanım

Bankanızın internet şubesinden hesap ya da kart hareketlerini CSV veya Excel olarak indirin. En az üç ay gerekir, bir yıl en iyisi.

```bash
git clone <bu reponun adresi>
cd abonelik-avcisi
python avci.py ekstre.csv
python avci.py ocak.csv subat.csv mart.csv     # ay ay indirdiyseniz
```

Excel için `pip install openpyxl` gerekir, CSV için ek paket gerekmez.

## Nasıl buluyor

1. Tarih, açıklama ve tutar sütunlarını içerikten seçer, bakiye sütununu ayırır. Türkçe sayı biçimini (`1.234,56`) ve eski Windows Türkçe kodlamasını okur.
2. Açıklamadaki kod, şehir ve ülkeyi atıp aynı işyerini gruplar.
3. Aralığı haftalık, aylık, üç aylık ya da yıllık düzene uyanları alır.
4. Tutarı neredeyse sabit olanları abonelik, her ay değişenleri fatura sayar. Taksit, havale ve maaş satırlarını atlar.

## Sınırlar

- PDF ekstre okumaz.
- Aynı abonelik her ay farklı adla geçiyorsa ayrı görünür ya da kaçar.
- Uygulama mağazası üzerinden ödenenler tek ad altında toplanır, hangi uygulama olduğunu ekstre yazmaz.
- Banka biçimleri çok çeşitli. Okuyamadığı bir dosya olursa sütun başlıklarını yazıp bildirin, hareketlerinizi paylaşmayın.

## Testler

```bash
python -m unittest
```

MIT lisansı.
