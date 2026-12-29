# Grogu Maskot: status

Last updated: 2026-12-29. Bu dosya bugünkü durumu anlatır. Geçmiş `PROGRESS.md`'de, görevler `tasks.json`'da.

## Now
- Aktif dal: `marvel-karakterleri` (`dock-denemesi` üzerinden açıldı). Brief: `docs/briefs/marvel-karakterleri.md`, karar yetkileri 7. bölümde.
- Working: Grogu gizli Dock ile birlikte çıkıp iniyor (`e7dd8c4`); masaüstü geçişlerinde yerinde kalıyor (`1de01ad`). İkisi de `overlay/main.swift` içinde.
- Verified: commit mesajlarına göre `overlay/install.sh` ile derlendi, çalıştı ve davranışı kullanıcı elle denedi.
- Not verified: `claude-code-mascot-statusline` testleri ve `mascot-studio` derlemesi çalıştırılmadı.
- Yedi Marvel karakteri çalışıyor ve kurulu (`karakterler/`, `overlay/karakterler.swift`). 2. tur (`docs/briefs/marvel-tur2.md`) kodda bitti (2026-12-29): 6 karakter yeniden çizildi, her karakterde karaktere özel sahneler, 3-6 uzağa atış efekti (Spider-Man dahil, çizimi değişmedi) ve çok söz var. Kullanıcının canlı onayı bekleniyor.
- Karakter modülleri: `karakterler/s_<id>.py` (durumlar, yardimcilar, bilgi). Efekt modeli: poz + mermi/iz + efekt kareleri (`EfektBilgi`, `overlay/karakterler.swift`). Efekt seviyesi (pati menüsü): Kapalı/Az/Normal/Çok/Çılgın; efekt, gag, yürüyüş ve sallanma sıklığını ölçekler, Çılgın'da efektler art arda gelir. Deneme: `overlay/deneme/cek.sh gonder seviye:<ad> | efekt:<n> | goster:<durum> | boy:<Küçük|Orta|Büyük> | karakter:<id>`.

## Constraints (rules the user set)
- "Ama bu kalitede hatta daha iyi olmalı kesinlikle." (kapsam: yeni Marvel karakterleri, ölçü mevcut Grogu) (added 2026-12-29, Opus 5.6)
- "saatlik limite göre gitmen gerekiyor ... az kalınca durursun sonra otomatik devam edersin" (added 2026-12-29, Opus 5.6)
- "yüzleri falan çok şişkin", "gerçekçi olsun vücutlar falan da gerçekçi olsun", "benedict e benzesin mesela strange", "venom gerçeğe benzsib" (kapsam: Spider-Man dışındaki Marvel karakterleri) (added 2026-12-29, Opus 5.6)
- "sözlere bir sürü şey ekle araştır hareketler bir sürü olsun efekt ve hareketler falan" (added 2026-12-29, Opus 5.6)
- "ağları falan da uzağa fırlatabilsin bir sürü şey yap yani o kısımoarda her karakterde" (added 2026-12-29, Opus 5.6)

## Environment
- Gerekenler: Mac, Xcode Command Line Tools, Node.js 20+; çizimi yeniden üretmek için Python 3 + Pillow. Tam liste: `NASIL-YAPTIK.md`.
- Build (yalnız derler): `overlay/build.sh`
- Start (derler, kurar, başlatır): `overlay/install.sh`
- Stop: menü çubuğundaki pati > Çıkış, ya da `launchctl bootout gui/$(id -u)/com.huseyin.grogu-overlay`
- Kareleri yeniden üretme: `mascot-studio` içinde `npm run build && python3 scripts/export-grogu.py`
- Marvel karelerini üretme: `python3 karakterler/uret.py [id]`
- Canlı deneme: `overlay/deneme/cek.sh` (kullanımı dosyanın başında)
- Test: `overlay` için otomatik test bulunamadı, elle deneniyor. `claude-code-mascot-statusline` içinde `npm test` (vitest) tanımlı (unverified).

## Next
0. 2026-12-29: kullanici istegiyle `marvel-karakterleri` dali kullanicinin fork'una (`fork` remote, mustafacebi/grogu-maskot) pushlandi ve Huseyin'in reposuna PR acildi: https://github.com/Huseyin-creator/grogu-maskot/pull/1 (Huseyin'in onayi bekleniyor). Repo public; kullanici "bisey olmaz" dedi.
0. SPIDER-08/09/10 kullanici onayi bekliyor (Tom Holland kostumu kullanicinin fotografina gore kirmizi-siyah Far From Home yapildi, eae3743).
1. BLENDER-01: kullanici Blender 5.3.1 kurdu, tek karakterle (Spider-Man) deneme istedi. Blender arka planda Python betigiyle calistirilir (`/Applications/Blender.app/Contents/MacOS/Blender -b -P betik.py`); render sonra piksele cevrilip mevcut cizimle yan yana gosterilir.
2. Acik soru: iCloud kopyalari (`karakterler/kareler/* 2..8`, `* 2.png`) silinsin mi, proje iCloud disina tasinsin mi (kullaniciya soruldu, cevap yok). Commit'lerde kopyalari disla: `git add -A -- karakterler ':(exclude,glob)karakterler/kareler/* [0-9]' ':(exclude,glob)karakterler/kareler/* [0-9]/**' ':(exclude,glob)**/* [0-9].png'`.
1. Kullanıcı 7 karakteri canlı denesin; beğenmediklerini tek tek düzelt (TUR2-01..06, 08 ve *-01 görevleri onay bekliyor).
2. Onaydan sonra `main`'e birleştirmeyi sor (push yok).

