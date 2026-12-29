# Grogu Maskot: progress

Task status lives in tasks.json. This file is a dated log only, newest first.

## Log

2026-12-29 (Opus 5.5): Tom Holland kostumu (spiderman-holland, menude Kostum) ve uc tikla sehir sallanmasi (ust bantta ag ata ata karsiya, yavas ve suzulerek, bir salinimda takla; Cok/Cilgin seviyede kendiliginden de). Menude 'Sehirde sallan'. iCloud cakisma kopyalari bulundu, commit disi.

2026-12-29 (Opus 5.5): Spider-Man yenilendi (atletik oran, kucuk kafa, kalin cerceveli film gozleri, mavi yan paneller ve kollar, kucuk gogus orumcegi) ve uc yeni hareket eklendi: ipte sarkma (ekran tepesinden), ag koprusu (iki nokta arasi, altinda asili gecis), sallanirken takla. Cek.sh: sarkma, kopru, takla, salla komutlari.

2026-12-29 (Opus 5.5): Efekt seviyesi menüsü eklendi (Kapalı, Az, Normal, Çok, Çılgın). Ölçüm: Spider-Man'de Normal dakikada 1, Çılgın dakikada 8 efekt (`toplamEfekt` sayacı, grogu-durum.txt). Normal eski davranışla aynı.

2026-12-29 (Opus 5.5): Marvel 2. tur kodda bitti. Strange, Venom, Iron Man, Loki, Doom, Deadpool yeniden çizildi; karakter başına özel sahneler ve 3-6 uzağa atış efekti, Spider-Man'e çizimi değişmeden 4 ağ efekti eklendi; söz listeleri genişledi ve boşta sohbet geldi. Küçük/Büyük boyda tam figür kontrol edildi; CPU %0,4-0,8 ama Claude çalışırken ölçüldü (boşta ölçülmedi). Efekt atış pozunun boştayken oynaması denenmedi. `cek.sh` için `boy:` komutu eklendi. Kullanıcının canlı onayı bekleniyor.
- 2026-12-29: Kullanıcı 7 karakteri denedi; Spider-Man dışındakilerin yüz, vücut, efekt ve sözlerini yetersiz buldu. 2. tur planı `docs/briefs/marvel-tur2.md` içine yazıldı, deneme araçları `overlay/deneme/` altına alındı. Açık: TUR2-01'den başlanacak.
- 2026-12-29: 7 Marvel karakteri eklendi: çizim, alt ajan yardımcıları, ekran efektleri, özel hareketler, Türkçe replikler. Dock takibindeki işlemci sorunu giderildi (%9,2 -> %0,6). Kanıt: kurulu uygulamada denendi, `karakterler/onizleme/`. Açık: kullanıcının canlı onayı.
- 2026-12-29: Oturum devir dosyaları kuruldu (`STATUS.md`, `tasks.json`, `PROGRESS.md`, `CLAUDE.md`). Kanıt: dosyalar repo kökünde. Açık: `tasks.json` içindeki örnek görev gerçek bir görevle değiştirilecek.
