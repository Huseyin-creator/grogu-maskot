# Claude Code'a piksel Grogu: Mac masaüstünde

Ekranda gezinen şeffaf bir piksel Grogu. Claude Code ne yapıyorsa ona göre hareket ediyor: düşünüyor, araç çalıştırıyor, hata alıyor, izin bekliyor, bitiriyor. Boşta kalınca dolaşıyor, pencerelerin üstüne zıplıyor, Force ile oynuyor, 5 dakika sonra uyuyor.

> Grogu telifli bir karakter. Her şey yalnızca kişisel kullanım için, repo private.

---

## Gerekenler

- **Mac** (Windows ve Linux'ta çalışmaz)
- **Xcode Command Line Tools** (uygulamayı derlemek için): `xcode-select --install`
- **Claude Code** (maskotun tepki verdiği program)
- **Node.js** 20 ya da üstü
- **Python** 3 ve **Pillow** (yalnız çizimi değiştirip kareleri yeniden üretmek için). Repo klasöründe:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install Pillow
```

Hazır Grogu'yu olduğu gibi kurmak için Python gerekmez, `overlay/install.sh` yeterli.

---

## Kullanılan parçalar

| Parça | Ne için |
|---|---|
| [TeXmeijin/claude-code-mascot-statusline](https://github.com/TeXmeijin/claude-code-mascot-statusline) (MIT) | Yalnız hook'ları kullanılıyor: Claude'un durumunu bir dosyaya yazıyorlar. |
| [Harriszed/mascot-studio](https://github.com/Harriszed/mascot-studio) | 62 hazır animasyon. Grogu bunların üstüne "kostüm" olarak giydirildi, üstüne Grogu'ya özel animasyonlar eklendi. |
| Kendi Swift uygulamamız `GroguOverlay` | Masaüstündeki Grogu |

---

## 1. Claude'un durumunu yazan hook'lar

```bash
git clone https://github.com/TeXmeijin/claude-code-mascot-statusline
cd claude-code-mascot-statusline
npm install --omit=dev --ignore-scripts
```

`~/.claude/settings.json` içinde `hooks` altında şu olayların her birine aynı komut eklenir: SessionStart, UserPromptSubmit, PreToolUse, PermissionRequest, PostToolUse, PostToolUseFailure, Notification, SubagentStart, SubagentStop, Stop, SessionEnd.

```json
{ "type": "command", "command": "node \"/YOL/claude-code-mascot-statusline/dist/cli/hook-state-writer.js\"" }
```

Hook'lar durumu `~/.claude/plugins/claude-code-mascot-statusline/state/` klasörüne yazıyor, masaüstündeki Grogu bu klasörü okuyor.

---

## 2. Grogu çizimi ve animasyonları (mascot-studio)

- `scripts/grogu-pixel-art.mjs`: Grogu'nun görünüşü. Kubbe gibi yüksek kafa, büyük koyu kahve gözler (parlamalı), uzun sivri kulaklar (içi pembe), kalın katlı yaka, dikişli cübbe, üç parmaklı eller. Hazır animasyonların iskeleti ve zamanlaması aynen kalıyor, üstüne Grogu çiziliyor.
- `scripts/grogu-gag-stories.mjs`: Grogu'ya özel animasyonlar:
  - **Kuvvet ile taş çekme (uzun):** Uzaktaki taşı avucunu açıp kendine çekiyor, taş önünde havada asılı kalıyor.
  - **Kuvvet ile kurabiye:** Kurabiyeyi havaya atıyor, Force ile yakalayıp ağzına süzüyor.
  - **Kuvvet, çorba, kurabiye:** Taş kaldırma, kâseden çorba içme, kurabiye yeme.
  - **Etkileşim:** Kulak oynatma, sevinç zıplaması, havada asılı kalma, zıplama ve imleci izleyen 8 bakış yönü.
- Derleme (SVG → PNG kareler + `manifest.json`):

```bash
npm run build && python3 scripts/export-grogu.py
```

Hepsini tarayıcıda görmek için `public/mascot/grogu.html`.

---

## 3. Masaüstündeki Grogu (Swift / AppKit)

Tek dosya: `overlay/main.swift`.

**Kurulum** (derler, Mac açılınca kendiliğinden başlar):

```bash
cd overlay && ./install.sh
```

Program ve kareler `~/Library/Application Support/GroguOverlay` klasörüne kopyalanıyor, çünkü Masaüstü'nden çalışınca macOS dosya izni soruyor. Çizimi değiştirince `install.sh`'ı tekrar çalıştırmak yeterli.

**Ne yapıyor:**
- Claude'un durumuna göre animasyon oynatıyor. Soru sorarken ve izin beklerken zıplıyor.
- **Konuşma balonu:** "Bitti!", "Sana bir soru var!", "İzin lazım!", "Hay aksi…" gibi kısa Türkçe mesajlar.
- **Serbest gezinme:** Ekranın altında yürüyor, açık pencerelerin üst kenarına zıplıyor. Pencereyi taşırsan onunla gidiyor, kapatırsan süzülerek aşağı iniyor.
- **Fare:**
  - üstüne gelince kulaklarını oynatıyor;
  - yakındaysan gözleriyle imleci izliyor, imleç uzun süre durursa yanına yürüyor;
  - tıklayınca sevinç zıplaması, çift tıklayınca kurabiye (ikisi de menüden değiştirilebilir);
  - sürükleyip bırakınca süzülerek iniyor, hızlıca savurursan fırlıyor ve kenarlardan sekiyor.
- Boştayken ara sıra rastgele bir şaka animasyonu, 5 dakika sonra uyku.

**Menü çubuğundaki pati ikonu:** Duraklat, Boyut, Gösteri (tüm animasyonlar Türkçe ve gruplu), Tıklama (tek ve çift tıklamada hangi animasyon oynasın), Pencerelere zıplasın, Konuşma balonları, Gizle, Çıkış.

İşlemci kullanımı boştayken yaklaşık %0,5, bellek kullanımı yaklaşık 50 MB.

---

## Denenip vazgeçilenler

- **Terminalde Grogu:** Durum satırında 16×16 bir Grogu yaptık, sonra iTerm2'de yan panel denedik. Beğenilmedi, Grogu yalnızca masaüstünde kaldı.
- **3D Grogu:** Blender'da 3D modelden tüm animasyonları render aldık. Piksel hali daha sevimli bulundu, piksele döndük.

---

## Claude'a nasıl istedim

1. *"bu maskotu kendimiz değiştirebilir miyiz, groguyu piksel şeklinde yapabilir miyiz ama tüm animasyonları yapması lazım"*
2. *"groguya özel animasyonlar yap: force kullanma, kahve yerine çorba, kurabiye yeme"* (referans görseller de attım)
3. *"menüdeki gösteri adlarını türkçeleştir"*
4. *"fareyle etkileşim de olsun. daha serbest gezinebilsin. konuşma balonu da mantıklı. pc açılınca açılsın. çizimi daha gerçek groguya yaklaştır"*
5. *"force'u böyle kullansın: uzakta yerde bir taş olsun, eliyle kendine çeksin, taş havada asılı kalsın; başka animasyonda kurabiyeyi havaya atıp force ile ağzına atsın"* (referans görsel attım)
6. *"sürükleyip bırakınca direkt düşmesin, süzülsün"*, *"pencere kapatınca da süzülsün"*
7. *"tıklayınca hangi animasyon oynayacağını kendimiz ayarlayabilelim"*

**İpuçları:** Beğenmediğin şeyi somut söyle ("kafa büyük", "direkt düşüyor") ve referans görsel at. Beğenmezsen eskisine dönülebilsin diye yedek aldır.
