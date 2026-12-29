# 2. tur: kalite (brief: marvel-karakterleri.md)

Durum: 2026-12-29, hazırlık. Araştırma ve çizim BAŞLAMADI; kullanıcı "devam" deyince başlanır.

## Kullanıcının sözleri (aynen)
> güzel ama spiderman kalitesinde değil hiçbiri , biraz daha kaliteli yap yüzleri falan çok şişkin , bi de neden spidermandaki gibi efektler yok hepsinde.Sözlere ve strange in yüzüne lokinin yüzüne dikkat et gerçekçi olsun vücutlar falan da gerçekçi olsun.Strangin efektleri güel de daha güelk yap farklı şeyler ekle.Bi de sözlere bir sürü şey ekle araştır hareketler bir sürü olsun efekt ve hareketler falan.Venom kötü mesela ironmanin yüzü çok büyük vb tek tek analiz et benedict e benzesin mesela strange venom gerçeğe benzsib falan.

> ağları falan da uzağa fırlatabilsin bir sürü şey yap yani o kısımoarda her karakterde

Yorum: Spider-Man ağını ekranın uzak noktalarına fırlatabilsin; her karakterde de uzağa giden, çeşitli fırlatma ve güç efektleri olsun.

## Neden Spider-Man daha iyi (ilk tespit)
- Yalnız onda özel sahneler var: baş aşağı düşünme, ağ hamakta uyku, iki elle ağ atma, ipli sallanma. Diğerleri aynı ortak pozları (`uret.py`: elsalla, yonet, ziplat, dans, uyu) kullanıyor.
- Strange, Deadpool ve Loki'de elden hedefe giden iz yok (`karakterler.swift` > `efektOynat` içindeki `izli` listesi yalnız sallanma, ucus, suzulme, sicrama).
- Her karakterin tek ekran efekti var ve 1,5-4 dakikada bir geliyor.
- Tüm kafalar aynı 26x29,5 birimlik yumurta, gövde aynı iskelet; yaklaşık 2 kafa boyu oran.

## Karakter karakter (koda ve karelere bakarak ilk analiz; web araştırması yapılacak)
| Karakter | Zayıf | Hedef |
|---|---|---|
| Hepsi | Kafa şişkin, uzuvlar boru gibi | Karaktere özel kafa boyu ve şekli, daha uzun oran, kas ve kostüm hatları |
| Iron Man | Yüz ve kask çok büyük, düz altın yüzey | Küçük köşeli kask, panel çizgileri, ince parlak gözler, omuz zırhı |
| Strange | Geniş çocuk yüzü, iri gözler, saç kask gibi | Benedict Cumberbatch'in Strange'i: uzun dar yüz, çıkık elmacık kemikleri, dar açık renk gözler, şakaklarda ince kır, bakımlı keçi sakal |
| Loki | Yuvarlak yüz, iri gözler | Filmdeki Loki: uzun ince yüz, geriye taranmış siyah saç, sivri çene, alaycı gülüş, daha ince boynuz |
| Venom | Yuvarlak kafa, ince gövde, emoji gibi | İri kaslı gövde, küçük kafa, uzun çene, düzensiz sivri dişler, uzun dil, pençe, parlak simbiyot dokusu |
| Doom | Kapüşon ve maske geniş | Dar metal maske, perçinler, kumaş kıvrımları, ağır pelerin |
| Deadpool | Düz renk alanları | Dikiş ve panel hatları, kemer cepleri, kılıf kayışları |
| Spider-Man | Kalite ölçüsü | Çizimini bozma; yeni söz ve hareket eklenebilir |

## Yapılacaklar
1. Web araştırması: her karakterin film görünüşü, yüz hatları, imza hareketleri, güçleri, konuşma tarzı. Sözler karakterin tarzında kısa Türkçe olsun; film repliği uzun uzun kopyalanmaz.
2. İskelete karaktere özel oran ekle (kafa ölçeği, boyun, omuz, bacak boyu, kas). Spider-Man varsayılanda aynı kalmalı.
3. Sırayla: Strange, Venom, Iron Man, Loki, Doom, Deadpool. Her birinde yeni ve eski çizim yan yana karşılaştırılır.
4. Her karaktere özel düşünme, uyku, hata, bitti ve en az 3 yeni gag sahnesi.
5. Karakter başına birden çok ekran efekti (`efekt-1..n`); Swift rastgele seçer. Hepsinde Spider-Man'deki gibi elden çıkan görünür bir etki. Strange'in efektleri beğenildi, daha güzeli ve farklıları istendi.
   Uzağa fırlatma her karakterde: hedef ekranın herhangi bir yeri (şimdi yalnız 260-620 nokta yana, 160-480 yukarı; `efektOynat` > `hedef`), elden hedefe uçan görünür mermi ya da iz, varınca çarpma efekti. Fikirler: Spider-Man ağ topu, uzun ağ ipi, ekran köşesine ağ; Iron Man füze, repulsor, göğüs ışını; Strange fırlayan mandala, büyü kırbacı, uzak portal; Doom şimşek, enerji küresi; Deadpool katana, shuriken; Loki hançer, yeşil büyü; Venom uzayan dokunaç, simbiyot topu. Spider-Man'in çizimi değişmez, efektleri çoğalır.
6. Sözler: her durum için çok sayıda seçenek, art arda aynı söz gelmesin; boşta da ara sıra konuşsun.
7. Küçük ve Büyük boyda deneme, işlemci (%2 altı) ve bellek ölçümü, Grogu ve Spider-Man'in bozulmadığı kontrolü.

## Teknik notlar
- Çizim: `karakterler/pikselkit.py` (ilkel şekiller), `kadro.py` (karakterler, `figur()` iskeleti), `uret.py` (sahneler, yardımcılar, efektler, `BILGI` > `replik`). Tüm üretim yaklaşık 22 sn; tek karakter: `python3 karakterler/uret.py strange`.
- Hızlı duruş sayfası: `python3 karakterler/kadro.py cikti.png`. Önizlemeler: `karakterler/onizleme/<id>.png`.
- Uygulama: `overlay/karakterler.swift`. Yeni durum adı `gag-` ile başlarsa boşta rastgele oynar; menü adı `main.swift` > `etiket()`.
- Canlı deneme: `overlay/deneme/cek.sh gonder karakter:loki`, `cek.sh gonder yardimci:3`, `cek.sh gonder efekt`, `cek.sh gonder jump`, `cek.sh resim cikti.png`.
- Terminalin ekran kaydı izni yok; `cek.sh resim` uygulamanın kendi çizimini alır.