## Open questions
1. `dock-denemesi` dalı `main`'e birleştirilecek mi?

## Failed attempts and lessons
- Blender'da CC0 govde + kodla boyanmis kostum (EEVEE toon ve Cycles gercekci, `blender/spiderman/`) -> kullanici "fena degil ama begenmedim" dedi (2026-12-29) -> kodla kostum cizmenin tavani bu; gercege yakinlik icin hazir model ya da piksel cizimde kalmak secenek.
- 7 karakterde aynı kafa kalıbı, aynı iskelet ve ortak pozlar -> Spider-Man dışındakiler şişkin ve özensiz bulundu -> karaktere özel oran, yüz ve sahneler yapılacak (TUR2)
- Terminalde Grogu (durum satırı, sonra iTerm2 yan paneli) -> beğenilmedi -> yalnızca masaüstünde kaldı. (Kaynak: `NASIL-YAPTIK.md`)
- Blender ile 3D Grogu -> piksel hâli daha sevimli bulundu -> piksele dönüldü. (Kaynak: `NASIL-YAPTIK.md`)
- İşlemci %9: `pollMouse` saniyede 10 kez Dock ayarlarını ve açık uygulamaları okuyordu -> `dockMetrics` sonucu 5 sn saklanıyor, fare en altta değilken okunmuyor -> %0,6.
- 120x110 ızgarada çizip 2 kat büyütmek -> ayrıntı kayboluyordu -> 240x220'de çizilip 2x kaydediliyor, yumuşak küçültülüyor.

## Decisions and assumptions
| Topic | Decision / assumption |
|---|---|
| Kullanım | Grogu telifli; yalnızca kişisel kullanım, repo private (`NASIL-YAPTIK.md`) |
| Kurulum yeri | Program ve kareler `~/Library/Application Support/GroguOverlay` altına kopyalanır; Masaüstü'nden çalışınca macOS dosya izni soruyor |
| Masaüstü geçişi | Belgelenmemiş CGS işlevleri kullanılıyor; macOS güncellemesiyle bozulabilir |
| Dock takibi | Dock'un konumu fare konumundan ve Dock ayarlarından tahmin ediliyor; yalnız altta duran, otomatik gizlenen Dock için |
| Yeni karakterler (kullanıcı, 2026-12-29) | Spider-Man, Iron Man, Doctor Doom, Doctor Strange, Deadpool, Loki, Venom |
| Ortak mekanikler (kullanıcı, 2026-12-29) | Canlı alt ajanlar, ekran efektleri, özel hareket, karaktere özel Türkçe konuşma balonları |
| Sıra (kullanıcı, 2026-12-29) | Önce Spider-Man tüm mekanikleriyle biter ve onaylanır, diğerleri aynı kalıpla; önce crew-brief yazılır |
| Görünme (kullanıcı, 2026-12-29) | Aynı anda tek karakter, pati menüsünden seçilir; Grogu listede kalır |
| Onay (kullanıcı, 2026-12-29) | Önce poz sayfası onayı, bitince masaüstünde canlı onay |
| Yetki (kullanıcı, 2026-12-29) | Sormadan: kod, çizim, derleme, `install.sh`, yeni dalda yerel commit. Push, silme, para harcama: sorulur |
| Limit takibi | Yüzde ve sıfırlanma saati: `~/Library/Application Support/Adalmon/ClaudeStatusLine/` içindeki en yeni `last-sent-*` dosyası |
| Çizim yöntemi | Marvel karakterleri Clawd kaplaması değil, `karakterler/pikselkit.py` içindeki eklemli iskeletle Python'da çizilir (sallanma ve baş aşağı pozlar için); kanvas ve ayak hizası Grogu ile aynı |
| Kural | `pollMouse` gibi sık çağrılan yerlerde sistem ayarı ya da uygulama listesi okunmaz, sonuç saklanır |
| Kostüm (kullanıcı, 2026-12-29) | Tom Holland kostümü = kullanıcının fotoğrafındaki kırmızı-siyah Far From Home kostümü; menüde Kostüm alt menüsü |
| Hız (kullanıcı, 2026-12-29) | Şehir sallanması yavaş ve süzülerek: "hız işini bir tık abartmışsın" |
| Onay sırası (kullanıcı, 2026-12-29) | "devam et hepsini bitir": karakterler arasında onay beklenmedi, canlı onay en sonda |
