# Brief: Marvel karakterleri

Status: approved 2026-12-29

## 1. Goal and why
Masaüstü maskotuna, menüden seçilen 7 Marvel karakteri eklemek. Her karakter Claude Code'un durumunu kendi tarzında gösterir. Kişisel kullanım için, ilk karakter Spider-Man.

## 2. Non-goals
- Aynı anda birden fazla ana karakter, ses, 3D, Windows/Linux
- Repoyu ya da çizimleri herkese açık paylaşmak
- Grogu'nun mevcut çizimini ve davranışını değiştirmek
- Marvel'ın hazır görsellerini kopyalamak (çizimler sıfırdan yapılır)

## 3. Skeleton and build order
1. Spider-Man poz sayfası: duruş, yürüme, ağda sallanma, düşünme, hata, uyku -> kullanıcı onayı
2. Menüde "Karakter" seçimi ve her karaktere ayrı kare klasörü
3. Spider-Man'in tüm durum animasyonları
4. Canlı alt ajanlar: her alt ajan için ağdan sarkan bir örümcek
5. Ekran efekti: ara ara atılan, birkaç saniyede silinen ağ
6. Özel hareket: ağla sallanma, pencereye tırmanma
7. Türkçe konuşma balonları -> canlı onay
8. Aynı kalıpla diğerleri:
   - Iron Man: Vision ve zırhlar, JARVIS balonları; repulsor ışını, uçma
   - Doctor Doom: Doombot'lar; yeşil büyü, pelerinle süzülme
   - Doctor Strange: portaldan çıkan kopyalar; portal, havada bağdaş
   - Deadpool: Deadpool varyantları; parçalanıp toplanma
   - Loki: illüzyon kopyaları; kılık değiştirme
   - Venom: simbiyot damlaları; kenardan akma, kükreme

## 4. Constraints
- "Ama bu kalitede hatta daha iyi olmalı kesinlikle."
- "saatlik limite göre gitmen gerekiyor ... az kalınca durursun sonra otomatik devam edersin"

## 5. Success criteria
- 5.1 Poz sayfasını kullanıcı onayladı.
- 5.2 `overlay/build.sh` hatasız ve Spider-Man'de `overlay/README.md`'deki zorunlu 12 durumun hepsi var.
- 5.3 Menüden Grogu <-> Spider-Man geçişi çalışıyor, seçim yeniden başlatınca korunuyor.
- 5.4 3 alt ajan çalışırken 3 örümcek görünüyor, sayı 0 olunca 5 saniye içinde gidiyorlar.
- 5.5 Ağ efekti tıklamaları engellemiyor ve en geç 6 saniyede siliniyor.
- 5.6 Boştayken işlemci kullanımı %2'nin altında.
- 5.7 Kullanıcı Spider-Man'i masaüstünde deneyip onayladı. Diğer 6 karakterin her biri için de ayrı onay.

## 6. Quality bar
Kareler Grogu ile yan yana incelenir. Bozuk piksel, kayan ayak ya da titreyen kare varsa iş bitmiş sayılmaz. Her adımda Grogu'nun bozulmadığı da kontrol edilir.

## 7. Decision rights
**Decide alone and log:**
- kod, çizim, dosya düzeni, derleme, `install.sh`, yeni dalda yerel commit

**Park and ask:**
- kapsam değişikliği, beğeniye bağlı büyük çizim kararları, `main`'e birleştirme

**Never without the user:**
- push, dosya silme, para harcama, dışarıya paylaşma

## 8. Known unknowns
- Spider-Man'in kostümü: öneri klasik kırmızı-mavi, kullanıcı poz sayfasında karar verir.
- 7 karakterin toplam kaç limit penceresi süreceği.

## 9. Resources
- `mascot-studio/scripts/` (çizim), `overlay/main.swift` (uygulama), hook'ların yazdığı `activeSubagentCount`

## 10. Log
- 2026-12-29 drafted, kullanıcı onayladı
- 2026-12-29 Tek başına karar: çizim için ortak eklemli iskelet (`karakterler/pikselkit.py`), aynı kalıp diğer karakterlerde kullanılacak
- 2026-12-29 Kullanıcı: "devam et hepsini bitir". Karakterler arası onay kaldırıldı, canlı onay sona alındı
- 2026-12-29 Tek başına karar: uygun pencere yoksa Marvel karakterleri özel hareketlerini yerde yapar
- 2026-12-29 Kullanıcı geri bildirimiyle 2. tur: `marvel-tur2.md`
