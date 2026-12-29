import AppKit
import QuartzCore

// Marvel karakterleri: secim, repliklar, alt ajan yardimcilari, ekran efektleri ve ozel hareketler.
// Hepsi kare klasorundeki manifest.json > "karakter" alanindan okunur; Grogu'da bu alan yoktur ve
// buradaki hicbir sey calismaz.

struct KarakterBilgi: Decodable {
    let id: String
    let ad: String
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
        return hepsi.compactMap { id in readManifest(karakterDir.appendingPathComponent(id))?.karakter.map { (id, $0.ad) } }
            .sorted { (sira.firstIndex(of: $0.id) ?? 99, $0.id) < (sira.firstIndex(of: $1.id) ?? 99, $1.id) }
    }

    func karakterMenusu() -> NSMenuItem {
        let m = NSMenu()
        for (id, ad) in [("grogu", "Grogu")] + karakterler {
            let it = item(ad, #selector(karakterSecildi(_:)))
            it.representedObject = id
            it.state = id == (karakter?.id ?? "grogu") ? .on : .off
            m.addItem(it)
        }
        let ust = NSMenuItem(title: "Karakter: \(karakter?.ad ?? "Grogu")", action: nil, keyEquivalent: "")
        ust.submenu = m
        return ust
    }

    @objc func karakterSecildi(_ sender: NSMenuItem) {
        guard let id = sender.representedObject as? String else { return }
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
        efektKareleri = nil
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

    func replik(_ anahtar: String) -> String? { karakter?.replik[anahtar]?.randomElement() }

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

    @objc func efektleriAcKapat() {
        efektlerAcik.toggle()
        UserDefaults.standard.set(efektlerAcik, forKey: "efektler")
        if !efektlerAcik { efektleriKaldir() }
    }

    @objc func efektSimdi() { efektOynat() }

    /// Bosta ya da Claude calisirken ara ara; uyurken, tasinirken ve "hareketi azalt" aciksa olmaz.
    func efektZamaniMi(_ now: Date) {
        guard karakter != nil, efektlerAcik, !reduceMotion, now >= sonrakiEfekt else { return }
        guard ["idle", "thinking", "tool_running"].contains(claudeState), let c = current?.kind, c == .idle || c == .claude else { return }
        efektOynat()
    }

    func efektOynat() {
        guard let k = karakter, !paused, !hidden, let root = window.contentView?.layer else { return }
        sonrakiEfekt = Date().addingTimeInterval(.random(in: 90...240))
        let boy = (sizePt * 2).rounded()
        guard let a = efektKareleri ?? kareler("efekt", yukseklik: boy) else { return }
        efektKareleri = a
        let p = walker.presentation()?.position ?? walker.position
        let en = boy * CGFloat(manifest.canvas.width) / CGFloat(manifest.canvas.height)
        let W = window.frame.width, H = window.frame.height
        // Hedef karakterin baktigi, yer olan yanda ve yukarida.
        let saga = p.x < W * 0.3 ? true : p.x > W * 0.7 ? false : Bool.random()
        let hedef = CGPoint(x: min(max(p.x + (saga ? 1 : -1) * .random(in: 260...620), en / 2), W - en / 2).rounded(),
                            y: min(max(p.y + .random(in: 160...480), boy / 2), H - boy / 2).rounded())
        if current?.kind == .idle, let guc = core["tool_running"] {
            face(right: saga)
            play("tool_running", kind: .extra, anim: guc, once: true)
        }
        if current?.kind == .claude { face(right: saga) }
        if let r = replik("efekt") { say(r, for: 1.8) }

        var gecikme = 0.1
        let izli = ["sallanma": 1.6, "ucus": 5.0, "suzulme": 3.0, "sicrama": 5.0][k.hareket]
        if let kalin = izli {
            let el = CGPoint(x: p.x + (saga ? 1 : -1) * spriteWidth * 0.2, y: p.y + sizePt * 0.42)
            let iz = CAShapeLayer()
            iz.actions = sessizEylem
            let path = CGMutablePath()
            path.move(to: el)
            path.addQuadCurve(to: hedef, control: CGPoint(x: (el.x + hedef.x) / 2, y: (el.y + hedef.y) / 2 - (k.hareket == "sallanma" ? 26 : 0)))
            iz.path = path
            iz.fillColor = nil
            iz.strokeColor = hexColor(k.iz)
            iz.lineWidth = kalin
            iz.lineCap = .round
            iz.shadowColor = k.hareket == "sallanma" ? CGColor(gray: 0, alpha: 1) : hexColor(k.iz)
            iz.shadowOpacity = k.hareket == "sallanma" ? 0.4 : 0.9
            iz.shadowRadius = k.hareket == "sallanma" ? 0.8 : 5
            iz.shadowOffset = .zero
            iz.opacity = 0
            root.insertSublayer(iz, below: walker)
            efektler.append(iz)
            let ciz = CABasicAnimation(keyPath: "strokeEnd"); ciz.fromValue = 0; ciz.toValue = 1; ciz.duration = 0.22
            let sol = CAKeyframeAnimation(keyPath: "opacity"); sol.values = [1, 1, 0]
            sol.keyTimes = [0, 0.7, 1]
            sol.duration = k.hareket == "sallanma" ? 1.5 : 0.6
            iz.add(ciz, forKey: "ciz")
            iz.add(sol, forKey: "solma")
            efektSil(iz, sonra: sol.duration)
            gecikme = 0.2
        }
        DispatchQueue.main.asyncAfter(deadline: .now() + gecikme) { [weak self] in
            guard let self, self.karakter?.id == k.id, !self.paused, !self.hidden else { return }
            self.damga(a, yer: hedef, boy: boy, sure: 4.2)
        }
        log(String(format: "efekt: %@ (%.0f,%.0f)", k.id, hedef.x, hedef.y))
    }

    /// Efekt karelerini verilen yerde oynatir, bekletir ve siler. Toplam sure `sure` saniyedir.
    func damga(_ a: Animation, yer: CGPoint, boy: CGFloat, sure: Double) {
        guard let root = window.contentView?.layer else { return }
        let l = CALayer()
        CATransaction.begin(); CATransaction.setDisableActions(true)
        l.actions = sessizEylem
        l.contentsGravity = .resize
        l.bounds = CGRect(x: 0, y: 0, width: boy * CGFloat(manifest.canvas.width) / CGFloat(manifest.canvas.height), height: boy)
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
            let sure = min(2.0, 0.9 + dist / Double(sizePt * 8))
            hareketBaslat("jump", yon: to.x >= from.x)
            let nok = sallanma(from, to)
            animatePosition(path: yolCiz(nok), to: to, duration: sure, timing: CAMediaTimingFunction(name: .linear))
            agIpi(nok, sure: sure, saga: to.x >= from.x)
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
            // Yatay cevirme ayni transform'da oldugu icin donus acikca birlestirilir.
            let taban = sprite.affineTransform(), saga = to.x >= from.x
            let don = CAKeyframeAnimation(keyPath: "transform")
            don.values = (0...24).map { i in
                let aci = -2 * CGFloat.pi * CGFloat(i) / 24 * (saga ? 1 : -1)
                return NSValue(caTransform3D: CATransform3DMakeAffineTransform(taban.concatenating(CGAffineTransform(rotationAngle: aci))))
            }
            don.duration = sure
            sprite.add(don, forKey: "takla")
            hareketBitir("jump", target, now, sure)
        default:
            return false
        }
        return true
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
        if efektKareleri == nil { efektKareleri = kareler("efekt", yukseklik: (sizePt * 2).rounded()) }
        if let e = efektKareleri {
            let orta = sizePt * 0.42
            damga(e, yer: CGPoint(x: from.x, y: from.y + orta), boy: boy, sure: 0.9)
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
        let durum = "karakter=\(karakter?.id ?? "grogu") yardimci=\(yardimcilar.count) efekt=\(efektler.count) katman=\(katman) claude=\(claudeState) oynayan=\(current?.name ?? "-") yuzey=\(surface.id) fareGecer=\(window.ignoresMouseEvents)"
        try? durum.write(to: tmp.appendingPathComponent("grogu-durum.txt"), atomically: true, encoding: .utf8)
    }

    /// "karakter:<id>", "yardimci:<n>" (30 sn), "efekt", "tirman", "resim" bildirimleri.
    func denemeKomutu(_ ad: String) -> Bool {
        if ad == "resim" { kendiResmi(); return true }
        if ad == "efekt" { efektOynat(); return true }
        if ad.hasPrefix("karakter:") { karakterDegistir(String(ad.dropFirst(9))); return true }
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
