import AppKit
import QuartzCore

// Marvel karakterleri: secim, repliklar, alt ajan yardimcilari, ekran efektleri ve ozel hareketler.
// Hepsi kare klasorundeki manifest.json > "karakter" alanindan okunur; Grogu'da bu alan yoktur ve
// buradaki hicbir sey calismaz.

struct KarakterBilgi: Decodable {
    let id: String
    let ad: String
    /// Kostum: ayni karakterin baska gorunumu ise ana karakterin kimligi (ana karakterde kendi kimligi).
    let kostumu: String?
    let kostumAdi: String?
    /// Sehir sallanmasi pozunda agi tutan el [soldan x, ustten y] (kanvas orani).
    let sallanEl: [Double]?
    /// sallanma | ucus | suzulme | portal | isinlanma | takla | sicrama
    let hareket: String
    /// sarkan | ucan | yerde
    let yardimci: String
    let yardimciSayisi: Int
    /// Iz (ag, isin) rengi, "#RRGGBB".
    let iz: String
    let tirmanir: Bool
    let basUstu: Double
    let oykuAdi: String
    let gucAdi: String
    let etiketYardimci: String
    let replik: [String: [String]]
    /// Asagidakiler 2. turda eklendi; eski kare klasorlerinde yoktur, o yuzden hepsi istege bagli.
    let etiketler: [String: String]?
    let efektler: [EfektBilgi]?
    /// Isinlanmada kullanilan efekt durumu (yoksa "efekt").
    let isinlanma: String?
}

/// Bir ekran efekti: istege bagli atis pozu, elden hedefe ucan mermi ve/veya iz, hedefte carpma kareleri.
struct EfektBilgi: Decodable {
    /// Carpma kareleri (durum adi). Bos ise yalniz iz/mermi.
    let ad: String?
    let mermi: String?
    let iz: IzBilgi?
    /// uzak (varsayilan) | kose | yakin | yukari
    let hedef: String?
    /// pt/sn
    let hiz: Double?
    /// carpma karelerinin yuksekligi, karakter boyunun kati (varsayilan 2)
    let boy: Double?
    let mermiBoy: Double?
    /// Mermi yola gore donsun mu (fuze, hancer).
    let yonlu: Bool?
    /// Yolun yukari kavisi, karakter boyunun kati.
    let yay: Double?
    let poz: String?
    /// Pozun basindan atisa kadar saniye.
    let birakma: Double?
    /// Atis anindaki el: kanvasin [soldan, ustten] orani, karakter saga bakarken.
    let el: [Double]?
    let sure: Double?
    let replik: [String]?
}

struct IzBilgi: Decodable {
    let renk: String
    let ic: String?
    let kalin: Double?
    /// duz | zikzak | dalga
    let tur: String?
    let parilti: Bool?
    /// Iz ekranda kac saniye kalir.
    let kalis: Double?
}

func readManifest(_ dir: URL) -> Manifest? {
    guard let data = try? Data(contentsOf: dir.appendingPathComponent("manifest.json")),
          let m = try? JSONDecoder().decode(Manifest.self, from: data),
          m.canvas.width > 0, m.canvas.height > 0, m.states["idle"] != nil else { return nil }
    return m
}

func hexColor(_ hex: String) -> CGColor {
    let v = UInt32(hex.dropFirst(), radix: 16) ?? 0xFFFFFF
    return CGColor(red: CGFloat(v >> 16 & 255) / 255, green: CGFloat(v >> 8 & 255) / 255, blue: CGFloat(v & 255) / 255, alpha: 1)
}

/// Bir alt ajani temsil eden kucuk karakter.
final class Yardimci {
    let layer = CALayer()
    let ip = CAShapeLayer()
    let yuva: Int
    init(yuva: Int) { self.yuva = yuva }
}

let enFazlaYardimci = 6

extension Controller {
    var karakter: KarakterBilgi? { manifest.karakter }

    // MARK: Karakter secimi

    /// Kurulu karakterler (id, ad); klasor adina gore degil sabit siraya gore.
    func karakterListesi() -> [(id: String, ad: String)] {
        let sira = ["spiderman", "ironman", "doom", "strange", "deadpool", "loki", "venom"]
        let hepsi = (try? FileManager.default.contentsOfDirectory(atPath: karakterDir.path)) ?? []
        // Kostumler ayri satir olmaz; Kostum alt menusunde secilir.
        return hepsi.compactMap { id in readManifest(karakterDir.appendingPathComponent(id))?.karakter.flatMap { ($0.kostumu ?? id) == id ? (id, $0.ad) : nil } }
            .sorted { (sira.firstIndex(of: $0.id) ?? 99, $0.id) < (sira.firstIndex(of: $1.id) ?? 99, $1.id) }
    }

