# Claude Code'a piksel Grogu: terminalde ve masaüstünde

İki yerde yaşayan bir piksel Grogu:

1. **Terminalde:** Claude Code'un durum satırında küçük bir Grogu. Claude ne yapıyorsa ona göre hareket ediyor: düşünüyor, araç çalıştırıyor, hata alıyor, izin bekliyor, bitiriyor.
2. **Masaüstünde (PC):** Terminalden bağımsız, ekranın köşesinde gezinen şeffaf bir pencere. Burada 65 animasyonun hepsi var. Boşta kalınca yürüyor, ara sıra şaka yapıyor, 5 dakika sonra uyuyor.

> Grogu telifli bir karakter. Her şey yalnızca kişisel kullanım için, repo private.

---

## Kullanılan parçalar

| Parça | Ne için |
|---|---|
| [TeXmeijin/claude-code-mascot-statusline](https://github.com/TeXmeijin/claude-code-mascot-statusline) (MIT) | Terminaldeki maskotu çiziyor. Her terminalde çalışır, kendi "pack"ini yükleyebilirsin. |
| [Harriszed/mascot-studio](https://github.com/Harriszed/mascot-studio) | 62 hazır animasyon. Grogu bunların üstüne "kostüm" olarak giydirildi. |
| Kendi Swift uygulamamız `GroguOverlay` | Masaüstündeki Grogu |

---

## 1. Terminaldeki Grogu

```bash
git clone https://github.com/TeXmeijin/claude-code-mascot-statusline
cd claude-code-mascot-statusline
npm install --omit=dev --ignore-scripts
```

**Grogu pack'i:** `~/.claude/plugins/claude-code-mascot-statusline/packs/grogu/pack.json` dosyası. 16×16 boyutunda, bir renk paleti ve bir piksel ızgarası içeriyor. Aynı klasördeki `config.json`'a `"pack": "grogu"` yazılıyor.

Claude'a üç farklı tasarım çizdirdim (A, B, C) ve yan yana görüntülerini aldım. Kafası küçük, kulakları sarkık, cübbeli olan A'yı seçtim.

**`~/.claude/settings.json`:**

```json
"statusLine": {
  "type": "command",
  "command": "node /YOL/claude-code-mascot-statusline/dist/cli/render-status-line.js",
  "refreshInterval": 2
}
```

`refreshInterval: 2` Grogu'nun oynaması için gerekli. Durum satırında başka pahalı bir şey çalıştırıyorsan (örneğin Starship) onu önbelleğe al, yoksa pil gider.

**Hook'lar:** Grogu'nun Claude'un durumunu bilmesi için `hooks` altında şu olayların her birine aynı komut eklenir: SessionStart, UserPromptSubmit, PreToolUse, PermissionRequest, PostToolUse, PostToolUseFailure, Notification, SubagentStart, SubagentStop, Stop, SessionEnd.

```json
{ "type": "command", "command": "node \"/YOL/claude-code-mascot-statusline/dist/cli/hook-state-writer.js\"" }
```

Hook'lar durumu `~/.claude/plugins/claude-code-mascot-statusline/state/` klasörüne yazıyor. Terminaldeki ve masaüstündeki Grogu bu klasörü okuyor.

---

## 2. Grogu animasyonları (mascot-studio)

- Çizim koduna küçük bir kanca eklendi (`setActorFill`). Böylece Clawd'ın iskeleti ve zamanlamaları aynen kalıyor, üstüne Grogu çiziliyor: yeşil kafa, uzun sarkık kulaklar, gri-bej cübbe, büyük kara gözler.
- `scripts/build-grogu.mjs`: 62 animasyonun Grogu sürümlerini SVG olarak üretiyor.
- `scripts/export-grogu.py`: SVG'leri masaüstü uygulaması için PNG karelere ve `manifest.json`'a çeviriyor.
- Grogu'ya özel üç yeni animasyon (`scripts/grogu-gag-stories.mjs`):
  - **Kuvvet:** Taşı havaya kaldırıyor, zorlanıp terliyor, indirip gururlanıyor.
  - **Çorba:** Kahve molası yerine kâseden çorba içiyor.
  - **Kurabiye:** Mavi makaronu üç ısırıkta yiyor.
- Hepsini tarayıcıda görmek için `public/mascot/grogu.html`.

```bash
npm run build && python3 scripts/export-grogu.py
```

---

## 3. Masaüstündeki Grogu (Swift / AppKit)

Tek dosya: `overlay/main.swift`. `build.sh` ile derleniyor.

- Şeffaf ve kenarsız bir pencere. Tıklamalar içinden geçiyor, her masaüstünde görünüyor.
- Yarım saniyede bir hook'ların yazdığı durum dosyasına bakıyor ve uygun animasyonu oynatıyor.
- Boştayken 10–30 saniyede bir yürüyor, 1–3 dakikada bir rastgele bir şaka animasyonu oynatıyor, 5 dakika sonra uyuyor. Claude soru sorarken ya da izin beklerken zıplıyor.
- Menü çubuğunda bir pati ikonu var. Seçenekler: Duraklat, Boyut, Gösteri (tüm animasyonlar Türkçe adlarla ve gruplu), Gizle, Çıkış.
- İşlemci kullanımı yaklaşık %0, bellek kullanımı yaklaşık 70 MB.

```bash
cd overlay && ./build.sh && ./build/GroguOverlay &
```

---

## Claude'a nasıl istedim

1. *"bu maskotu kendimiz değiştirebilir miyiz, groguyu piksel şeklinde yapabilir miyiz ama tüm animasyonları yapması lazım"*
2. *"önce mascot-studio'yu kullan, beğenmezsem blenderdan yaparsın"*
3. *"hem terminalde hem terminalden bağımsız olsun"*
4. *"mascot-studio'daki animasyonların hepsini kullanacağız değil mi"*
5. *"terminaldekinin kafası çok büyük, başka bir tane çiz. masaüstündekinin elleri çok yukarıda. groguya özel animasyonlar yap: force kullanma, kahve yerine çorba, kurabiye yeme"* (referans görseller de attım)
6. *"menüdeki gösteri adlarını türkçeleştir"*

**İpuçları:** Beğenmediğin şeyi somut söyle ("kafa büyük", "eller yukarıda") ve referans görsel at. Birkaç farklı tasarım iste, yan yana görüntü aldırıp seç.
