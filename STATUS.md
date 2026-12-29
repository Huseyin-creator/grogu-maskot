# Grogu Maskot: status

Last updated: 2026-12-29. Bu dosya bugünkü durumu anlatır. Geçmiş `PROGRESS.md`'de, görevler `tasks.json`'da.

## Now
- Aktif dal: `marvel-karakterleri` (`dock-denemesi` üzerinden açıldı). Brief: `docs/briefs/marvel-karakterleri.md`, karar yetkileri 7. bölümde.
- Working: Grogu gizli Dock ile birlikte çıkıp iniyor (`e7dd8c4`); masaüstü geçişlerinde yerinde kalıyor (`1de01ad`). İkisi de `overlay/main.swift` içinde.
- Verified: commit mesajlarına göre `overlay/install.sh` ile derlendi, çalıştı ve davranışı kullanıcı elle denedi.
- Not verified: bu dosya yazılırken hiçbir derleme ya da test çalıştırılmadı. Aşağıdaki komutlar README ve betiklerden okundu.
- Spider-Man poz sayfası çizildi (`karakterler/`), kullanıcı onayı bekleniyor; onaydan önce animasyona geçilmez.

## Constraints (rules the user set)
- "Ama bu kalitede hatta daha iyi olmalı kesinlikle." (kapsam: yeni Marvel karakterleri, ölçü mevcut Grogu) (added 2026-12-29, Opus 5.6)
- "saatlik limite göre gitmen gerekiyor ... az kalınca durursun sonra otomatik devam edersin" (added 2026-12-29, Opus 5.6)

## Environment
- Gerekenler: Mac, Xcode Command Line Tools, Node.js 20+; çizimi yeniden üretmek için Python 3 + Pillow. Tam liste: `NASIL-YAPTIK.md`.
- Build (yalnız derler): `overlay/build.sh`
- Start (derler, kurar, başlatır): `overlay/install.sh`
- Stop: menü çubuğundaki pati > Çıkış, ya da `launchctl bootout gui/$(id -u)/com.huseyin.grogu-overlay`
- Kareleri yeniden üretme: `mascot-studio` içinde `npm run build && python3 scripts/export-grogu.py`
- Test: `overlay` için otomatik test bulunamadı, elle deneniyor. `claude-code-mascot-statusline` içinde `npm test` (vitest) tanımlı (unverified).

## Next
1. Spider-Man poz sayfası (`SPIDER-01`), sonra kullanıcı onayı.

## Open questions
1. `dock-denemesi` dalı `main`'e birleştirilecek mi?

## Failed attempts and lessons
- Terminalde Grogu (durum satırı, sonra iTerm2 yan paneli) -> beğenilmedi -> yalnızca masaüstünde kaldı. (Kaynak: `NASIL-YAPTIK.md`)
- Blender ile 3D Grogu -> piksel hâli daha sevimli bulundu -> piksele dönüldü. (Kaynak: `NASIL-YAPTIK.md`)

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