    func karakterMenusu() -> NSMenuItem {
        let m = NSMenu()
        let secili = karakter?.kostumu ?? karakter?.id ?? "grogu"
        for (id, ad) in [("grogu", "Grogu")] + karakterler {
            let it = item(ad, #selector(karakterSecildi(_:)))
            it.representedObject = id
            it.state = id == secili ? .on : .off
            m.addItem(it)
        }
        let ust = NSMenuItem(title: "Karakter: \(karakter?.ad ?? "Grogu")", action: nil, keyEquivalent: "")
        ust.submenu = m
        return ust
    }

    @objc func karakterSecildi(_ sender: NSMenuItem) {
        guard let id = sender.representedObject as? String else { return }
        // Son secilen kostumu hatirla.
        karakterDegistir(UserDefaults.standard.string(forKey: "kostum.\(id)") ?? id)
    }

    /// Secili karakterin kostumleri (en az iki varsa menude gorunur).
    func kostumMenusu() -> NSMenuItem? {
        guard let k = karakter, let ana = k.kostumu else { return nil }
        let hepsi = ((try? FileManager.default.contentsOfDirectory(atPath: karakterDir.path)) ?? []).sorted()
        let liste = hepsi.compactMap { id in readManifest(karakterDir.appendingPathComponent(id))?.karakter.flatMap { $0.kostumu == ana ? (id, $0.kostumAdi ?? $0.ad) : nil } }
            .sorted { ($0.0 == ana ? 0 : 1, $0.0) < ($1.0 == ana ? 0 : 1, $1.0) }
        guard liste.count > 1 else { return nil }
        let m = NSMenu()
        for (id, ad) in liste {
            let it = item(ad, #selector(kostumSecildi(_:)))
            it.representedObject = id
            it.state = id == k.id ? .on : .off
            m.addItem(it)
        }
        let ust = NSMenuItem(title: "Kostüm: \(k.kostumAdi ?? k.ad)", action: nil, keyEquivalent: "")
        ust.submenu = m
        return ust
    }

    @objc func kostumSecildi(_ sender: NSMenuItem) {
        guard let id = sender.representedObject as? String, let ana = karakter?.kostumu else { return }
        UserDefaults.standard.set(id, forKey: "kostum.\(ana)")
        karakterDegistir(id)
    }

    func karakterDegistir(_ id: String) {
        let dir = id == "grogu" ? groguDir : karakterDir.appendingPathComponent(id)
        guard id != (karakter?.id ?? "grogu"), let yeni = readManifest(dir) else { return }
        UserDefaults.standard.set(id, forKey: "karakter")
        yardimcilariKaldir()
        efektleriKaldir()
        freeze()
        manifest = yeni
        framesDir = dir
        kareAyari()
        reloadCore()
        lookName = nil
        completedOneShot = nil
        manualShow = nil
        yardimciKareleri.removeAll()
        efektKareleri.removeAll()
        sonReplik.removeAll()
        CATransaction.begin(); CATransaction.setDisableActions(true)
        walker.bounds = CGRect(x: 0, y: 0, width: spriteWidth, height: sizePt)
        sprite.setAffineTransform(.identity)
        sprite.frame = walker.bounds
        sprite.contents = core["idle"]?.frames.first
        CATransaction.commit()
        if surface.id == 0 { walker.position = CGPoint(x: clampX(walker.position.x), y: standingY(surface)) }
        sonrakiEfekt = Date().addingTimeInterval(.random(in: 20...60))
        if !paused, !hidden { resume() }
        if let r = replik("auth_success") { say(r, for: 2.5) }
        log("karakter: \(id)")
    }

    /// Yeni karede olcekleme bicimi: buyuk (2x) kaynak yumusak kucultulur, Orta boyda piksel piksel oturur.
    func kareAyari() {
        artFacesRight = (manifest.facing ?? "right").lowercased() != "left"
        smoothScaling = manifest.smooth ?? false
        sprite.magnificationFilter = smoothScaling ? .linear : .nearest
        sprite.minificationFilter = smoothScaling ? .trilinear : .nearest
    }

    /// Ayni anahtarda ayni soz art arda gelmez.
    func replik(_ anahtar: String) -> String? {
        guard let liste = karakter?.replik[anahtar], !liste.isEmpty else { return nil }
        let secim = (liste.count > 1 ? liste.filter { $0 != sonReplik[anahtar] } : liste).randomElement()
        sonReplik[anahtar] = secim
        return secim
    }

    // MARK: Ortak kare oynatici

    func kareler(_ ad: String, yukseklik: CGFloat) -> Animation? {
        guard let spec = manifest.states[ad] else { return nil }
        let px = Int((yukseklik * (NSScreen.screens.first?.backingScaleFactor ?? 2)).rounded())
        return loadAnimation(name: ad, spec: spec, dir: framesDir, targetHeightPx: px)
    }

    func kareOynat(_ layer: CALayer, _ a: Animation, once: Bool, faz: Double = 0) {
        layer.contents = once ? a.frames.last : a.frames.first
        guard a.frames.count > 1 else { return }
        let k = CAKeyframeAnimation(keyPath: "contents")
        k.values = a.frames
        var t = 0.0
        var times: [NSNumber] = [0]
        for d in a.durations { t += d; times.append(NSNumber(value: min(1, t / a.total))) }
        k.keyTimes = times
        k.calculationMode = .discrete
        k.duration = a.total
        k.timeOffset = faz * a.total
        k.repeatCount = once ? 1 : .infinity
        layer.add(k, forKey: "frames")
    }

    var sessizEylem: [String: CAAction] {
        ["position": NSNull(), "bounds": NSNull(), "contents": NSNull(), "transform": NSNull(), "opacity": NSNull(), "path": NSNull(),
         "strokeEnd": NSNull(), "hidden": NSNull(), "sublayers": NSNull(), "onOrderIn": NSNull(), "onOrderOut": NSNull()]
    }

    // MARK: Alt ajan yardimcilari

    /// Her tick'te cagrilir: calisan alt ajan sayisi kadar yardimci ekranda durur.
    func yardimcilariGuncelle(_ sayi: Int) {
        guard let k = karakter, k.yardimciSayisi > 0 else { return }
        let hedef = min(enFazlaYardimci, max(0, sayi))
        while yardimcilar.count > hedef { yardimciGitsin(yardimcilar.removeLast(), k) }
        while yardimcilar.count < hedef {
            guard let y = yardimciGelsin(yuva: yardimcilar.count, k) else { return }
            yardimcilar.append(y)
        }
        for y in yardimcilar { yardimciTasi(y, k, ilk: false) }
    }

    var yardimciBoyu: CGFloat { (sizePt * 0.5).rounded() }

    func yardimciYeri(_ yuva: Int, _ k: KarakterBilgi) -> CGPoint {
        let p = walker.presentation()?.position ?? walker.position
        let yan: CGFloat = yuva % 2 == 0 ? 1 : -1, sira = CGFloat(yuva / 2)
        let W = window.frame.width, kenar = yardimciBoyu * 0.6
        var x = p.x + yan * sizePt * (0.62 + 0.46 * sira)
        // Kenarda yer yoksa karakterin obur yanina, daha uzaga gecer.
        if x < kenar || x > W - kenar { x = p.x - yan * sizePt * (0.85 + 0.46 * (sira + 1)) }
        x = min(max(x, kenar), W - kenar)
        var y = p.y
        switch k.yardimci {
        case "sarkan": y += sizePt * (0.42 + 0.24 * CGFloat((yuva * 2) % 5) / 2)
        case "ucan": y += sizePt * (0.34 + 0.2 * CGFloat(yuva % 3))
        default:
            if surface.id != 0 { x = min(max(x, surface.minX), surface.maxX) }
            y = surface.y - (yardimciBoyu * feetFraction).rounded()
        }
        return CGPoint(x: x.rounded(), y: min(y, window.frame.height - yardimciBoyu).rounded())
    }

    func yardimciGelsin(yuva: Int, _ k: KarakterBilgi) -> Yardimci? {
        let ad = "yardimci-\(yuva % k.yardimciSayisi + 1)"
        guard let a = yardimciKareleri[ad] ?? kareler(ad, yukseklik: yardimciBoyu), let root = window.contentView?.layer else { return nil }
        yardimciKareleri[ad] = a
        let y = Yardimci(yuva: yuva)
        let yer = yardimciYeri(yuva, k)
        CATransaction.begin(); CATransaction.setDisableActions(true)
        y.layer.actions = sessizEylem
        y.layer.anchorPoint = CGPoint(x: 0.5, y: 0)
        y.layer.bounds = CGRect(x: 0, y: 0, width: yardimciBoyu * CGFloat(manifest.canvas.width) / CGFloat(manifest.canvas.height), height: yardimciBoyu)
        y.layer.contentsGravity = .resize
        kareOynat(y.layer, a, once: false, faz: Double(yuva) * 0.37 - Double(Int(Double(yuva) * 0.37)))
        if k.yardimci == "sarkan" {
            // Ip yardimcinin cocugu: onunla birlikte hareket eder, ekranin ustune kadar uzanir.
            y.ip.actions = sessizEylem
            y.ip.strokeColor = hexColor(k.iz)
            y.ip.lineWidth = 1
            y.ip.shadowOpacity = 0.45; y.ip.shadowRadius = 0.6; y.ip.shadowOffset = .zero
            let path = CGMutablePath()
            let ust = CGPoint(x: y.layer.bounds.midX, y: yardimciBoyu * 0.6)
            path.move(to: ust)
            path.addLine(to: CGPoint(x: ust.x, y: window.frame.height + yardimciBoyu))
            y.ip.path = path
            y.layer.insertSublayer(y.ip, at: 0)
        }
        root.insertSublayer(y.layer, below: walker)
        y.layer.position = yer
        if !reduceMotion {
            let giris = CAAnimationGroup()
            let sol = CABasicAnimation(keyPath: "opacity"); sol.fromValue = 0; sol.toValue = 1
            let yol = CABasicAnimation(keyPath: "position")
            let ustten = k.yardimci != "yerde"
            yol.fromValue = ustten ? CGPoint(x: yer.x, y: window.frame.height + 10) : CGPoint(x: walker.position.x, y: yer.y)
            yol.toValue = yer
            sol.duration = 0.25
            giris.animations = [sol, yol]
            giris.duration = ustten ? 0.9 : 0.45
            yol.duration = giris.duration
            giris.timingFunction = CAMediaTimingFunction(controlPoints: 0.2, 0.9, 0.3, 1)
            y.layer.add(giris, forKey: "yol")
        }
        CATransaction.commit()
        return y
    }

    func yardimciTasi(_ y: Yardimci, _ k: KarakterBilgi, ilk: Bool) {
        let yer = yardimciYeri(y.yuva, k), eski = y.layer.position
        guard hypot(yer.x - eski.x, yer.y - eski.y) > 3 else { return }
        let simdi = y.layer.presentation()?.position ?? eski
        CATransaction.begin(); CATransaction.setDisableActions(true)
        y.layer.position = yer
        let a = CABasicAnimation(keyPath: "position")
        a.fromValue = simdi
        a.toValue = yer
        a.duration = reduceMotion ? 0.01 : 0.7
        a.timingFunction = CAMediaTimingFunction(name: .easeOut)
        y.layer.add(a, forKey: "yol")
        CATransaction.commit()
    }

    func yardimciGitsin(_ y: Yardimci, _ k: KarakterBilgi) {
        let simdi = y.layer.presentation()?.position ?? y.layer.position
        let son = k.yardimci == "yerde" ? simdi : CGPoint(x: simdi.x, y: window.frame.height + 10)
        let sure = reduceMotion ? 0.05 : k.yardimci == "yerde" ? 0.4 : 0.9
        CATransaction.begin(); CATransaction.setDisableActions(true)
        CATransaction.setCompletionBlock { y.layer.removeFromSuperlayer() }
        y.layer.position = son
        y.layer.opacity = 0
        let yol = CABasicAnimation(keyPath: "position"); yol.fromValue = simdi; yol.toValue = son
        let sol = CAKeyframeAnimation(keyPath: "opacity"); sol.values = [1, 1, 0]; sol.keyTimes = [0, 0.6, 1]
        for a in [yol, sol] as [CAAnimation] { a.duration = sure; a.timingFunction = CAMediaTimingFunction(name: .easeIn) }
        y.layer.add(yol, forKey: "yol")
        y.layer.add(sol, forKey: "solma")
        CATransaction.commit()
    }

    func yardimcilariKaldir() {
        for y in yardimcilar { y.layer.removeFromSuperlayer() }
        yardimcilar.removeAll()
    }

    // MARK: Ekran efektleri

    @objc func efektSeviyeSec(_ sender: NSMenuItem) { efektSeviyeAyarla(sender.tag) }

    func efektSeviyeAyarla(_ i: Int) {
        efektSeviye = min(max(i, 0), 4)
        UserDefaults.standard.set(efektSeviye, forKey: "efektSeviye")
        UserDefaults.standard.set(efektlerAcik, forKey: "efektler")
        if !efektlerAcik { efektleriKaldir(); return }
        // Yeni seviye hemen hissedilsin: bekleyen süreleri yeni çarpana göre kısalt.
        let now = Date()
        sonrakiEfekt = min(sonrakiEfekt, now.addingTimeInterval(.random(in: 4...12) * sıklık * 3))
        nextGagAt = min(nextGagAt, now.addingTimeInterval(.random(in: 60...180) * sıklık))
        nextWalkAt = min(nextWalkAt, now.addingTimeInterval(.random(in: 10...30) * max(sıklık, 0.4)))
        sonrakiSohbet = min(sonrakiSohbet, now.addingTimeInterval(.random(in: 150...360) * max(sıklık, 0.3)))
        log("efekt seviyesi: \(efektSeviyeleri[efektSeviye])")
    }

    @objc func efektSimdi() { efektOynat() }

    /// Bosta ya da Claude calisirken ara ara efekt; bosta ara ara konusma.
    func efektZamaniMi(_ now: Date) {
        guard karakter != nil, !paused, !hidden else { return }
        if now >= sonrakiSohbet {
            sonrakiSohbet = now.addingTimeInterval(.random(in: 150...360) * max(sıklık, 0.3))
            if claudeState == "idle", current?.kind == .idle, current?.name != "asleep", let r = replik("bosta") { say(r, for: 3) }
        }
        guard efektlerAcik, !reduceMotion, now >= sonrakiEfekt else { return }
        guard ["idle", "thinking", "tool_running"].contains(claudeState), let c = current?.kind, c == .idle || c == .claude else { return }
        efektOynat()
    }

    /// Efekt karelerini arka planda yukler; isinlanma efekti disindakiler bellekte tutulmaz.
    func efektYukle(_ ad: String, yukseklik: CGFloat, sakla: Bool = false, _ tamam: @escaping (Animation) -> Void) {
        let anahtar = "\(ad)@\(Int(yukseklik))"
        if let a = efektKareleri[anahtar] { tamam(a); return }
        guard let spec = manifest.states[ad] else { return }
        let px = Int((yukseklik * (NSScreen.screens.first?.backingScaleFactor ?? 2)).rounded()), dir = framesDir, id = karakter?.id
        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            let a = loadAnimation(name: ad, spec: spec, dir: dir, targetHeightPx: px)
            DispatchQueue.main.async {
                guard let self, let a, self.karakter?.id == id else { return }
                if sakla { self.efektKareleri[anahtar] = a }
                tamam(a)
            }
        }
    }

    /// Karakterin su an saga bakip bakmadigi.
    var sagaBakiyor: Bool { (sprite.affineTransform().a > 0) == artFacesRight }

    func efektOynat(sira: Int? = nil) {
        guard let k = karakter, !paused, !hidden, window.contentView?.layer != nil else { return }
        sonrakiEfekt = Date().addingTimeInterval(.random(in: 60...160) * sıklık)
        // Çılgın: yarı yarıya ikinci, bazen üçüncü efekt art arda (ekranda en çok 12 katman).
        if sira == nil, efektSeviye >= 4, efektler.count < 12, Double.random(in: 0...1) < 0.5 {
            DispatchQueue.main.asyncAfter(deadline: .now() + .random(in: 0.7...1.4)) { [weak self] in
                guard let self, self.efektSeviye >= 4, self.efektler.count < 12 else { return }
                self.efektOynat(sira: (k.efektler?.indices.randomElement()))
            }
        }
        let liste = k.efektler ?? [EfektBilgi(ad: "efekt", mermi: nil, iz: nil, hedef: "yakin", hiz: nil, boy: nil, mermiBoy: nil, yonlu: nil, yay: nil,
                                              poz: "tool_running", birakma: 0.1, el: nil, sure: nil, replik: nil)]
        guard !liste.isEmpty else { return }
        let e = sira.map { liste[$0 % liste.count] } ?? liste.randomElement()!
        let p = walker.presentation()?.position ?? walker.position
        let boy = (sizePt * CGFloat(e.boy ?? 2)).rounded()
        let en = boy * CGFloat(manifest.canvas.width) / CGFloat(manifest.canvas.height)
        let W = window.frame.width, H = window.frame.height
        let saga = p.x < W * 0.35 ? true : p.x > W * 0.65 ? false : Bool.random()
        let yon: CGFloat = saga ? 1 : -1
        var hedef: CGPoint
        var aynala = false
        switch e.hedef ?? "uzak" {
        case "kose":
            hedef = CGPoint(x: saga ? W - en / 2 : en / 2, y: H - boy / 2)
            aynala = !saga
        case "yakin":
            hedef = CGPoint(x: p.x + yon * .random(in: 260...520), y: p.y + .random(in: 160...420))
        case "yukari":
            hedef = CGPoint(x: p.x + yon * .random(in: 120...360), y: H - boy * 0.6)
        default:
            // Ekranin uzak bir yeri: karakterin baktigi yanda, en az ekranin üçte biri kadar uzakta.
            let x = saga ? CGFloat.random(in: min(W - 40, p.x + W * 0.33)...max(p.x + W * 0.34, W - 40)) : CGFloat.random(in: min(40, p.x - W * 0.34)...max(41, p.x - W * 0.33))
            hedef = CGPoint(x: x, y: .random(in: min(H - 60, p.y + 120)...max(p.y + 121, H - 60)))
        }
        if e.hedef != "kose" {
            hedef = CGPoint(x: min(max(hedef.x, en / 2), W - en / 2), y: min(max(hedef.y, boy / 2), H - boy / 2))
        }
        hedef = CGPoint(x: hedef.x.rounded(), y: hedef.y.rounded())

        var birakma = 0.1
        if let poz = e.poz, current?.kind == .idle, let a = core[poz] ?? core["tool_running"] {
            face(right: saga)
            play(poz, kind: .extra, anim: a, once: true)
            birakma = e.birakma ?? 0.25
        } else if let poz = e.poz, current?.kind == .idle {
            face(right: saga)
            withAnimation(poz) { [weak self] a in
                guard let self, self.current?.kind == .idle else { return }
                self.play(poz, kind: .extra, anim: a, once: true)
            }
            birakma = (e.birakma ?? 0.25) + 0.05
        } else if current?.kind == .claude {
            face(right: saga)
        }
        if let r = e.replik?.randomElement() ?? replik("efekt") { say(r, for: 1.8) }
        let el0 = e.el ?? [0.7, 0.5]
        let el = CGPoint(x: p.x + yon * CGFloat(el0[0] - 0.5) * spriteWidth, y: p.y + CGFloat(1 - el0[1]) * sizePt)
        let id = k.id
        DispatchQueue.main.asyncAfter(deadline: .now() + birakma) { [weak self] in
            guard let self, self.karakter?.id == id, !self.paused, !self.hidden else { return }
            self.firlat(e, k, from: el, to: hedef, boy: boy, aynala: aynala)
        }
        efektSayaci += 1
        log(String(format: "efekt: %@ %@ (%.0f,%.0f)", k.id, e.ad ?? e.mermi ?? "iz", hedef.x, hedef.y))
    }

    /// Elden hedefe: iz ve/veya mermi, varinca carpma kareleri.
    func firlat(_ e: EfektBilgi, _ k: KarakterBilgi, from: CGPoint, to: CGPoint, boy: CGFloat, aynala: Bool) {
        guard let root = window.contentView?.layer else { return }
        let mesafe = Double(hypot(to.x - from.x, to.y - from.y))
        let ucus = (e.mermi == nil && e.iz == nil) ? 0 : min(1.1, max(0.18, mesafe / (e.hiz ?? 1500)))
        let path = CGMutablePath()
        path.move(to: from)
        let kavis = sizePt * CGFloat(e.yay ?? 0)
        path.addQuadCurve(to: to, control: CGPoint(x: (from.x + to.x) / 2, y: (from.y + to.y) / 2 + kavis))
        if let iz = e.iz { izCiz(iz, path: izYolu(iz, from: from, to: to, kavis: kavis) ?? path, sure: ucus, root: root) }
        if let m = e.mermi {
            let mb = (sizePt * CGFloat(e.mermiBoy ?? 0.5)).rounded()
            efektYukle(m, yukseklik: mb, sakla: true) { [weak self] a in
                guard let self else { return }
                let l = CALayer()
                CATransaction.begin(); CATransaction.setDisableActions(true)
                l.actions = self.sessizEylem
                l.contentsGravity = .resize
                l.bounds = CGRect(x: 0, y: 0, width: mb * CGFloat(self.manifest.canvas.width) / CGFloat(self.manifest.canvas.height), height: mb)
                if to.x < from.x, e.yonlu != true { l.setAffineTransform(CGAffineTransform(scaleX: -1, y: 1)) }
                l.position = to
                self.kareOynat(l, a, once: false)
                let yol = CAKeyframeAnimation(keyPath: "position")
                yol.path = path
                yol.duration = ucus
                yol.calculationMode = .paced
                if e.yonlu == true { yol.rotationMode = .rotateAuto }
                let sol = CAKeyframeAnimation(keyPath: "opacity"); sol.values = [1, 1, 0]; sol.keyTimes = [0, 0.92, 1]; sol.duration = ucus
                l.opacity = 0
                l.add(yol, forKey: "yol"); l.add(sol, forKey: "solma")
                root.insertSublayer(l, above: self.walker)
                self.efektler.append(l)
                CATransaction.commit()
                self.efektSil(l, sonra: ucus)
            }
        }
        guard let ad = e.ad else { return }
        let id = k.id
        DispatchQueue.main.asyncAfter(deadline: .now() + ucus) { [weak self] in
            guard let self, self.karakter?.id == id, !self.paused, !self.hidden else { return }
            self.efektYukle(ad, yukseklik: boy) { a in self.damga(a, yer: to, boy: boy, sure: e.sure ?? 4.0, aynala: aynala) }
        }
    }

    /// Zikzak (simsek) ve dalga (kirbac) izleri icin ozel yol; duz iz icin nil.
    func izYolu(_ iz: IzBilgi, from: CGPoint, to: CGPoint, kavis: CGFloat) -> CGPath? {
        guard let tur = iz.tur, tur != "duz" else { return nil }
        let n = 18, dx = to.x - from.x, dy = to.y - from.y, uz = max(1, hypot(dx, dy))
        let nx = -dy / uz, ny = dx / uz
        let p = CGMutablePath()
        p.move(to: from)
        for i in 1...n {
            let t = CGFloat(i) / CGFloat(n)
            let tepe = kavis * 4 * t * (1 - t) * 0.5
            let sap: CGFloat = i == n ? 0 : tur == "zikzak" ? .random(in: -14...14) : 16 * sin(t * .pi * 5) * (1 - t)
            p.addLine(to: CGPoint(x: from.x + dx * t + nx * sap, y: from.y + dy * t + ny * sap + tepe))
        }
        return p
    }

    func izCiz(_ iz: IzBilgi, path: CGPath, sure: Double, root: CALayer) {
        let kalis = iz.kalis ?? 0.6
        var katmanlar: [(CGFloat, String)] = [(CGFloat(iz.kalin ?? 2), iz.renk)]
        if let ic = iz.ic { katmanlar.append((max(1, CGFloat(iz.kalin ?? 2) * 0.38), ic)) }
        for (kalin, renk) in katmanlar {
            let l = CAShapeLayer()
            l.actions = sessizEylem
            l.path = path
            l.fillColor = nil
            l.strokeColor = hexColor(renk)
            l.lineWidth = kalin
            l.lineCap = .round
            l.lineJoin = .round
            l.shadowColor = iz.parilti == true ? hexColor(iz.renk) : CGColor(gray: 0, alpha: 1)
            l.shadowOpacity = iz.parilti == true ? 0.9 : 0.4
            l.shadowRadius = iz.parilti == true ? 5 : 0.8
            l.shadowOffset = .zero
            l.opacity = 0
            root.insertSublayer(l, below: walker)
            efektler.append(l)
            let ciz = CABasicAnimation(keyPath: "strokeEnd"); ciz.fromValue = 0; ciz.toValue = 1; ciz.duration = max(0.08, sure)
            let sol = CAKeyframeAnimation(keyPath: "opacity")
            sol.values = iz.tur == "zikzak" ? [1, 0.4, 1, 0.6, 1, 0] : [1, 1, 0]
            sol.keyTimes = iz.tur == "zikzak" ? [0, 0.2, 0.35, 0.5, 0.7, 1] : [0, 0.7, 1]
            sol.duration = sure + kalis
            l.add(ciz, forKey: "ciz")
            l.add(sol, forKey: "solma")
            efektSil(l, sonra: sol.duration)
        }
    }

    /// Efekt karelerini verilen yerde oynatir, bekletir ve siler. Toplam sure `sure` saniyedir.
    func damga(_ a: Animation, yer: CGPoint, boy: CGFloat, sure: Double, aynala: Bool = false) {
        guard let root = window.contentView?.layer else { return }
        let l = CALayer()
        CATransaction.begin(); CATransaction.setDisableActions(true)
        l.actions = sessizEylem
        l.contentsGravity = .resize
        l.bounds = CGRect(x: 0, y: 0, width: boy * CGFloat(manifest.canvas.width) / CGFloat(manifest.canvas.height), height: boy)
        if aynala { l.setAffineTransform(CGAffineTransform(scaleX: -1, y: 1)) }
        l.position = yer
        l.opacity = 0
        kareOynat(l, a, once: true)
        root.insertSublayer(l, below: walker)
        efektler.append(l)
        let sol = CAKeyframeAnimation(keyPath: "opacity")
        sol.values = [1, 1, 0]
        sol.keyTimes = [0, 0.78, 1]
        sol.duration = sure
        l.add(sol, forKey: "solma")
        CATransaction.commit()
        efektSil(l, sonra: sure)
    }

    func efektSil(_ l: CALayer, sonra: Double) {
        DispatchQueue.main.asyncAfter(deadline: .now() + sonra) { [weak self] in
            l.removeFromSuperlayer()
            self?.efektler.removeAll { $0 === l }
        }
    }

    func efektleriKaldir() {
        for l in efektler { l.removeFromSuperlayer() }
        efektler.removeAll()
    }

    // MARK: Ozel hareket

    /// moveArc'in karaktere ozel hali. true donerse hareketi ustlenmistir.
    func ozelHareket(to: CGPoint, surface target: Surface, now: Date) -> Bool {
        guard let k = karakter, !reduceMotion else { return false }
        let from = walker.presentation()?.position ?? walker.position
        if k.tirmanir, core["tirman"] != nil, surface.id == 0, target.id != 0, target.id != Self.dockID, Bool.random(),
           tirman(from: from, target: target, now: now) { return true }
        let dist = Double(hypot(to.x - from.x, to.y - from.y))
        switch k.hareket {
        case "sallanma":
            let zorla = zorlaHareket; zorlaHareket = nil
            let r = zorla == "kopru" ? 0 : zorla == "takla" ? 0.9 : zorla == "salla" ? 0.5 : Double.random(in: 0...1)
            if r < 0.3, abs(to.x - from.x) > sizePt * 1.6, agKoprusu(from: from, to: to, target: target, now: now) { return true }
            let sure = min(2.0, 0.9 + dist / Double(sizePt * 8))
            hareketBaslat("jump", yon: to.x >= from.x)
            let nok = sallanma(from, to)
            animatePosition(path: yolCiz(nok), to: to, duration: sure, timing: CAMediaTimingFunction(name: .linear))
            agIpi(nok, sure: sure, saga: to.x >= from.x)
            if r > 0.7 { taklaDon(sure: sure, saga: to.x >= from.x, bas: 0.3, bit: 0.72) }
            hareketBitir("jump", target, now, sure)
        case "ucus", "suzulme":
            let sure = min(2.6, 0.9 + dist / Double(sizePt * (k.hareket == "ucus" ? 6 : 3.6)))
            let h = max(sizePt * 0.8, 50)
            hareketBaslat("jump", yon: to.x >= from.x)
            let nok = (0...40).map { i -> CGPoint in
                let t = CGFloat(i) / 40, e = t * t * (3 - 2 * t)
                return CGPoint(x: from.x + (to.x - from.x) * e, y: from.y + (to.y - from.y) * e + h * sin(.pi * t))
            }
            animatePosition(path: yolCiz(nok), to: to, duration: sure, timing: CAMediaTimingFunction(name: .linear))
            hareketBitir("jump", target, now, sure)
        case "portal", "isinlanma":
            isinlan(from: from, to: to, target: target, now: now)
        case "takla":
            let sure = min(1.4, 0.6 + dist / Double(sizePt * 9))
            hareketBaslat("jump", yon: to.x >= from.x)
            let tepe = max(from.y, to.y) + max(50, sizePt * 0.8)
            let path = CGMutablePath()
            path.move(to: from)
            path.addQuadCurve(to: to, control: CGPoint(x: (from.x + to.x) / 2, y: 2 * tepe - (from.y + to.y) / 2))
            animatePosition(path: path, to: to, duration: sure, timing: CAMediaTimingFunction(name: .easeInEaseOut))
            taklaDon(sure: sure, saga: to.x >= from.x)
            hareketBitir("jump", target, now, sure)
        default:
            return false
        }
        return true
    }

    /// Hareketin bas..bit araliginda tam tur takla. Yatay cevirme ayni transform'da oldugu icin donus acikca birlestirilir.
    func taklaDon(sure: Double, saga: Bool, bas: Double = 0, bit: Double = 1) {
        let taban = sprite.affineTransform()
        let don = CAKeyframeAnimation(keyPath: "transform")
        var degerler = [NSValue(caTransform3D: CATransform3DMakeAffineTransform(taban))]
        var zaman: [NSNumber] = [0]
        for i in 0...24 {
            let aci = -2 * CGFloat.pi * CGFloat(i) / 24 * (saga ? 1 : -1)
            degerler.append(NSValue(caTransform3D: CATransform3DMakeAffineTransform(taban.concatenating(CGAffineTransform(rotationAngle: aci)))))
            zaman.append(NSNumber(value: bas + (bit - bas) * Double(i) / 24))
        }
        degerler.append(degerler.last!); zaman.append(1)
        don.values = degerler
        don.keyTimes = zaman
        don.duration = sure
        sprite.add(don, forKey: "takla")
    }

    /// Ag kopru: iki nokta arasina sarkik ag atar, altinda asili karsiya gecer, hedefe iner.
    func agKoprusu(from: CGPoint, to: CGPoint, target: Surface, now: Date) -> Bool {
        guard let k = karakter, let root = window.contentView?.layer else { return false }
        let tavan = window.frame.height - sizePt * 0.2
        let yuk = min(tavan, max(from.y, to.y) + sizePt * 1.7)
        let el = sizePt * 0.55   // tirman pozunda eller kanvasin altindan bu kadar yukarida
        let a = CGPoint(x: from.x, y: yuk), b = CGPoint(x: to.x, y: yuk)
        let sark = min(sizePt * 0.6, abs(b.x - a.x) * 0.07)
        let orta = CGPoint(x: (a.x + b.x) / 2, y: yuk - 2 * sark)
        let kopru = CGMutablePath()
        kopru.move(to: a); kopru.addQuadCurve(to: b, control: orta)
        // ucta ag capalari
        for u in [a, b] {
            for j in 0..<5 {
                let aci = CGFloat(j) / 5 * .pi + .pi / 2
                kopru.move(to: u); kopru.addLine(to: CGPoint(x: u.x + cos(aci) * sizePt * 0.12 * (u == a ? -1 : 1), y: u.y + sin(aci) * sizePt * 0.12))
            }
        }
        let cik = 0.35, gec = min(2.4, max(0.9, Double(abs(b.x - a.x) / (sizePt * 4.5)))), in_ = 0.4
        let toplam = 0.25 + cik + gec + in_
        let l = CAShapeLayer()
        l.actions = sessizEylem
        l.path = kopru
        l.fillColor = nil
        l.strokeColor = hexColor(k.iz)
        l.lineWidth = 1.6
        l.shadowOpacity = 0.4; l.shadowRadius = 0.8; l.shadowOffset = .zero
        root.insertSublayer(l, below: walker)
        efektler.append(l)
        let at = CABasicAnimation(keyPath: "strokeEnd"); at.fromValue = 0; at.toValue = 1; at.duration = 0.25
        let sol = CAKeyframeAnimation(keyPath: "opacity"); sol.values = [1, 1, 0]; sol.keyTimes = [0, NSNumber(value: toplam / (toplam + 1.2)), 1]; sol.duration = toplam + 1.2
        l.add(at, forKey: "at"); l.add(sol, forKey: "solma")
        efektSil(l, sonra: toplam + 1.2)
        // yol: bekle (ag atilir) -> kopruye cik -> kopru boyunca asili -> in
        var deger: [CGPoint] = [from, from], zaman: [Double] = [0, 0.25 / toplam]
        let n = 24
        for i in 0...n {
            let t = CGFloat(i) / CGFloat(n), s = 1 - t
            let p = CGPoint(x: s * s * a.x + 2 * s * t * orta.x + t * t * b.x, y: s * s * a.y + 2 * s * t * orta.y + t * t * b.y - el)
            deger.append(p); zaman.append((0.25 + cik + gec * Double(t)) / toplam)
        }
        deger.append(to); zaman.append(1)
        hareketBaslat("atis", yon: to.x >= from.x)
        CATransaction.begin(); CATransaction.setDisableActions(true)
        let m = CAKeyframeAnimation(keyPath: "position")
        m.values = deger.map { NSValue(point: $0) }
        m.keyTimes = zaman.map { NSNumber(value: $0) }
        m.duration = toplam
        walker.position = to
        walker.add(m, forKey: "move")
        CATransaction.commit()
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.25) { [weak self] in
            guard let self, self.current?.name == "kopru" else { return }
            if let j = self.core["jump"] { self.applyFrames(j, once: false, hareketiKoru: true) }
        }
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.25 + cik) { [weak self] in
            guard let self, self.current?.name == "kopru" else { return }
            if let c = self.core["tirman"] ?? self.core["jump"] { self.applyFrames(c, once: false, hareketiKoru: true) }
        }
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.25 + cik + gec) { [weak self] in
            guard let self, self.current?.name == "kopru" else { return }
            if let j = self.core["jump"] { self.applyFrames(j, once: false, hareketiKoru: true) }
        }
        if Bool.random(), let r = ["Ağ köprüsü!", "Köprü kuruldu!", "Karşıya geçiyorum"].randomElement() { say(r, for: 1.6) }
        hareketBitir("kopru", target, now, toplam)
        log("ag kopru: \(Int(a.x)) -> \(Int(b.x))")
        return true
    }

    /// Ekranin tepesine ag atar, yukari cekilir, bas asagi sallanip el sallar, sonra iner.
    func ipteSarkma(_ now: Date) -> Bool {
        guard let k = karakter, k.hareket == "sallanma", manifest.states["sarkma"] != nil, !reduceMotion, surface.id == 0 || true,
              let root = window.contentView?.layer else { return false }
        let p = walker.presentation()?.position ?? walker.position
        let H = window.frame.height
        let ust = CGPoint(x: p.x, y: max(p.y + sizePt, H - sizePt * 1.25))
        let at = 0.25, cik = 0.9, asili = 3.6, in_ = 1.0
        let toplam = at + cik + asili + in_
        var deger: [CGPoint] = [p, p, ust], zaman: [Double] = [0, at, at + cik]
        for i in 1...6 {
            deger.append(CGPoint(x: ust.x + sizePt * 0.06 * sin(CGFloat(i) * 1.6), y: ust.y + (i % 2 == 0 ? 1 : -1) * sizePt * 0.07))
            zaman.append(at + cik + asili * Double(i) / 6.5)
        }
        deger.append(ust); zaman.append(at + cik + asili)
        deger.append(p); zaman.append(toplam)
        let kt = zaman.map { NSNumber(value: $0 / toplam) }
        hareketBaslat("jump", yon: sagaBakiyor == artFacesRight)
        CATransaction.begin(); CATransaction.setDisableActions(true)
        let m = CAKeyframeAnimation(keyPath: "position")
        m.values = deger.map { NSValue(point: $0) }
        m.keyTimes = kt
        m.duration = toplam
        walker.position = p
        walker.add(m, forKey: "move")
        // ip: ekranin tepesinden karakterin elinin/ayaginin hizasina, karakterle birlikte
        let l = CAShapeLayer()
        l.actions = sessizEylem
        l.strokeColor = hexColor(k.iz)
        l.lineWidth = 1.5
        l.shadowOpacity = 0.4; l.shadowRadius = 0.8; l.shadowOffset = .zero
        let yollar = deger.map { q -> CGPath in
            let c = CGMutablePath(); c.move(to: CGPoint(x: q.x, y: q.y + sizePt * 0.86)); c.addLine(to: CGPoint(x: q.x, y: H)); return c
        }
        l.path = yollar.last
        root.insertSublayer(l, below: walker)
        efektler.append(l)
        let ya = CAKeyframeAnimation(keyPath: "path"); ya.values = yollar; ya.keyTimes = kt; ya.duration = toplam
        let ac = CABasicAnimation(keyPath: "strokeEnd"); ac.fromValue = 0; ac.toValue = 1; ac.duration = at
        let sol = CAKeyframeAnimation(keyPath: "opacity"); sol.values = [1, 1, 0]; sol.keyTimes = [0, 0.94, 1]; sol.duration = toplam
        l.add(ya, forKey: "yol"); l.add(ac, forKey: "at"); l.add(sol, forKey: "solma")
        CATransaction.commit()
        efektSil(l, sonra: toplam)
        withAnimation("sarkma") { [weak self] a in
            DispatchQueue.main.asyncAfter(deadline: .now() + max(0, at + cik - 0.05)) { [weak self] in
                guard let self, self.current?.name == "sarkma" else { return }
                self.applyFrames(a, once: false, hareketiKoru: true)
                if let r = ["Yukarıdan selam!", "Manzara güzel!", "Baş aşağı daha iyi", "Hey, buradayım!", "Ağım sağlam, merak etme"].randomElement() { self.say(r, for: 2.2) }
            }
        }
        DispatchQueue.main.asyncAfter(deadline: .now() + at + cik + asili) { [weak self] in
            guard let self, self.current?.name == "sarkma" else { return }
            if let j = self.core["jump"] { self.applyFrames(j, once: false, hareketiKoru: true) }
        }
        current = Playing(name: "sarkma", kind: .move, startedAt: now, endsAt: now.addingTimeInterval(toplam), since: claudeSince)
        tickAfter(toplam)
        log("ipte sarkma")
        return true
    }

    @objc func sehirSimdi() { _ = sehirSallanmasi(Date()) }

    /// New York sahnesi gibi: ekranin ust kismina ag ata ata bir uctan otekine sallanir, sonra yere iner.
    func sehirSallanmasi(_ now: Date) -> Bool {
        guard let k = karakter, k.hareket == "sallanma", !reduceMotion, !paused, !hidden, let root = window.contentView?.layer else { return false }
        freezeMotion()
        let W = window.frame.width, H = window.frame.height
        let p = walker.presentation()?.position ?? walker.position
        let sola = p.x > W * 0.5          // uzak tarafa dogru
        let yon: CGFloat = sola ? -1 : 1
        let bitisX = sola ? spriteWidth * 0.6 : W - spriteWidth * 0.6
        let yuksek = H - sizePt * 1.55, alcak = H - sizePt * 2.7
        let L = max(sizePt * 2.4, min(sizePt * 4.2, abs(bitisX - p.x) / 5))
        let elX = CGFloat((k.sallanEl?[0] ?? 0.6) - 0.5) * spriteWidth, elY = CGFloat(1 - (k.sallanEl?[1] ?? 0.25)) * sizePt
        func el(_ q: CGPoint) -> CGPoint { CGPoint(x: q.x + yon * elX, y: q.y + elY) }
        // Noktalar: (konum, ip capasi ya da nil = serbest ucus)
        var nok: [(CGPoint, CGPoint?)] = [(p, nil)]
        var a = p
        var sira = 0
        var taklaAraligi: (Int, Int)? = nil
        let taklaSegment = Int.random(in: 1...3)
        while yon * (bitisX - a.x) > sizePt * 0.8 {
            let bx = yon > 0 ? min(a.x + L, bitisX) : max(a.x - L, bitisX)
            let b = CGPoint(x: bx, y: yuksek + .random(in: -sizePt * 0.25...sizePt * 0.2))
            let c = CGPoint(x: (a.x + b.x) / 2 + yon * L * 0.08, y: H + .random(in: -4...10))   // capa: ekranin ust kenari
            let ra = hypot(a.x - c.x, a.y - c.y), rb = hypot(b.x - c.x, b.y - c.y)
            var aa = atan2(a.y - c.y, a.x - c.x), ab = atan2(b.y - c.y, b.x - c.x)
            // Sarkac ipin altindan gecer: soldan saga aci artar, sagdan sola azalir.
            if yon > 0, ab < aa { ab += 2 * .pi }
            if yon < 0, ab > aa { ab -= 2 * .pi }
            let n = 16
            for i in 1...n {
                let t = CGFloat(i) / CGFloat(n), e = t * t * (3 - 2 * t)
                let ang = aa + (ab - aa) * e, r = ra + (rb - ra) * e
                var q = CGPoint(x: c.x + r * cos(ang), y: c.y + r * sin(ang))
                q.y = min(q.y, H - sizePt * 1.1)
                q.y = max(q.y, sira == 0 ? p.y : alcak)
                nok.append((q, c))
            }
            aa = 0
            // birak ve havada ucus (bir tanesinde takla)
            let u0 = nok.count
            for i in 1...5 {
                let t = CGFloat(i) / 5
                let q = CGPoint(x: b.x + yon * L * 0.22 * t, y: b.y + sizePt * 0.45 * sin(.pi * t * 0.9))
                nok.append((q, nil))
            }
            if sira == taklaSegment { taklaAraligi = (u0, nok.count - 1) }
            a = nok.last!.0
            sira += 1
            if sira > 12 { break }
        }
        // yere inis
        let yer = floorSurface()
        let son = CGPoint(x: clampX(a.x + yon * sizePt * 0.6), y: standingY(yer))
        for i in 1...8 {
            let t = CGFloat(i) / 8
            nok.append((CGPoint(x: a.x + (son.x - a.x) * t, y: a.y + (son.y - a.y) * t * t + sizePt * 0.3 * sin(.pi * t) * (1 - t)), nil))
        }
        // zaman: yol uzunluguna gore (sabit hiz, inis biraz daha hizli)
        var uz: [CGFloat] = [0]
        for i in 1..<nok.count { uz.append(uz[i - 1] + hypot(nok[i].0.x - nok[i - 1].0.x, nok[i].0.y - nok[i - 1].0.y)) }
        let toplamUz = max(1, uz.last!)
        // Yavas ve suzulerek: sabit hiza yumusak bir hizlanma/yavaslama karisir (bastaki yukselis agir baslar).
        let toplam = max(4.5, Double(toplamUz / (sizePt * 4.2)))
        let kt = uz.map { u -> NSNumber in
            let t = Double(u / toplamUz), e = t * t * (3 - 2 * t)
            return NSNumber(value: 0.55 * t + 0.45 * e)
        }
        let sallanAnim = withAnimationSync("sallan")
        hareketBaslat("jump", yon: !sola)
        CATransaction.begin(); CATransaction.setDisableActions(true)
        let m = CAKeyframeAnimation(keyPath: "position")
        m.values = nok.map { NSValue(point: $0.0) }
        m.keyTimes = kt
        m.duration = toplam
        walker.position = son
        walker.add(m, forKey: "move")
        let ip = CAShapeLayer()
        ip.actions = sessizEylem
        ip.strokeColor = hexColor(k.iz)
        ip.lineWidth = 1.6
        ip.shadowOpacity = 0.4; ip.shadowRadius = 0.8; ip.shadowOffset = .zero
        ip.path = nil
        root.insertSublayer(ip, below: walker)
        efektler.append(ip)
        CATransaction.commit()
        efektSil(ip, sonra: toplam)
        // Ip, karakterin ekranda gorunen (presentation) konumundan her karede yeniden cizilir: animasyonla ayni anda kalir.
        let basla = CACurrentMediaTime(), oranlar = kt.map(\.doubleValue)
        let saat = Timer(timeInterval: 1.0 / 60, repeats: true) { [weak self, weak ip] t in
            guard let self, let ip, ip.superlayer != nil, self.current?.name == "sehir" else { t.invalidate(); return }
            let f = (CACurrentMediaTime() - basla) / toplam
            let i = min(nok.count - 1, (oranlar.firstIndex { $0 > f } ?? nok.count))
            let q = self.walker.presentation()?.position ?? self.walker.position
            CATransaction.begin(); CATransaction.setDisableActions(true)
            if let c = nok[max(1, i)].1 {
                let y = CGMutablePath(); y.move(to: el(q)); y.addLine(to: c); ip.path = y; self.sehirIpBas = el(q)
            } else { ip.path = nil }
            CATransaction.commit()
        }
        RunLoop.main.add(saat, forMode: .common)
        // poz gecisleri: ipe tutunurken sallan, serbestken zipla
        var onceki: Bool? = nil
        for (i, (_, c)) in nok.enumerated() {
            let tutunuyor = c != nil
            if tutunuyor == onceki { continue }
            onceki = tutunuyor
            let zaman = toplam * kt[i].doubleValue
            DispatchQueue.main.asyncAfter(deadline: .now() + zaman) { [weak self] in
                guard let self, self.current?.name == "sehir" else { return }
                if let a = tutunuyor ? (sallanAnim ?? self.core["jump"]) : self.core["jump"] { self.applyFrames(a, once: false, hareketiKoru: true) }
            }
        }
        if let (b0, b1) = taklaAraligi {
            taklaDon(sure: toplam, saga: !sola, bas: kt[b0].doubleValue, bit: kt[b1].doubleValue)
        }
        if let r = ["Thwip! Thwip!", "New York'taymış gibi!", "Vuhuu!", "Sallanma zamanı!", "Mahalle turu!", "Kimse beni yakalayamaz!"].randomElement() { say(r, for: 2.2) }
        surface = yer
        current = Playing(name: "sehir", kind: .move, startedAt: now, endsAt: now.addingTimeInterval(toplam), since: claudeSince)
        tickAfter(toplam)
        updateSurfaceTimer()
        log(String(format: "sehir sallanmasi: %d nokta, %.1f sn", nok.count, toplam))
        return true
    }

    /// Kareleri yukluyse hemen, degilse diskten (kucuk durumlar icin) esit zamanli yukler.
    func withAnimationSync(_ ad: String) -> Animation? {
        if let a = core[ad] { return a }
        guard let spec = manifest.states[ad], let a = loadAnimation(name: ad, spec: spec, dir: framesDir, targetHeightPx: targetHeightPx) else { return nil }
        core[ad] = a
        return a
    }

    func hareketBaslat(_ ad: String, yon: Bool) {
        if let a = core[ad] ?? core["walking"] { applyFrames(a, once: false) }
        face(right: yon)
    }

    func hareketBitir(_ ad: String, _ target: Surface, _ now: Date, _ sure: Double) {
        surface = target
        current = Playing(name: ad, kind: .move, startedAt: now, endsAt: now.addingTimeInterval(sure), since: claudeSince)
        tickAfter(sure)
        updateSurfaceTimer()
    }

    func yolCiz(_ nok: [CGPoint]) -> CGPath {
        let p = CGMutablePath()
        p.addLines(between: nok)
        return p
    }

    /// M bicimli yol: kendini yukari ceker, agin ucunda asagi salinir, yukselip konar.
    func sallanma(_ a: CGPoint, _ b: CGPoint) -> [CGPoint] {
        let h = sizePt * 1.15, n = 48, tavan = window.frame.height - sizePt
        return (0...n).map { i in
            let t = CGFloat(i) / CGFloat(n), e = t * t * (3 - 2 * t)
            let y = a.y + (b.y - a.y) * e + h * (0.9 * sin(.pi * t) + 0.42 * sin(3 * .pi * t))
            return CGPoint(x: a.x + (b.x - a.x) * e, y: min(y, max(tavan, a.y, b.y)))
        }
    }

    /// Elden yukaridaki sabit noktaya giden ag; el hareket ettikce yeniden cizilir.
    func agIpi(_ nok: [CGPoint], sure: Double, saga: Bool) {
        guard let k = karakter, let root = window.contentView?.layer, let ilk = nok.first, let son = nok.last else { return }
        let ust = min(window.frame.height, (nok.map(\.y).max() ?? ilk.y) + sizePt * 2.4)
        let sabit = CGPoint(x: ilk.x + (son.x - ilk.x) * 0.62, y: ust)
        let yon: CGFloat = saga == artFacesRight ? 1 : -1
        let yollar = nok.map { p -> CGPath in
            let c = CGMutablePath()
            c.move(to: CGPoint(x: p.x + yon * spriteWidth * 0.15, y: p.y + sizePt * 0.47))
            c.addLine(to: sabit)
            return c
        }
        let l = CAShapeLayer()
        l.actions = sessizEylem
        l.strokeColor = hexColor(k.iz)
        l.lineWidth = 1.5
        l.shadowOpacity = 0.4; l.shadowRadius = 0.8; l.shadowOffset = .zero
        l.opacity = 0
        root.insertSublayer(l, below: walker)
        efektler.append(l)
        let a = CAKeyframeAnimation(keyPath: "path")
        a.values = yollar
        a.duration = sure
        let o = CAKeyframeAnimation(keyPath: "opacity")
        o.values = [0, 1, 1, 0]
        o.keyTimes = [0, 0.06, 0.8, 0.88]
        o.duration = sure
        l.add(a, forKey: "yol")
        l.add(o, forKey: "solma")
        efektSil(l, sonra: sure)
    }

    /// Portal ya da illuzyon: eski yerde kaybolur, hedefte belirir.
    func isinlan(from: CGPoint, to: CGPoint, target: Surface, now: Date) {
        let sure = 1.3, boy = (sizePt * 1.15).rounded()
        if let a = core["idle"] { applyFrames(a, once: false) }
        face(right: to.x >= from.x)
        efektYukle(karakter?.isinlanma ?? "efekt", yukseklik: (sizePt * 2).rounded(), sakla: true) { [weak self] e in
            guard let self else { return }
            let orta = self.sizePt * 0.42
            self.damga(e, yer: CGPoint(x: from.x, y: from.y + orta), boy: boy, sure: 0.9)
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.45) { [weak self] in
                guard let self, self.current?.name == "isinlanma" else { return }
                self.damga(e, yer: CGPoint(x: to.x, y: to.y + orta), boy: boy, sure: 1.0)
            }
        }
        CATransaction.begin(); CATransaction.setDisableActions(true)
        let o = CAKeyframeAnimation(keyPath: "opacity")
        o.values = [1, 1, 0, 0, 1]
        o.keyTimes = [0, 0.2, 0.4, 0.62, 0.85]
        o.duration = sure
        walker.add(o, forKey: "isinlanma")
        let m = CAKeyframeAnimation(keyPath: "position")
        m.values = [from, to]
        m.keyTimes = [0, 0.5, 1]
        m.calculationMode = .discrete
        m.duration = sure
        walker.position = to
        walker.add(m, forKey: "move")
        CATransaction.commit()
        hareketBitir("isinlanma", target, now, sure)
    }

    /// Yerden pencerenin kenarina gider, kenardan tirmanip ustune cikar.
    func tirman(from: CGPoint, target: Surface, now: Date) -> Bool {
        let sol = target.left, sag = target.left + target.size.width, pay = spriteWidth * 0.32
        // Yalniz gorunen ve ekrana sigan kenarlar.
        var kenarlar: [(x: CGFloat, ust: CGFloat)] = []
        if target.minX - sol < spriteWidth * 0.35, clampX(sol) == sol { kenarlar.append((sol, max(target.minX, sol + pay))) }
        if sag - target.maxX < spriteWidth * 0.35, clampX(sag) == sag { kenarlar.append((sag, min(target.maxX, sag - pay))) }
        guard let k = kenarlar.min(by: { abs($0.x - from.x) < abs($1.x - from.x) }), abs(k.x - from.x) < 700 else { return false }
        let ustY = standingY(target)
        let duvar = CGPoint(x: k.x, y: max(from.y + sizePt * 0.3, target.y - target.size.height + sizePt * 0.1))
        guard ustY - duvar.y > sizePt * 0.6 else { return false }
        let d1 = min(1.6, 0.7 + Double(hypot(duvar.x - from.x, duvar.y - from.y)) / Double(sizePt * 8))
        let d2 = min(4, max(0.7, Double((ustY - duvar.y) / (sizePt * 1.3)))), d3 = 0.35
        hareketBaslat("jump", yon: duvar.x >= from.x)
        let nok = sallanma(from, duvar)
        animatePosition(path: yolCiz(nok), to: duvar, duration: d1, timing: CAMediaTimingFunction(name: .linear))
        if karakter?.hareket == "sallanma" { agIpi(nok, sure: d1, saga: duvar.x >= from.x) }
        hareketBitir("tirman", target, now, d1 + d2 + d3)
        let gen = generation
        DispatchQueue.main.asyncAfter(deadline: .now() + d1) { [weak self] in
            guard let self, self.generation == gen, !self.dragging, let a = self.core["tirman"] else { return }
            self.applyFrames(a, once: false)
            let son = CGPoint(x: k.ust, y: ustY)
            let yol = CAKeyframeAnimation(keyPath: "position")
            yol.values = [duvar, CGPoint(x: duvar.x, y: ustY - self.sizePt * 0.12), CGPoint(x: duvar.x, y: ustY + self.sizePt * 0.12), son]
            yol.keyTimes = [0, NSNumber(value: d2 / (d2 + d3) * 0.97), NSNumber(value: d2 / (d2 + d3)), 1]
            yol.duration = d2 + d3
            CATransaction.begin(); CATransaction.setDisableActions(true)
            self.walker.position = son
            self.walker.add(yol, forKey: "move")
            CATransaction.commit()
            self.tickAfter(d2 + d3)
        }
        log("tırman: yüzey \(target.id)")
        return true
    }

    // MARK: Deneme kancasi

    /// Yalniz bu uygulamanin cizdigi katmanlari gecici klasore yazar (ekranin geri kalani gorunmez):
    /// grogu-resim.png ve grogu-durum.txt.
    func kendiResmi() {
        guard let root = window.contentView?.layer, let anlik = root.presentation() else { return }
        let w = Int(root.bounds.width), h = Int(root.bounds.height)
        guard let ctx = CGContext(data: nil, width: w * 2, height: h * 2, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpace(name: CGColorSpace.sRGB)!,
                                  bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return }
        ctx.scaleBy(x: 2, y: 2)
        anlik.render(in: ctx)
        let tmp = URL(fileURLWithPath: NSTemporaryDirectory())
        if let img = ctx.makeImage(), let png = NSBitmapImageRep(cgImage: img).representation(using: .png, properties: [:]) {
            try? png.write(to: tmp.appendingPathComponent("grogu-resim.png"))
        }
        let katman = root.sublayers?.count ?? 0
        let durum = "karakter=\(karakter?.id ?? "grogu") yardimci=\(yardimcilar.count) efekt=\(efektler.count) toplamEfekt=\(efektSayaci) seviye=\(efektSeviye) katman=\(katman) claude=\(claudeState) oynayan=\(current?.name ?? "-") yuzey=\(surface.id) fareGecer=\(window.ignoresMouseEvents) konum=\(Int((walker.presentation() ?? walker).position.x)),\(Int((walker.presentation() ?? walker).position.y)) animler=\(walker.animationKeys() ?? []) bakis=\(sprite.affineTransform().a) ipBas=\(Int(sehirIpBas.x)),\(Int(sehirIpBas.y)) en=\(Int(spriteWidth)) kalan=\(String(format: "%.1f", current?.endsAt?.timeIntervalSinceNow ?? -1)) sanimler=\(sprite.animationKeys() ?? [])"
        try? durum.write(to: tmp.appendingPathComponent("grogu-durum.txt"), atomically: true, encoding: .utf8)
    }

    /// "karakter:<id>", "boy:<Küçük|Orta|Büyük>", "yardimci:<n>" (30 sn), "efekt", "tirman", "resim" bildirimleri.
    func denemeKomutu(_ ad: String) -> Bool {
        if ad == "resim" { kendiResmi(); return true }
        if ad == "efekt" { efektOynat(); return true }
        if ad.hasPrefix("efekt:") { efektOynat(sira: Int(ad.dropFirst(6)) ?? 0); return true }
        if ad.hasPrefix("goster:") {
            let n = String(ad.dropFirst(7))
            withAnimation(n) { [weak self] a in self?.play(n, kind: .extra, anim: a, once: true); self?.sayForShow(n) }
            return true
        }
        if ad.hasPrefix("karakter:") { karakterDegistir(String(ad.dropFirst(9))); return true }
        if ["kopru", "takla", "salla"].contains(ad) { zorlaHareket = ad; _ = startJump(Date()); return true }
        if ad == "sarkma" { _ = ipteSarkma(Date()); return true }
        if ad == "sehir" { _ = sehirSallanmasi(Date()); return true }
        if ad.hasPrefix("seviye:"), let i = efektSeviyeleri.firstIndex(of: String(ad.dropFirst(7))) { efektSeviyeAyarla(i); return true }
        if ad.hasPrefix("boy:"), let i = sizes.firstIndex(where: { $0.title == String(ad.dropFirst(4)) }) {
            let m = NSMenuItem(); m.tag = i; chooseSize(m); return true
        }
        if ad.hasPrefix("yardimci:") {
            yardimciDeneme = Int(ad.dropFirst(9)).map { ($0, Date().addingTimeInterval(30)) }
            tick()
            return true
        }
        if ad == "tirman" {
            let now = Date(), p = walker.position
            _ = scanSurfaces().contains { $0.id != 0 && $0.id != Self.dockID && surface.id == 0 && tirman(from: p, target: $0, now: now) }
            return true
        }
        return false
    }
}
