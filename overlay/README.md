# GroguOverlay

Claude Code'un o anki durumuna göre animasyon oynatan şeffaf masaüstü maskotu. Ekranın altında yürür, açık pencerelerin üst kenarına zıplar, fareyle etkileşir, kısa Türkçe konuşma balonları gösterir. Durumu `claude-code-mascot-statusline` hook'larının yazdığı `~/.claude/plugins/claude-code-mascot-statusline/state/*.json` dosyalarından okur (en son güncellenen oturum esas alınır).

## Kurulum (önerilen)

Gerekenler: Mac ve Xcode Command Line Tools (`xcode-select --install`). Tam liste: [`NASIL-YAPTIK.md`](../NASIL-YAPTIK.md#gerekenler).

```sh
./install.sh
```

Derler; programı ve kareleri `~/Library/Application Support/GroguOverlay` altına kopyalar (Masaüstü klasörü macOS izni istediği için); LaunchAgent `com.huseyin.grogu-overlay`'i kurup başlatır. Mac açılınca kendiliğinden başlar. Kod ya da kareler değişince tekrar çalıştırmak yeterli.

Kaldırmak için:

```sh
launchctl bootout gui/$(id -u)/com.huseyin.grogu-overlay
rm ~/Library/LaunchAgents/com.huseyin.grogu-overlay.plist
rm -r ~/Library/Application\ Support/GroguOverlay
```

`KeepAlive` kapalı: menüden Çıkış deyince yeniden başlamaz.

## Elle derleme ve çalıştırma

```sh
./build.sh                                             # -> build/GroguOverlay
build/GroguOverlay &                                   # kareler: ~/Desktop/maskot/grogu/overlay-frames
build/GroguOverlay --frames /yol/overlay-frames &      # başka bir kare klasörü
build/GroguOverlay --verbose                           # olayları stderr'e yazar
```

## Davranış

- **Claude durumları:** düşünme, araç, başarı/hata, soru ve izin (zıplar, balon kalır), bitti, uyku (5 dk boşta).
- **Gezinme:** 8–25 sn'de bir yürür ya da başka bir yüzeye (pencere tepesi/yer) kavisli zıplar. Pencere taşınırsa birlikte kayar; kapanır, küçülür ya da örtülürse süzülerek aşağı iner. Pencere sınırları `CGWindowListCopyWindowInfo` ile okunur, ekran kaydı izni gerekmez.
- **Fare:** pencere yalnızca imleç Grogu'nun üstündeyken fareyi alır, gerisi tıklamaları geçirir.
  - üstüne gelince kulak oynatma;
  - imleç yakındaysa 8 yöne bakış (`look-*`), imleç 6 sn durursa yanına yürüme;
  - tek tıklama (0,15 sn sonra) ve çift tıklama (0,25 sn içinde) için menüden seçilen animasyon;
  - sürükle-bırak: yavaş bırakınca süzülür, hızlı savurunca yerçekimli fırlar ve kenarlardan seker.
- **Şakalar:** boştayken 1–3 dk'da bir rastgele `gag-*` (Kuvvet hikâyeleri iki kat sık).

## Menü (menü çubuğundaki pati)

Duraklat, Boyut (Küçük/Orta/Büyük), Gösteri (tüm durumlar, Türkçe ve gruplu), Tıklama (tek/çift tıklama animasyonu, varsayılana dön), Pencerelere zıplasın, Konuşma balonları, Gizle, Çıkış. Seçimler `UserDefaults`'ta saklanır.

## Kare klasörü

```
overlay-frames/
  manifest.json   {"canvas":{"width":W,"height":H},
                   "states":{"idle":{"frames":["00.png",...],"durationsMs":[...],"loop":true}, ...},
                   "facing":"right", "smooth":false}   # isteğe bağlı
  idle/00.png ... (şeffaf PNG)
```

Gerekli durumlar: `idle, walking, thinking, tool_running, tool_success, tool_failure, question, permission, subagent_running, done, auth_success, asleep`. Etkileşim için: `react-ears, react-happy, react-held, jump, look-r/ur/u/ul/l/dl/d/dr`. Eksik olan `idle` ile oynar; `idle` yoksa uygulama hata verip çıkar. Kanvasta ayak tabanı alttan 24/220 yukarıda varsayılır.

## Deneme kancası

Başka bir süreçten `DistributedNotificationCenter` ile `com.huseyin.grogu.play` bildirimi gönderilebilir; `object` bir durum adı ya da `jump`, `click`, `float`, `fling` olabilir.
