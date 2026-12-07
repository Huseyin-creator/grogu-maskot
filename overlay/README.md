# GroguOverlay

Claude Code'un o anki durumuna göre animasyon oynatan, ekranın altında (Dock'un hemen üstünde) yürüyen şeffaf masaüstü maskotu. Tıklamalar maskotun altındaki pencerelere geçer. Terminalden bağımsız çalışır; durumu `claude-code-mascot-statusline` hook'larının yazdığı `~/.claude/plugins/claude-code-mascot-statusline/state/*.json` dosyalarından okur (en son güncellenen oturum esas alınır).

## Derleme

```sh
./build.sh            # -> build/GroguOverlay
```

## Başlatma ve durdurma

```sh
build/GroguOverlay &                                   # kareler: ~/Desktop/maskot/grogu/overlay-frames
build/GroguOverlay --frames /yol/overlay-frames &      # başka bir kare klasörü
build/GroguOverlay --verbose                           # durum geçişlerini stderr'e yazar

pkill -f GroguOverlay                                  # durdur
```

Menü çubuğundaki pati ikonu: Duraklat/Sürdür, Boyut (Küçük/Orta/Büyük, seçim hatırlanır), Gösteri (manifest'teki herhangi bir durumu bir kez oynatır), Gizle/Göster, Çıkış.

## Kare klasörü

```
overlay-frames/
  manifest.json   {"canvas":{"width":W,"height":H},
                   "states":{"idle":{"frames":["00.png",...],"durationsMs":[...],"loop":true}, ...},
                   "facing":"right"}          # isteğe bağlı: karakterin baktığı yön
  idle/00.png ... (şeffaf PNG)
```

Gerekli durumlar: `idle, walking, thinking, tool_running, tool_success, tool_failure, question, permission, subagent_running, done, auth_success, asleep`. Eksik olan `idle` ile oynar; `idle` yoksa uygulama hata verip çıkar. `gag-*` durumları boştayken 1–3 dakikada bir rastgele oynar.

## Girişte otomatik açılış (isteğe bağlı)

`com.huseyin.grogu-overlay.plist` bir şablondur, kendiliğinden kurulmaz. Kurmak isterseniz:

```sh
cp com.huseyin.grogu-overlay.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.huseyin.grogu-overlay.plist
# kaldırmak için:
launchctl bootout gui/$(id -u)/com.huseyin.grogu-overlay
rm ~/Library/LaunchAgents/com.huseyin.grogu-overlay.plist
```

`KeepAlive` kapalı olduğu için `pkill` ile kapatınca yeniden başlamaz. Kareler `~/Desktop` altında olduğundan macOS ilk açılışta "Masaüstü klasörüne erişim" izni isteyebilir.
