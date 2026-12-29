// GroguOverlay: Claude Code durumuna göre animasyon oynatan, ekranın altında yürüyen
// şeffaf masaüstü maskotu. Tek dosya; derleme için build.sh.
import AppKit
import ImageIO
import QuartzCore

// MARK: - Seçenekler

struct Options {
    var framesDir = URL(fileURLWithPath: NSHomeDirectory()).appendingPathComponent("Desktop/maskot/grogu/overlay-frames")
    /// Marvel karakterlerinin klasörü (<id>/manifest.json). Verilmezse kare klasörünün yanındaki "karakterler".
    var karakterDir: URL?
    var verbose = false
}

func parseOptions() -> Options {
    var opts = Options()
    var args = CommandLine.arguments.dropFirst()
    while let arg = args.popFirst() {
        switch arg {
        case "--frames":
            guard let path = args.popFirst() else { fail("--frames bir klasör yolu bekliyor.") }
            opts.framesDir = URL(fileURLWithPath: (path as NSString).expandingTildeInPath)
        case "--karakterler":
            guard let path = args.popFirst() else { fail("--karakterler bir klasör yolu bekliyor.") }
            opts.karakterDir = URL(fileURLWithPath: (path as NSString).expandingTildeInPath)
        case "--verbose":
            opts.verbose = true
        case "-h", "--help":
            print("Kullanım: GroguOverlay [--frames <klasör>] [--karakterler <klasör>] [--verbose]")
            exit(0)
        default:
            fail("Bilinmeyen argüman: \(arg). Kullanım: GroguOverlay [--frames <klasör>] [--karakterler <klasör>] [--verbose]")
        }
    }
    return opts
}

func fail(_ message: String) -> Never {
    FileHandle.standardError.write(Data("GroguOverlay: \(message)\n".utf8))
    exit(1)
}

let options = parseOptions()

private let logTime: DateFormatter = {
    let f = DateFormatter()
    f.dateFormat = "HH:mm:ss.SSS"
    return f
}()

func log(_ message: String) {
    guard options.verbose else { return }
    FileHandle.standardError.write(Data("[\(logTime.string(from: Date()))] \(message)\n".utf8))
}

// MARK: - Manifest ve kareler

struct Manifest: Decodable {
    struct Canvas: Decodable { let width: Int; let height: Int }
    struct StateSpec: Decodable { let frames: [String]; let durationsMs: [Int]?; let loop: Bool? }
    let canvas: Canvas
    let states: [String: StateSpec]
    /// İsteğe bağlı: karelerdeki karakterin baktığı yön ("right" varsayılan). Yürürken çevirme buna göre.
    let facing: String?
    let smooth: Bool?   // yumuşak ölçekleme (3D render ve 2x üretilen Marvel kareleri)
    let karakter: KarakterBilgi?   // yalnız Marvel karakterlerinde (karakterler.swift)
}

final class Animation {
    let name: String
    let frames: [CGImage]
    let durations: [Double]
    let loop: Bool
    let total: Double

    init(name: String, frames: [CGImage], durations: [Double], loop: Bool) {
        self.name = name
        self.frames = frames
        self.durations = durations
        self.loop = loop
        self.total = durations.reduce(0, +)
    }
}

/// Zorunlu durumlar açılışta bir kez yüklenir; gag-* ve gösteri durumları oynatılacağı zaman
/// arka planda yüklenip oynadıktan sonra bırakılır (60+ durumun hepsini bellekte tutmamak için).
let coreStates = ["idle", "walking", "thinking", "tool_running", "tool_success", "tool_failure",
                  "question", "permission", "subagent_running", "done", "auth_success", "asleep",
                  "look-r", "look-ur", "look-u", "look-ul", "look-l", "look-dl", "look-d", "look-dr", "react-held", "jump", "tirman", "atis"]

func loadManifest(_ dir: URL) -> Manifest {
    let url = dir.appendingPathComponent("manifest.json")
    guard let data = try? Data(contentsOf: url) else {
        fail("Manifest bulunamadı: \(url.path)\nKare klasörünü --frames <klasör> ile verin (içinde manifest.json ve <durum>/<NN>.png olmalı).")
    }
    do {
        let manifest = try JSONDecoder().decode(Manifest.self, from: data)
        guard manifest.canvas.width > 0, manifest.canvas.height > 0 else { fail("Manifest'te canvas boyutu geçersiz: \(url.path)") }
        guard manifest.states["idle"] != nil else { fail("Manifest'te zorunlu \"idle\" durumu yok: \(url.path)") }
        return manifest
    } catch {
        fail("Manifest okunamadı (\(url.path)): \(error.localizedDescription)")
    }
}

/// Kareleri bir kez çözer. Hedef piksel yüksekliği karedekinden küçükse en yakın komşu ile
/// küçültülmüş bitmap üretir (piksel sanat keskin kalır, bellek düşer); büyütmeyi CALayer .nearest yapar.
func loadAnimation(name: String, spec: Manifest.StateSpec, dir: URL, targetHeightPx: Int) -> Animation? {
    var frames: [CGImage] = []
    var durations: [Double] = []
    let decode = [kCGImageSourceShouldCacheImmediately: true] as CFDictionary
    for (i, file) in spec.frames.enumerated() {
        let url = dir.appendingPathComponent(name).appendingPathComponent(file)
        guard let src = CGImageSourceCreateWithURL(url as CFURL, nil),
              let img = CGImageSourceCreateImageAtIndex(src, 0, decode) else {
            log("uyarı: kare okunamadı \(url.path)")
            continue
        }
        frames.append(scaledNearest(img, targetHeight: targetHeightPx) ?? img)
        let ms = spec.durationsMs.flatMap { i < $0.count ? $0[i] : $0.last } ?? 100
        durations.append(Double(max(16, ms)) / 1000)
    }
    guard !frames.isEmpty else { return nil }
    return Animation(name: name, frames: frames, durations: durations, loop: spec.loop ?? true)
}

/// true ise (manifest "smooth") kareler yumuşak ölçeklenir; piksel sanat için false.
var smoothScaling = false

func scaledNearest(_ img: CGImage, targetHeight: Int) -> CGImage? {
    guard targetHeight > 0, targetHeight < img.height else { return nil }
    let width = max(1, Int((Double(img.width) * Double(targetHeight) / Double(img.height)).rounded()))
    guard let ctx = CGContext(data: nil, width: width, height: targetHeight, bitsPerComponent: 8, bytesPerRow: 0,
                              space: CGColorSpace(name: CGColorSpace.sRGB)!,
                              bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)
    else { return nil }
    ctx.interpolationQuality = smoothScaling ? .high : .none
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: width, height: targetHeight))
    return ctx.makeImage()
}

// MARK: - Claude Code durumu

struct SessionInfo {
    let sessionId: String
    let state: String
    let changedAt: Date
    let updatedAt: Date
    let subagents: Int
}

/// Hook'ların yazdığı state klasörünü okur; yalnızca değişen dosyaları yeniden ayrıştırır.
final class StateReader {
    let dir = URL(fileURLWithPath: NSHomeDirectory()).appendingPathComponent(".claude/plugins/claude-code-mascot-statusline/state")
    private var cache: [String: (mtime: Date, info: SessionInfo?)] = [:]
    private let iso: ISO8601DateFormatter = {
        let f = ISO8601DateFormatter()
        f.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        return f
    }()
    private let isoPlain = ISO8601DateFormatter()

    func latest() -> SessionInfo? {
        let keys: [URLResourceKey] = [.contentModificationDateKey]
        guard let urls = try? FileManager.default.contentsOfDirectory(at: dir, includingPropertiesForKeys: keys) else {
            cache.removeAll()
            return nil
        }
        var seen = Set<String>()
        for url in urls where url.pathExtension == "json" {
            let name = url.lastPathComponent
            seen.insert(name)
            let mtime = (try? url.resourceValues(forKeys: Set(keys)).contentModificationDate) ?? .distantPast
            if let cached = cache[name], cached.mtime == mtime { continue }
            // Ayrıştırma başarısızsa (yarım yazım) önceki bilgiyi koru.
            if let info = parse(url) {
                cache[name] = (mtime, info)
            } else if cache[name] == nil {
                cache[name] = (mtime, nil)
            }
        }
        cache = cache.filter { seen.contains($0.key) }
        return cache.values.compactMap(\.info).max { $0.updatedAt < $1.updatedAt }
    }

    private func parse(_ url: URL) -> SessionInfo? {
        guard let data = try? Data(contentsOf: url),
              let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
              let state = obj["currentState"] as? String,
              let updated = (obj["lastUpdatedAt"] as? String).flatMap(date) else { return nil }
        return SessionInfo(sessionId: obj["sessionId"] as? String ?? "?",
                           state: state,
                           changedAt: (obj["lastStateChangedAt"] as? String).flatMap(date) ?? updated,
                           updatedAt: updated,
                           subagents: obj["activeSubagentCount"] as? Int ?? 0)
    }

    private func date(_ s: String) -> Date? { iso.date(from: s) ?? isoPlain.date(from: s) }
}

/// Statusline'ın resolveEffectiveState kuralının aynısı + 2 saatlik bayatlık kuralı.
func effectiveState(_ s: SessionInfo?, now: Date) -> String {
    guard let s else { return "idle" }
    if now.timeIntervalSince(s.updatedAt) > 2 * 3600 { return "idle" }
    let holds: [String: Double] = ["done": 2.5, "tool_success": 1.2, "tool_failure": 1.8, "auth_success": 1.5]
    if let hold = holds[s.state], now.timeIntervalSince(s.changedAt) >= hold {
        return s.subagents > 0 ? "subagent_running" : "idle"
    }
    return s.state
}

// MARK: - Pencere

final class OverlayWindow: NSPanel {
    override var canBecomeKey: Bool { false }
    override var canBecomeMain: Bool { false }
}

/// Fareyi denetleyiciye iletir; pencere yalnızca imleç Grogu'nun üstündeyken fare alır.
final class GroguView: NSView {
    weak var controller: Controller?
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }
    override func mouseDown(with event: NSEvent) { controller?.mouseDown(event) }
    override func mouseDragged(with event: NSEvent) { controller?.mouseDragged(event) }
    override func mouseUp(with event: NSEvent) { controller?.mouseUp(event) }
    override func rightMouseDown(with event: NSEvent) { controller?.rightMouseDown(event) }
}

/// Grogu'nun ayaklarını basabileceği yatay bir kenar (pencere-yerel koordinatlar).
/// id 0: ekranın altı (Dock'un üstü); diğerleri başka uygulamaların pencere tepeleri.
struct Surface {
    let id: UInt32
    var y: CGFloat
    var minX: CGFloat      // merkezin gidebileceği aralık
    var maxX: CGFloat
    var left: CGFloat      // pencerenin sol kenarı (pencere taşınınca kaymayı bulmak için)
    var size: CGSize = .zero
    var alpha: Double = 1
}

/// Kanvasta ayakların altında kalan boş pay (viewBox -40..180, ayak tabanı y=156).
let feetFraction: CGFloat = 24.0 / 220.0

// MARK: - Masaustu gecisinde sabit kalma (belgelenmemis CGS islevleri, macOS guncellemesiyle bozulabilir)

@_silgen_name("_CGSDefaultConnection") private func CGSDefaultConnection() -> Int32
@_silgen_name("CGSSpaceCreate") private func CGSSpaceCreate(_ cid: Int32, _ flag: Int32, _ options: CFDictionary?) -> UInt64
@_silgen_name("CGSSpaceSetAbsoluteLevel") private func CGSSpaceSetAbsoluteLevel(_ cid: Int32, _ space: UInt64, _ level: Int32)
@_silgen_name("CGSShowSpaces") private func CGSShowSpaces(_ cid: Int32, _ spaces: CFArray)
@_silgen_name("CGSAddWindowsToSpaces") private func CGSAddWindowsToSpaces(_ cid: Int32, _ windows: CFArray, _ spaces: CFArray)

/// Pencereyi masaustu sayfalarinin ustunde ayri bir katmana koyar; sayfalar kayarken yerinde kalir.
func pinAboveSpaces(_ window: NSWindow) {
    let cid = CGSDefaultConnection()
    let space = CGSSpaceCreate(cid, 1, nil)
    guard space != 0 else { log("sabit katman olusturulamadi"); return }
    CGSSpaceSetAbsoluteLevel(cid, space, 1)
    CGSShowSpaces(cid, [NSNumber(value: space)] as CFArray)
    CGSAddWindowsToSpaces(cid, [NSNumber(value: window.windowNumber)] as CFArray, [NSNumber(value: space)] as CFArray)
}

// MARK: - Denetleyici

final class Controller: NSObject, NSApplicationDelegate, NSMenuDelegate {
    enum Kind { case claude, idle, walk, asleep, extra, held, move }
    struct Playing { let name: String; let kind: Kind; let startedAt: Date; let endsAt: Date?; let since: Date }

    var manifest: Manifest
    var framesDir: URL
    var artFacesRight: Bool
    let groguDir: URL
    let karakterDir: URL
    lazy var karakterler = karakterListesi()
    var yardimcilar: [Yardimci] = []
    var yardimciKareleri: [String: Animation] = [:]
    var yardimciDeneme: (sayi: Int, bitis: Date)?
    var efektler: [CALayer] = []
    var efektKareleri: [String: Animation] = [:]
    var sonReplik: [String: String] = [:]
    var sonrakiSohbet = Date().addingTimeInterval(.random(in: 120...240))
    var efektSayaci = 0   // deneme: kac efekt oynadi
    var sehirIpBas = CGPoint.zero   // deneme
    var zorlaHareket: String?   // deneme: siradaki sallanma turu (kopru, takla, salla)
    var sonrakiEfekt = Date().addingTimeInterval(.random(in: 20...60))
    /// Efekt seviyesi: 0 Kapalı, 1 Az, 2 Normal, 3 Çok, 4 Çılgın. Eski açık/kapalı ayarından türetilir.
    var efektSeviye = UserDefaults.standard.object(forKey: "efektSeviye") as? Int ?? ((UserDefaults.standard.object(forKey: "efektler") as? Bool ?? true) ? 2 : 0)
    let efektSeviyeleri = ["Kapalı", "Az", "Normal", "Çok", "Çılgın"]
    var efektlerAcik: Bool { efektSeviye > 0 }
    /// Bekleme sürelerinin çarpanı: Normal 1 (eski davranış), Çılgın en sık.
    var sıklık: Double { [1, 2.0, 1.0, 0.35, 0.12][min(max(efektSeviye, 0), 4)] }
    let reader = StateReader()

    let sizes: [(title: String, points: CGFloat)] = [("Küçük", 80), ("Orta", 110), ("Büyük", 150)]
    var sizePt: CGFloat

    var window: OverlayWindow!
    let walker = CALayer()   // yatay konum + zıplama
    let sprite = CALayer()   // kareler + yatay çevirme
    var statusItem: NSStatusItem!
    var timer: Timer?

    var core: [String: Animation] = [:]
    var current: Playing?
    var generation = 0
    var claudeState = "idle"
    var claudeSince = Date()
    var completedOneShot: (name: String, since: Date)?
    var nextWalkAt = Date()
    var nextGagAt = Date()
    var loadingExtra = false
    var lookName: String?          // imleci izleyen bakış (look-*) ya da nil = normal idle
    var lastMouse = NSPoint.zero
    var mouseStillSince = Date()
    var dragSamples: [(t: TimeInterval, p: NSPoint)] = []
    var clickToken = 0
    var lastClickAt: TimeInterval = 0
    let clickDelay = 0.15, doubleWindow = 0.25
    static let singleClickDefault = "react-happy", doubleClickDefault = "gag-cookie"
    var singleClickAnim = UserDefaults.standard.string(forKey: "singleClickAnim") ?? Controller.singleClickDefault
    var doubleClickAnim = UserDefaults.standard.string(forKey: "doubleClickAnim") ?? Controller.doubleClickDefault
    var manualShow: String?   // menüden seçilen gösteri Claude çalışsa da sonuna kadar oynar
    var paused = false
    var hidden = false
    var surface = Surface(id: 0, y: 0, minX: 0, maxX: 0, left: 0)
    var surfaceTimer: Timer?
    var mouseTimer: Timer?
    var hovering = false
    var hoverCooldown = Date()
    var dragStart: (mouse: NSPoint, pos: CGPoint)?
    var dragging = false
    let bubble = CAShapeLayer()
    let bubbleText = CATextLayer()
    var bubbleToken = 0
    var bubbleSticky = false
    var bubblesOn = UserDefaults.standard.object(forKey: "bubbles") as? Bool ?? true
    var roamOn = UserDefaults.standard.object(forKey: "roam") as? Bool ?? true
    var reduceMotion = NSWorkspace.shared.accessibilityDisplayShouldReduceMotion

    var spriteWidth: CGFloat { sizePt * CGFloat(manifest.canvas.width) / CGFloat(manifest.canvas.height) }
    var headroom: CGFloat { (sizePt * 0.12).rounded() }
    var feetOffset: CGFloat { (sizePt * feetFraction).rounded() }

    init(manifest grogu: Manifest, framesDir groguDir: URL, karakterDir: URL) {
        self.groguDir = groguDir
        self.karakterDir = karakterDir
        // Son seçilen karakter; klasörü yoksa Grogu.
        var manifest = grogu, framesDir = groguDir
        if let id = UserDefaults.standard.string(forKey: "karakter"), id != "grogu",
           let secili = readManifest(karakterDir.appendingPathComponent(id)) {
            manifest = secili
            framesDir = karakterDir.appendingPathComponent(id)
        }
        self.manifest = manifest
        self.framesDir = framesDir
        self.artFacesRight = (manifest.facing ?? "right").lowercased() != "left"
        smoothScaling = manifest.smooth ?? false
        let saved = CGFloat(UserDefaults.standard.double(forKey: "sizePt"))
        self.sizePt = saved > 0 ? saved : 110
        super.init()
    }

    func applicationDidFinishLaunching(_ notification: Notification) {
        reloadCore()
        guard core["idle"] != nil else { fail("\"idle\" kareleri yüklenemedi: \(framesDir.appendingPathComponent("idle").path)") }
        buildWindow()
        buildStatusItem()
        layout()
        scheduleIdleTimers(Date())

        NotificationCenter.default.addObserver(forName: NSApplication.didChangeScreenParametersNotification, object: nil, queue: .main) { [weak self] _ in
            self?.layout()
        }
        NSWorkspace.shared.notificationCenter.addObserver(forName: NSWorkspace.accessibilityDisplayOptionsDidChangeNotification, object: nil, queue: .main) { [weak self] _ in
            guard let self else { return }
            self.reduceMotion = NSWorkspace.shared.accessibilityDisplayShouldReduceMotion
            log("hareketi azalt: \(self.reduceMotion)")
            self.restartDisplay()
        }
        startTimer()
        startMouseTimer()
        tick()
        // Dışarıdan deneme: gösteri oynat / zıpla (ör. Swift betiği ya da osascript ile).
        DistributedNotificationCenter.default().addObserver(forName: Notification.Name("com.huseyin.grogu.play"), object: nil, queue: .main) { [weak self] n in
            guard let self, let name = n.object as? String else { return }
            if self.denemeKomutu(name) { return }
            if name == "jump" { _ = self.startJump(Date()); return }
            if name == "fling" { self.freezeMotion(); self.fling(CGVector(dx: -1400, dy: 1500)); return }
            if name == "float" {
                self.freezeMotion()
                CATransaction.begin(); CATransaction.setDisableActions(true)
                self.walker.position.y = self.window.frame.height * 0.5
                CATransaction.commit()
                self.current = nil
                self.fall(float: true)
                return
            }
            if name == "click" { self.dragStart = (NSEvent.mouseLocation, self.walker.position); self.mouseUp(nil); return }
            let it = NSMenuItem(); it.representedObject = name
            self.playShow(it)
        }
    }

    // MARK: Kurulum

    func buildWindow() {
        window = OverlayWindow(contentRect: .zero, styleMask: [.borderless, .nonactivatingPanel], backing: .buffered, defer: false)
        window.isFloatingPanel = true
        window.hidesOnDeactivate = false
        window.isOpaque = false
        window.backgroundColor = .clear
        window.hasShadow = false
        window.level = .floating
        window.collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .stationary, .ignoresCycle]
        window.ignoresMouseEvents = true
        window.isReleasedWhenClosed = false

        let view = GroguView()
        view.controller = self
        view.wantsLayer = true
        window.contentView = view
        let root = view.layer!
        let noActions: [String: CAAction] = ["position": NSNull(), "bounds": NSNull(), "contents": NSNull(), "transform": NSNull()]
        walker.actions = noActions
        walker.anchorPoint = CGPoint(x: 0.5, y: 0)
        sprite.actions = noActions
        sprite.contentsGravity = .resize
        sprite.magnificationFilter = smoothScaling ? .linear : .nearest
        sprite.minificationFilter = smoothScaling ? .trilinear : .nearest
        walker.addSublayer(sprite)
        root.addSublayer(walker)
        buildBubble()
        window.orderFrontRegardless()
        pinAboveSpaces(window)
    }

    // MARK: Türkçe gösteri adları
    static let groupOrder = ["Claude durumları", "Grogu'ya özel", "Etkileşim", "Etkinlikler", "Uzun hikâyeler", "Espriler", "Aksesuarlı", "Diğer"]
    static let baseTR: [String: String] = [
        "idle": "Bekliyor", "walking": "Yürüyor", "thinking": "Düşünüyor", "tool_running": "Araç çalıştırıyor",
        "tool_success": "Araç başarılı", "tool_failure": "Araç hata verdi", "question": "Soru soruyor",
        "permission": "İzin istiyor", "subagent_running": "Alt ajan çalışıyor", "done": "Bitti",
        "auth_success": "Giriş yapıldı", "asleep": "Uyuyor",
        "using-tool": "Alet kullanıyor", "directing-helpers": "Yardımcıları yönetiyor", "greeting": "Selam veriyor",
        "reading": "Okuyor", "writing": "Yazıyor", "running-commands": "Komut çalıştırıyor",
        "searching-web": "Web'de arıyor", "searching-code": "Kodda arıyor", "testing": "Test ediyor",
        "committing": "Commit atıyor", "waiting-for-you": "Seni bekliyor", "error": "Hata",
        "compacting": "Sıkıştırıyor", "context-nearly-full": "Bağlam doluyor", "plan-progress": "Plan ilerliyor",
        "server-running": "Sunucu çalışıyor", "typing": "Klavyede yazıyor",
        "gag-hallucinate": "Halüsinasyon görüyor", "gag-tokens": "Token'lar bitiyor", "gag-context": "Bağlam taşıyor",
        "gag-prompt": "Prompt düşünüyor", "gag-robot": "Robotla oynuyor", "gag-nap": "Şekerleme",
        "gag-coffee": "Kahve molası", "gag-soup": "Çorba içiyor", "gag-dance": "Dans ediyor",
        "gag-buffering": "Yükleniyor…", "gag-deploy": "Deploy ediyor",
        "gag-force": "Kuvvet'i kullanıyor", "gag-cookie": "Kurabiye yiyor",
        "gag-force-stone": "Kuvvet ile taşı çekiyor (uzun)", "gag-force-cookie": "Kuvvet ile kurabiye",
        "react-ears": "Kulak oynatma", "react-happy": "Sevinç zıplaması", "react-held": "Havada asılı", "jump": "Zıplama"
    ]
    static let accessoryTR: [String: String] = [
        "wizard-hat": "büyücü şapkalı", "sunglasses": "güneş gözlüklü", "crown": "taçlı",
        "nightcap": "takkeli", "propeller-cap": "pervaneli şapkalı"
    ]
    static let trCoreStates: Set<String> = ["idle", "walking", "thinking", "tool_running", "tool_success", "tool_failure",
                                          "question", "permission", "subagent_running", "done", "auth_success", "asleep"]

    /// Karaktere özel adlar (Marvel) varsa onlar, yoksa ortak Türkçe adlar.
    func etiket(_ name: String) -> (String, String) {
        if let k = karakter {
            if let ad = k.etiketler?[name] { return ("Espriler", ad) }
            switch name {
            case "gag-oyku": return ("Espriler", k.oykuAdi)
            case "gag-guc": return ("Espriler", k.gucAdi)
            case "gag-dans": return ("Espriler", "Dans ediyor")
            case "react-ears": return ("Etkileşim", "Kafa sallama")
            default: break
            }
        }
        return Self.trLabel(name)
    }

    static func trLabel(_ name: String) -> (String, String) {
        if Self.trCoreStates.contains(name) { return ("Claude durumları", baseTR[name]!) }
        if name.hasPrefix("react-") || name == "jump" { return ("Etkileşim", baseTR[name] ?? name) }
        if name.hasPrefix("gag-") {
            let grogu: Set<String> = ["gag-force", "gag-cookie", "gag-soup", "gag-force-stone", "gag-force-cookie"]
            return (grogu.contains(name) ? "Grogu'ya özel" : "Espriler", baseTR[name] ?? name)
        }
        if name.hasPrefix("grogu-") {
            let key = "gag-" + name.dropFirst("grogu-".count)
            return ("Grogu'ya özel", baseTR[key] ?? name)
        }
        if name.hasSuffix("-fluid") {
            let base = String(name.dropLast("-fluid".count))
            return ("Uzun hikâyeler", (baseTR[base] ?? base) + " (uzun)")
        }
        for (suffix, tr) in accessoryTR where name.hasSuffix("-" + suffix) {
            let base = String(name.dropLast(suffix.count + 1))
            return ("Aksesuarlı", "\(baseTR[base] ?? base), \(tr)")
        }
        if let tr = baseTR[name] { return ("Etkinlikler", tr) }
        return ("Diğer", name)
    }

    func buildStatusItem() {
        statusItem = NSStatusBar.system.statusItem(withLength: NSStatusItem.squareLength)
        if let button = statusItem.button {
            if let img = NSImage(systemSymbolName: "pawprint.fill", accessibilityDescription: "Grogu Overlay") {
                img.isTemplate = true
                button.image = img
            } else {
                button.title = "G"
            }
        }
        let menu = NSMenu()
        menu.delegate = self
        menu.autoenablesItems = false
        menuNeedsUpdate(menu)
        statusItem.menu = menu
    }

    // Menü her açılışta güncel durumla yeniden kurulur.
    func menuNeedsUpdate(_ menu: NSMenu) {
        menu.removeAllItems()
        menu.addItem(item(paused ? "Sürdür" : "Duraklat", #selector(togglePause)))

        if !karakterler.isEmpty { menu.addItem(karakterMenusu()) }
        if let km = kostumMenusu() { menu.addItem(km) }
        if karakter?.hareket == "sallanma" {
            let s = item("Şehirde sallan (3 kez tıkla)", #selector(sehirSimdi))
            s.isEnabled = !paused && !hidden
            menu.addItem(s)
        }

        let sizeMenu = NSMenu()
        for (i, size) in sizes.enumerated() {
            let it = item(size.title, #selector(chooseSize(_:)))
            it.tag = i
            it.state = size.points == sizePt ? .on : .off
            sizeMenu.addItem(it)
        }
        let sizeItem = NSMenuItem(title: "Boyut", action: nil, keyEquivalent: "")
        sizeItem.submenu = sizeMenu
        menu.addItem(sizeItem)

        let showMenu = stateMenu(#selector(playShow(_:)))
        let showItem = NSMenuItem(title: "Gösteri", action: nil, keyEquivalent: "")
        showItem.submenu = showMenu
        showItem.isEnabled = !paused && !hidden
        menu.addItem(showItem)

        let roam = item("Pencerelere zıplasın", #selector(toggleRoam))
        roam.state = roamOn ? .on : .off
        menu.addItem(roam)
        // Tıklama ayarları: tek ve çift tıklamada hangi animasyon oynasın.
        let clickMenu = NSMenu()
        let single = NSMenuItem(title: "Tek tıklayınca: \(etiket(tikAnim(singleClickAnim, cift: false)).1)", action: nil, keyEquivalent: "")
        single.submenu = stateMenu(#selector(chooseSingleClick(_:)), selected: singleClickAnim, defaultName: Self.singleClickDefault)
        clickMenu.addItem(single)
        let double = NSMenuItem(title: "Çift tıklayınca: \(etiket(tikAnim(doubleClickAnim, cift: true)).1)", action: nil, keyEquivalent: "")
        double.submenu = stateMenu(#selector(chooseDoubleClick(_:)), selected: doubleClickAnim, defaultName: Self.doubleClickDefault)
        clickMenu.addItem(double)
        clickMenu.addItem(.separator())
        clickMenu.addItem(item("Varsayılana dön", #selector(resetClick)))
        let clickItem = NSMenuItem(title: "Tıklama", action: nil, keyEquivalent: "")
        clickItem.submenu = clickMenu
        menu.addItem(clickItem)
        let talk = item("Konuşma balonları", #selector(toggleBubbles))
        talk.state = bubblesOn ? .on : .off
        menu.addItem(talk)
        if karakter != nil {
            let seviye = NSMenu()
            for (i, ad) in efektSeviyeleri.enumerated() {
                let s = item(ad, #selector(efektSeviyeSec(_:)))
                s.tag = i
                s.state = i == efektSeviye ? .on : .off
                seviye.addItem(s)
            }
            let efekt = NSMenuItem(title: "Efekt seviyesi: \(efektSeviyeleri[efektSeviye])", action: nil, keyEquivalent: "")
            efekt.submenu = seviye
            menu.addItem(efekt)
            let simdi = item("Efekti şimdi göster", #selector(efektSimdi))
            simdi.isEnabled = !paused && !hidden
            menu.addItem(simdi)
        }
        menu.addItem(item(hidden ? "Göster" : "Gizle", #selector(toggleHidden)))
        menu.addItem(.separator())
        menu.addItem(item("Çıkış", #selector(quit), key: "q"))
    }

    func item(_ title: String, _ action: Selector, key: String = "") -> NSMenuItem {
        let it = NSMenuItem(title: title, action: action, keyEquivalent: key)
        it.target = self
        return it
    }

    // MARK: Menü eylemleri

    @objc func togglePause() {
        paused.toggle()
        log(paused ? "duraklatıldı" : "sürdürüldü")
        paused ? freeze() : resume()
    }

    @objc func toggleHidden() {
        hidden.toggle()
        log(hidden ? "gizlendi" : "gösterildi")
        // orderOut kullanılmaz: macOS, orderOut sonrası yeniden gösterilen pencereyi o anki
        // Space'e bağlayabiliyor (canJoinAllSpaces kayboluyor). Pencere hep ekranda kalır,
        // yalnızca saydamlaşır; fare olayları freeze() ile zaten kapanır.
        if hidden {
            freeze()
            window.alphaValue = 0
        } else {
            window.collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .stationary, .ignoresCycle]
            window.alphaValue = 1
            window.orderFrontRegardless()
            if !paused { resume() }
        }
    }

    @objc func chooseSize(_ sender: NSMenuItem) {
        sizePt = sizes[sender.tag].points
        UserDefaults.standard.set(Double(sizePt), forKey: "sizePt")
        yardimcilariKaldir()
        yardimciKareleri.removeAll()
        efektKareleri.removeAll()
        reloadCore()
        layout()
        restartDisplay()
    }

    @objc func playShow(_ sender: NSMenuItem) {
        guard let name = sender.representedObject as? String, !paused, !hidden else { return }
        manualShow = name
        withAnimation(name) { [weak self] anim in
            self?.play(name, kind: .extra, anim: anim, once: true)
            self?.sayForShow(name)
        }
    }

    @objc func quit() { NSApp.terminate(nil) }

    @objc func toggleRoam() {
        roamOn.toggle()
        UserDefaults.standard.set(roamOn, forKey: "roam")
        if !roamOn, surface.id != 0 { fall(to: floorSurface()) }
    }

    @objc func chooseSingleClick(_ sender: NSMenuItem) {
        guard let v = sender.representedObject as? String else { return }
        singleClickAnim = v
        UserDefaults.standard.set(v, forKey: "singleClickAnim")
    }

    @objc func chooseDoubleClick(_ sender: NSMenuItem) {
        guard let v = sender.representedObject as? String else { return }
        doubleClickAnim = v
        UserDefaults.standard.set(v, forKey: "doubleClickAnim")
    }

    @objc func resetClick() {
        singleClickAnim = Self.singleClickDefault
        doubleClickAnim = Self.doubleClickDefault
        UserDefaults.standard.removeObject(forKey: "singleClickAnim")
        UserDefaults.standard.removeObject(forKey: "doubleClickAnim")
    }

    /// Türkçe adlı, gruplu durum menüsü (Gösteri ve tıklama seçimleri için).
    func stateMenu(_ action: Selector, selected: String? = nil, defaultName: String? = nil) -> NSMenu {
        let m = NSMenu()
        var groups: [String: [(String, String)]] = [:]
        for name in manifest.states.keys where !name.hasPrefix("look-") && !name.hasPrefix("yardimci-") && !name.hasPrefix("efekt") && !name.hasPrefix("mermi-") && !name.hasPrefix("atis") && !["walking", "tirman"].contains(name) {
            let (g, label) = etiket(name)
            groups[g, default: []].append((label, name))
        }
        for g in Self.groupOrder where groups[g] != nil {
            if m.numberOfItems > 0 { m.addItem(.separator()) }
            let header = NSMenuItem(title: g, action: nil, keyEquivalent: "")
            header.isEnabled = false
            m.addItem(header)
            for (label, name) in groups[g]!.sorted(by: { $0.0.localizedCompare($1.0) == .orderedAscending }) {
                let it = item(name == defaultName ? label + " (varsayılan)" : label, action)
                it.representedObject = name
                it.toolTip = name
                if let selected { it.state = name == selected ? .on : .off }
                m.addItem(it)
            }
        }
        return m
    }

    @objc func toggleBubbles() {
        bubblesOn.toggle()
        UserDefaults.standard.set(bubblesOn, forKey: "bubbles")
        if !bubblesOn { hideBubble() }
    }

    // MARK: Zamanlayıcı

    func startTimer() {
        guard timer == nil else { return }
        let t = Timer(timeInterval: 0.5, repeats: true) { [weak self] _ in self?.tick() }
        t.tolerance = 0.2
        RunLoop.main.add(t, forMode: .common)
        timer = t
    }

    /// Duraklat/gizle: zamanlayıcı durur, tüm CA animasyonları kaldırılır, o anki kare kalır.
    func freeze() {
        timer?.invalidate()
        timer = nil
        generation += 1
        freezeMotion()
        dragging = false
        dragStart = nil
        window.ignoresMouseEvents = true
        hideBubble()
        let frame = sprite.presentation()?.contents
        CATransaction.begin()
        CATransaction.setDisableActions(true)
        sprite.removeAllAnimations()
        walker.removeAllAnimations()
        if let frame { sprite.contents = frame }
        CATransaction.commit()
        current = nil
    }

    func resume() {
        startTimer()
        tick()
    }

    func restartDisplay() {
        guard !paused, !hidden else { return }
        freeze()
        resume()
    }

    // MARK: Yükleme ve yerleşim

    var targetHeightPx: Int {
        Int((sizePt * (NSScreen.screens.first?.backingScaleFactor ?? 2)).rounded())
    }

    func reloadCore() {
        core.removeAll()
        let target = targetHeightPx
        for name in coreStates {
            guard let spec = manifest.states[name] else { continue }
            if let anim = loadAnimation(name: name, spec: spec, dir: framesDir, targetHeightPx: target) {
                core[name] = anim
            }
        }
        log("çekirdek durumlar yüklendi: \(core.keys.sorted().joined(separator: ", "))")
    }

    /// Çekirdekte varsa hemen, yoksa arka planda yükleyip ana iş parçacığında döndürür.
    func withAnimation(_ name: String, _ done: @escaping (Animation) -> Void) {
        if let anim = core[name] { done(anim); return }
        guard let spec = manifest.states[name], !loadingExtra else { return }
        loadingExtra = true
        let dir = framesDir, target = targetHeightPx
        DispatchQueue.global(qos: .utility).async {
            let anim = loadAnimation(name: name, spec: spec, dir: dir, targetHeightPx: target)
            DispatchQueue.main.async { [weak self] in
                self?.loadingExtra = false
                if let anim { done(anim) }
            }
        }
    }

    func layout() {
        guard let screen = NSScreen.screens.first, window != nil else { return }
        let vf = screen.visibleFrame
        window.setFrame(vf, display: false)
        if current?.kind == .walk || current?.kind == .move {
            freezeMotion()
            current = nil
        }
        surface = floorSurface()
        CATransaction.begin()
        CATransaction.setDisableActions(true)
        walker.bounds = CGRect(x: 0, y: 0, width: spriteWidth, height: sizePt)
        sprite.frame = walker.bounds
        let x = walker.position.x == 0 ? vf.width * 0.8 : walker.position.x
        walker.position = CGPoint(x: clampX(x), y: surface.y - feetOffset)
        CATransaction.commit()
        stopSurfaceTimer()
    }

    func clampX(_ x: CGFloat) -> CGFloat {
        let half = spriteWidth / 2 + 4
        let width = window.frame.width
        return min(max(x, half), max(half, width - half))
    }

    // MARK: Durum makinesi

    func tick() {
        guard !paused, !hidden else { return }
        let now = Date()
        let session = reader.latest()
        let state = effectiveState(session, now: now)
        if let d = yardimciDeneme, now >= d.bitis { yardimciDeneme = nil }
        let canli = session.map { now.timeIntervalSince($0.updatedAt) < 2 * 3600 ? $0.subagents : 0 } ?? 0
        yardimcilariGuncelle(yardimciDeneme?.sayi ?? canli)
        efektZamaniMi(now)
        if state != claudeState {
            log("claude: \(claudeState) -> \(state) (oturum \(session?.sessionId.prefix(12) ?? "yok"))")
            let wasAsleep = current?.kind == .asleep
            claudeState = state
            sayForState(state, wasAsleep: wasAsleep)
            claudeSince = now
            if state == "idle" { scheduleIdleTimers(now) }
        }
        updateDisplay(now)
    }

    func scheduleIdleTimers(_ now: Date) {
        nextWalkAt = now.addingTimeInterval(.random(in: 10...30) * max(sıklık, 0.4))
        nextGagAt = now.addingTimeInterval(.random(in: 60...180) * sıklık)
    }

    func updateDisplay(_ now: Date) {
        if dragging || current?.kind == .held { return }
        if let c = current, c.kind == .move, let end = c.endsAt, now < end { return }
        if let c = current, let end = c.endsAt {
            if now < end {
                let claudeIdle = claudeState == "idle"
                switch c.kind {
                case .extra:
                    // Gösteri sonuna kadar oynar; gag ise Claude çalışmaya başlayınca kesilir.
                    if !c.name.hasPrefix("gag-") || claudeIdle || c.name == manualShow { return }
                case .walk:
                    if claudeIdle { return }
                case .claude:
                    // Tek seferlik tepkiyi bitir; yeni duruma geçmeden önce en az 0.8 sn göster.
                    if claudeIdle || now.timeIntervalSince(c.startedAt) < 0.8 { return }
                default:
                    break
                }
            } else {
                switch c.kind {
                case .walk, .move: nextWalkAt = now.addingTimeInterval(.random(in: 8...25) * max(sıklık, 0.4))
                case .claude: completedOneShot = (c.name, c.since)
                default: break
                }
                current = nil
            }
        }

        if claudeState != "idle" {
            if let done = completedOneShot, done.name == claudeState, done.since == claudeSince {
                play("idle", kind: .idle) // loop:false bitti -> idle
            } else {
                play(claudeState, kind: .claude)
            }
            return
        }

        if now.timeIntervalSince(claudeSince) >= 300 {
            play("asleep", kind: .asleep)
            return
        }
        if !reduceMotion, now >= nextWalkAt, core["walking"] != nil, !loadingExtra {
            if roamOn, Double.random(in: 0...1) < [0.45, 0.3, 0.45, 0.7, 0.85][efektSeviye], startJump(now) { return }
            startWalk(now)
            return
        }
        if now >= nextGagAt {
            nextGagAt = now.addingTimeInterval(.random(in: 60...180) * sıklık)
            startGag()
        }
        if current?.kind != .extra { play(lookName ?? "idle", kind: .idle) }
    }

    func startGag() {
        // Spider-Man: gaglerin bir kismi yerine ekranin tepesinden ipte sarkma.
        if karakter?.hareket == "sallanma", roamOn {
            let r = Double.random(in: 0...1)
            if efektSeviye >= 3, r < 0.2, sehirSallanmasi(Date()) { return }
            if r < 0.45, ipteSarkma(Date()) { return }
        }
        // Kuvvet hikâyeleri havuzda iki kat ağırlıklı.
        let pool = manifest.states.keys.filter { $0.hasPrefix("gag-") }.flatMap { $0.hasPrefix("gag-force") ? [$0, $0] : [$0] }
        guard let name = pool.randomElement() else { return }
        withAnimation(name) { [weak self] anim in
            guard let self, !self.paused, !self.hidden, self.claudeState == "idle",
                  self.current?.kind == .idle || self.current?.kind == .walk else { return }
            self.play(name, kind: .extra, anim: anim, once: true)
            self.sayForShow(name)
        }
    }

    // MARK: Çizim

    func play(_ name: String, kind: Kind, anim: Animation? = nil, once: Bool? = nil) {
        // Aynı animasyon zaten oynuyorsa yeniden başlatma; yeni bir Claude olayı (since değişti) tek seferliği baştan oynatır.
        if let c = current, c.name == name, c.kind == kind, !(kind == .claude && c.endsAt != nil && c.since != claudeSince) { return }
        guard let a = anim ?? core[name] ?? core["idle"] else { return }
        let oneShot = once ?? !a.loop
        applyFrames(a, once: oneShot)
        if kind == .claude, name == "question" || name == "permission", !reduceMotion {
            walker.add(bounceAnimation(), forKey: "bounce")
        }
        let now = Date()
        current = Playing(name: name, kind: kind, startedAt: now, endsAt: oneShot ? now.addingTimeInterval(a.total) : nil, since: claudeSince)
        if oneShot { tickAfter(a.total) }
        log("oynat: \(name)\(a.name != name ? " (\(a.name) karesiyle)" : "") [\(kind)]\(oneShot ? " bir kez" : "")")
    }

    func startWalk(_ now: Date, target: CGFloat? = nil) {
        guard let walk = core["walking"] else { return }
        let from = walker.position.x
        let lo = max(clampX(0), surface.id == 0 ? 0 : surface.minX), hi = min(clampX(.greatestFiniteMagnitude), surface.id == 0 ? .greatestFiniteMagnitude : surface.maxX)
        guard hi - lo > 40 else { nextWalkAt = now.addingTimeInterval(30); return }
        var to = CGFloat.random(in: lo...hi)
        if abs(to - from) < min(120, (hi - lo) / 3) { to = from - lo > hi - from ? lo + (from - lo) * 0.3 : hi - (hi - from) * 0.3 }
        if let target { to = min(max(target, lo), hi) }
        let speed = sizePt * 0.6
        let duration = Double(abs(to - from) / speed)

        applyFrames(walk, once: false)
        let movingRight = to > from
        CATransaction.begin()
        CATransaction.setDisableActions(true)
        sprite.setAffineTransform(movingRight == artFacesRight ? .identity : CGAffineTransform(scaleX: -1, y: 1))
        let move = CABasicAnimation(keyPath: "position.x")
        move.fromValue = from
        move.toValue = to
        move.duration = duration
        move.timingFunction = CAMediaTimingFunction(name: .linear)
        walker.position.x = to
        walker.add(move, forKey: "walk")
        CATransaction.commit()

        current = Playing(name: "walking", kind: .walk, startedAt: now, endsAt: now.addingTimeInterval(duration), since: claudeSince)
        tickAfter(duration)
        log(String(format: "yürü: %.0f -> %.0f (%.1f sn)", from, to, duration))
    }

    /// Yürüme/zıplama yarıda kesilirse o anki görünür konumda durdurur.
    func freezeMotion() {
        guard walker.animation(forKey: "walk") != nil || walker.animation(forKey: "move") != nil else { return }
        let p = walker.presentation()?.position ?? walker.position
        CATransaction.begin()
        CATransaction.setDisableActions(true)
        walker.removeAnimation(forKey: "walk")
        walker.removeAnimation(forKey: "move")
        walker.removeAnimation(forKey: "isinlanma")
        sprite.removeAnimation(forKey: "takla")
        walker.position = p
        CATransaction.commit()
    }

    /// Kare değişimini render sunucusuna bırakır: ayrık contents keyframe animasyonu, süreç CPU'su harcamaz.
    /// hareketiKoru: suren yer degistirmeyi durdurmadan yalniz kareleri degistirir (hareket ortasinda poz gecisi).
    func applyFrames(_ a: Animation, once: Bool, hareketiKoru: Bool = false) {
        generation += 1
        if !hareketiKoru { freezeMotion() }
        CATransaction.begin()
        CATransaction.setDisableActions(true)
        walker.removeAnimation(forKey: "bounce")
        sprite.removeAnimation(forKey: "frames")
        sprite.contents = once ? a.frames.last : a.frames.first
        if a.frames.count > 1 {
            let k = CAKeyframeAnimation(keyPath: "contents")
            k.values = a.frames
            var t = 0.0
            var times: [NSNumber] = [0]
            for d in a.durations { t += d; times.append(NSNumber(value: t / a.total)) }
            k.keyTimes = times // ayrık modda kare sayısı + 1 değer
            k.calculationMode = .discrete
            k.duration = a.total
            k.repeatCount = once ? 1 : .infinity
            k.isRemovedOnCompletion = false
            k.fillMode = .forwards
            sprite.add(k, forKey: "frames")
        }
        CATransaction.commit()
    }

    /// question/permission: ara verip tekrarlayan küçük zıplama (yerçekimi: çıkış ease-out, iniş ease-in).
    func bounceAnimation() -> CAAnimation {
        let b = CAKeyframeAnimation(keyPath: "transform.translation.y")
        let h = headroom * 0.8
        b.values = [0, h, 0, 0]
        b.keyTimes = [0, 0.16, 0.32, 1]
        b.timingFunctions = [CAMediaTimingFunction(name: .easeOut), CAMediaTimingFunction(name: .easeIn),
                             CAMediaTimingFunction(name: .linear)]
        b.duration = 1.4
        b.repeatCount = .infinity
        b.isAdditive = true
        return b
    }

    func tickAfter(_ seconds: Double) {
        let gen = generation
        DispatchQueue.main.asyncAfter(deadline: .now() + seconds + 0.02) { [weak self] in
            guard let self, self.generation == gen else { return }
            self.tick()
        }
    }
    // MARK: Yüzeyler (ekran altı + pencere tepeleri)

    func floorSurface() -> Surface {
        let w = window?.frame.width ?? 0
        return Surface(id: 0, y: 0, minX: 0, maxX: w, left: 0)
    }

    /// Diğer uygulamaların görünür pencere tepeleri. Önde duran pencerelerin kapattığı
    /// kısımlar çıkarılır; Grogu'nun sığmadığı kenarlar atlanır. Ekran kaydı izni gerekmez (yalnız sınırlar).
    func scanSurfaces() -> [Surface] {
        guard let list = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]],
              let primary = NSScreen.screens.first else { return [] }
        let primaryH = primary.frame.height
        let frame = window.frame
        let me = Int(getpid())
        var occluders: [CGRect] = []
        var result: [Surface] = []
        for info in list {
            guard (info[kCGWindowLayer as String] as? Int) == 0,
                  (info[kCGWindowOwnerPID as String] as? Int) != me,
                  (info[kCGWindowAlpha as String] as? Double ?? 1) > 0.05,
                  let bd = info[kCGWindowBounds as String] as? NSDictionary,
                  let r = CGRect(dictionaryRepresentation: bd as CFDictionary) else { continue }
            defer { occluders.append(r) }
            guard r.width >= 200, r.height >= 100, let num = info[kCGWindowNumber as String] as? Int else { continue }
            let alpha = info[kCGWindowAlpha as String] as? Double ?? 1
            let y = primaryH - r.minY - frame.minY
            guard y > sizePt * 0.3, y < frame.height - sizePt * 0.95 else { continue }
            // Kenarın görünen parçaları: önde duran ve bu çizgiyi örten pencereler çıkarılır.
            var segs: [(CGFloat, CGFloat)] = [(r.minX, r.maxX)]
            for o in occluders where o.minY < r.minY - 2 && o.maxY > r.minY + 2 {
                segs = segs.flatMap { s -> [(CGFloat, CGFloat)] in
                    if o.maxX <= s.0 || o.minX >= s.1 { return [s] }
                    var out: [(CGFloat, CGFloat)] = []
                    if o.minX > s.0 { out.append((s.0, o.minX)) }
                    if o.maxX < s.1 { out.append((o.maxX, s.1)) }
                    return out
                }
            }
            guard let best = segs.max(by: { $0.1 - $0.0 < $1.1 - $1.0 }), best.1 - best.0 >= spriteWidth * 0.7 else { continue }
            let margin = spriteWidth * 0.3
            let lo = max(best.0 - frame.minX + margin, clampX(0)), hi = min(best.1 - frame.minX - margin, clampX(.greatestFiniteMagnitude))
            guard hi > lo else { continue }
            result.append(Surface(id: UInt32(num), y: y, minX: lo, maxX: hi, left: r.minX - frame.minX, size: r.size, alpha: alpha))
        }
        if let dock = dockSurface() { result.append(dock) }
        return result
    }

    func standingY(_ s: Surface) -> CGFloat { s.y - feetOffset }

    // MARK: Gizli Dock (deneme)

    static let dockID = UInt32.max
    var dockShown = false
    var dockCache: (at: TimeInterval, value: (height: CGFloat, width: CGFloat)?)?
    var dockLeftAt: Date?

    /// Yalnız altta duran ve otomatik gizlenen Dock için. Boyutlar Dock ayarlarından tahmin edilir.
    /// Ayarları ve açık uygulamaları okumak pahalı (pollMouse saniyede 10 kez çağırır); sonuç 5 sn saklanır.
    func dockMetrics() -> (height: CGFloat, width: CGFloat)? {
        let now = ProcessInfo.processInfo.systemUptime
        if let c = dockCache, now - c.at < 5 { return c.value }
        let value = readDockMetrics()
        dockCache = (now, value)
        return value
    }

    func readDockMetrics() -> (height: CGFloat, width: CGFloat)? {
        guard let d = UserDefaults(suiteName: "com.apple.dock"), d.bool(forKey: "autohide"),
              (d.string(forKey: "orientation") ?? "bottom") == "bottom" else { return nil }
        let tile = CGFloat(d.object(forKey: "tilesize") as? Double ?? 64)
        let pinned = (d.array(forKey: "persistent-apps") ?? []) + (d.array(forKey: "persistent-others") ?? [])
        let pinnedIDs = Set(pinned.compactMap { (($0 as? [String: Any])?["tile-data"] as? [String: Any])?["bundle-identifier"] as? String })
        let extra = NSWorkspace.shared.runningApplications.filter {
            $0.activationPolicy == .regular && !pinnedIDs.contains($0.bundleIdentifier ?? "") && $0.bundleIdentifier != "com.apple.finder"
        }.count
        // +2: Finder ve Cop Sepeti
        return (tile + 18, CGFloat(pinned.count + extra + 2) * (tile + 4))
    }

    func dockSurface() -> Surface? {
        guard dockShown, let dock = dockMetrics(), let screen = NSScreen.screens.first else { return nil }
        let mid = screen.frame.midX - window.frame.minX
        let lo = clampX(mid - dock.width / 2 + spriteWidth * 0.3), hi = clampX(mid + dock.width / 2 - spriteWidth * 0.3)
        guard hi > lo else { return nil }
        return Surface(id: Self.dockID, y: screen.frame.minY + dock.height - window.frame.minY, minX: lo, maxX: hi, left: 0)
    }

    // Dock ile es zamanli gorunmesi icin ayarlanacak degerler (saniye).
    static let dockShowDelay = 0.2    // fare alta degdikten sonra Dock'un harekete gecmesi
    static let dockHideDelay = 0.1
    static let dockSlide = 0.3        // kayma suresi
    var dockTouchAt: Date?

    /// Dock'un ciktigini/gizlendigini fare konumundan tahmin eder ve Grogu'yu onunla birlikte kaydirir.
    func updateDock(_ mouse: CGPoint, _ now: Date) {
        // Dock kapalıyken yalnız en alt piksel ilgilendirir; gerisinde hiçbir şey okuma.
        if !dockShown, let s = NSScreen.screens.first, mouse.y - s.frame.minY >= 1 { dockTouchAt = nil; return }
        guard let dock = dockMetrics(), let screen = NSScreen.screens.first else { dockShown = false; return }
        let height = mouse.y - screen.frame.minY
        if !dockShown {
            guard height < 1 else { dockTouchAt = nil; return }   // Dock yalniz en alt pikselde acilir
            let since = dockTouchAt ?? now
            dockTouchAt = since
            guard now.timeIntervalSince(since) >= (UserDefaults(suiteName: "com.apple.dock")?.object(forKey: "autohide-delay") as? Double ?? Self.dockShowDelay) else { return }
            dockShown = true
            dockLeftAt = nil
            if surface.id == 0, current?.kind != .move, let target = dockSurface() { rideDock(to: target, now: now) }
        } else if height > dock.height + 12 {
            let left = dockLeftAt ?? now
            dockLeftAt = left
            guard now.timeIntervalSince(left) >= Self.dockHideDelay else { return }
            dockShown = false
            dockTouchAt = nil
            if surface.id == Self.dockID { rideDock(to: floorSurface(), now: now) }
        } else {
            dockLeftAt = nil
        }
    }

    /// Zipla(ma)dan, Dock gibi duz kayar.
    func rideDock(to target: Surface, now: Date) {
        freezeMotion()
        let from = walker.position
        let x = target.id == 0 ? from.x : min(max(from.x, target.minX), target.maxX)
        let to = CGPoint(x: x, y: standingY(target))
        let path = CGMutablePath()
        path.move(to: from)
        path.addLine(to: to)
        let duration = reduceMotion ? 0.01 : Self.dockSlide
        if let idle = core["idle"] { applyFrames(idle, once: false) }
        animatePosition(path: path, to: to, duration: duration, timing: CAMediaTimingFunction(name: .easeInEaseOut))
        surface = target
        current = Playing(name: "dock", kind: .move, startedAt: now, endsAt: now.addingTimeInterval(duration), since: claudeSince)
        tickAfter(duration)
        updateSurfaceTimer()
    }

    /// Başka bir yüzeye (pencere tepesi ya da yer) kavisli zıplama. Uygun hedef yoksa false.
    func startJump(_ now: Date) -> Bool {
        let here = walker.position
        var options = scanSurfaces().filter { $0.id != surface.id }
        // Marvel karakterleri uygun pencere olmasa da (ör. tam ekran uygulama) yerde sallanır, uçar, ışınlanır.
        if surface.id != 0 || karakter != nil { options.append(floorSurface()) }
        guard let target = options.randomElement() else { return false }
        var near = min(max(here.x + .random(in: -160...160), target.minX), target.maxX)
        if target.id == 0, surface.id == 0 {
            let saga = here.x < window.frame.width * 0.3 || (here.x < window.frame.width * 0.7 && Bool.random())
            near = here.x + (saga ? 1 : -1) * .random(in: 260...600)
        }
        let to = CGPoint(x: target.id == 0 ? clampX(near) : near, y: standingY(target))
        let dist = hypot(to.x - here.x, to.y - here.y)
        guard dist > 20, dist < window.frame.height * 1.2 else { return false }
        moveArc(to: to, surface: target, now: now)
        log(String(format: "zıpla: (%.0f,%.0f) -> (%.0f,%.0f) yüzey %u", here.x, here.y, to.x, to.y, target.id))
        return true
    }

    func moveArc(to: CGPoint, surface target: Surface, now: Date) {
        if ozelHareket(to: to, surface: target, now: now) { return }
        let from = walker.presentation()?.position ?? walker.position
        let apex = max(from.y, to.y) + max(40, sizePt * 0.55)
        let ctrl = CGPoint(x: (from.x + to.x) / 2, y: 2 * apex - (from.y + to.y) / 2)
        let path = CGMutablePath()
        path.move(to: from)
        path.addQuadCurve(to: to, control: ctrl)
        let duration = min(1.3, 0.5 + Double(hypot(to.x - from.x, to.y - from.y)) / Double(sizePt * 9))
        if let jump = core["jump"] { applyFrames(jump, once: false) } else if let w = core["walking"] { applyFrames(w, once: false) }
        face(right: to.x >= from.x)
        animatePosition(path: path, to: to, duration: duration, timing: CAMediaTimingFunction(name: .easeInEaseOut))
        surface = target
        current = Playing(name: "jump", kind: .move, startedAt: now, endsAt: now.addingTimeInterval(duration), since: claudeSince)
        tickAfter(duration)
        updateSurfaceTimer()
    }

    /// Aşağıdaki ilk yüzeye düşer (pencere kapanınca/taşınınca ya da bırakılınca).
    func fall(to target: Surface? = nil, float: Bool = false) {
        let p = walker.presentation()?.position ?? walker.position
        let feet = p.y + feetOffset
        let gone = surface.id
        let dest = target ?? (scanSurfaces().filter { $0.id != gone && $0.alpha >= 0.98 && $0.y <= feet + 2 && p.x >= $0.minX && p.x <= $0.maxX }
            .max(by: { $0.y < $1.y }) ?? floorSurface())
        let to = CGPoint(x: dest.id == 0 ? clampX(p.x) : p.x, y: standingY(dest))
        surface = dest
        updateSurfaceTimer()
        let dy = max(0, p.y - to.y)
        guard dy > 2, !reduceMotion else {
            CATransaction.begin(); CATransaction.setDisableActions(true)
            walker.position = to
            CATransaction.commit()
            current = nil
            tick()
            return
        }
        let path = CGMutablePath()
        path.move(to: p)
        var duration = min(1.0, max(0.18, sqrt(Double(2 * dy) / 2600)))
        if float {
            // Yaprak gibi süzülme: sabit, yavaş iniş ve azalan yana salınım.
            duration = min(4.0, max(0.7, Double(dy / (sizePt * 1.6))))
            let swings = max(1.0, (duration / 1.1).rounded())
            let amp = min(18, sizePt * 0.14)
            let steps = 40
            for i in 1...steps {
                let t = CGFloat(i) / CGFloat(steps)
                let sway = sin(t * .pi * 2 * CGFloat(swings)) * amp * (1 - t)
                path.addLine(to: CGPoint(x: p.x + (to.x - p.x) * t + sway, y: p.y + (to.y - p.y) * t))
            }
        } else {
            path.addLine(to: to)
        }
        if let held = core["react-held"] { applyFrames(held, once: false) }
        animatePosition(path: path, to: to, duration: duration,
                        timing: float ? CAMediaTimingFunction(controlPoints: 0.3, 0, 0.5, 1) : CAMediaTimingFunction(name: .easeIn))
        let now = Date()
        current = Playing(name: "fall", kind: .move, startedAt: now, endsAt: now.addingTimeInterval(duration), since: claudeSince)
        tickAfter(duration)
        log(String(format: "düş: %.0f -> %.0f yüzey %u", p.y, to.y, dest.id))
    }

    /// Fırlatma: yerçekimli uçuş, ekran kenarlarından seker, ilk çarptığı pencere tepesine ya da yere konar.
    func fling(_ v0: CGVector) {
        let speed = hypot(v0.dx, v0.dy), cap: CGFloat = 2600
        var v = speed > cap ? CGVector(dx: v0.dx * cap / speed, dy: v0.dy * cap / speed) : v0
        var p = walker.position
        let g: CGFloat = 2600, dt: CGFloat = 1.0 / 60
        let lo = clampX(0), hi = clampX(.greatestFiniteMagnitude), top = window.frame.height - sizePt
        let surfaces = scanSurfaces() + [floorSurface()]
        let path = CGMutablePath()
        path.move(to: p)
        var landed = floorSurface(), steps = 0
        flight: while steps < 300 {
            steps += 1
            v.dy -= g * dt
            var n = CGPoint(x: p.x + v.dx * dt, y: p.y + v.dy * dt)
            if n.x < lo { n.x = lo + (lo - n.x); v.dx = -v.dx * 0.6 }
            if n.x > hi { n.x = hi - (n.x - hi); v.dx = -v.dx * 0.6 }
            if n.y > top { n.y = top; v.dy = -abs(v.dy) * 0.3 }
            if v.dy < 0 {
                let before = p.y + feetOffset, after = n.y + feetOffset
                let hits = surfaces.filter { before >= $0.y && after <= $0.y && ($0.id == 0 || (n.x >= $0.minX && n.x <= $0.maxX)) }
                if let s = hits.max(by: { $0.y < $1.y }) {
                    landed = s
                    n.y = standingY(s)
                    path.addLine(to: n)
                    p = n
                    break flight
                }
            }
            path.addLine(to: n)
            p = n
        }
        if steps >= 300 { p.y = standingY(landed); path.addLine(to: p) }
        let duration = Double(steps) * Double(dt)
        if let jump = core["jump"] { applyFrames(jump, once: false) }
        face(right: v0.dx >= 0)
        animatePosition(path: path, to: p, duration: duration, timing: CAMediaTimingFunction(name: .linear))
        surface = landed
        updateSurfaceTimer()
        let now = Date()
        current = Playing(name: "fling", kind: .move, startedAt: now, endsAt: now.addingTimeInterval(duration), since: claudeSince)
        tickAfter(duration)
        say(replik("tutma") ?? ["Yuppii!", "Uçuyorum!", "Vıııı!"].randomElement()!, for: min(2, duration + 0.4))
        log(String(format: "fırlat: v=(%.0f,%.0f) %.2f sn yüzey %u", v0.dx, v0.dy, duration, landed.id))
    }

    func animatePosition(path: CGPath, to: CGPoint, duration: Double, timing: CAMediaTimingFunction) {
        CATransaction.begin()
        CATransaction.setDisableActions(true)
        let move = CAKeyframeAnimation(keyPath: "position")
        move.path = path
        move.duration = duration
        move.timingFunction = timing
        walker.position = to
        walker.add(move, forKey: "move")
        CATransaction.commit()
    }

    func face(right: Bool) {
        CATransaction.begin(); CATransaction.setDisableActions(true)
        sprite.setAffineTransform(right == artFacesRight ? .identity : CGAffineTransform(scaleX: -1, y: 1))
        CATransaction.commit()
    }

    /// Pencere tepesindeyken o pencereyi izler: taşınırsa birlikte kayar, kapanır/örtülürse düşer.
    func updateSurfaceTimer() {
        if surface.id == 0 { stopSurfaceTimer(); return }
        guard surfaceTimer == nil else { return }
        let t = Timer(timeInterval: 0.2, repeats: true) { [weak self] _ in self?.checkSurface() }
        t.tolerance = 0.05
        RunLoop.main.add(t, forMode: .common)
        surfaceTimer = t
    }

    func stopSurfaceTimer() {
        surfaceTimer?.invalidate()
        surfaceTimer = nil
    }

    func checkSurface() {
        guard surface.id != 0, !dragging, !paused, !hidden, current?.kind != .move else { return }
        guard let now = scanSurfaces().first(where: { $0.id == surface.id }) else { fall(float: true); return }
        let shift = now.left - surface.left, lift = now.y - surface.y
        // Kapanma/küçültme animasyonu: pencere solup ya da aynı anda hem boyut hem konum değiştiriyor.
        // Onu izlemek Grogu'yu başka yere ışınlıyordu; olduğu yerden süzülerek düşsün.
        let resized = abs(now.size.width - surface.size.width) > 2 || abs(now.size.height - surface.size.height) > 2
        if now.alpha < 0.98 || (resized && (abs(shift) > 2 || abs(lift) > 2)) { fall(float: true); return }
        guard abs(shift) > 0.5 || abs(lift) > 0.5 || now.minX != surface.minX || now.maxX != surface.maxX else { return }
        let walking = current?.kind == .walk
        freezeMotion()
        var p = walker.position
        p.x += shift
        p.y = standingY(now)
        surface = now
        CATransaction.begin(); CATransaction.setDisableActions(true)
        walker.position = p
        CATransaction.commit()
        if walking { current = nil; tick() }
        if p.x < now.minX - 2 || p.x > now.maxX + 2 { fall(float: true) }
    }

    // MARK: Fare

    func startMouseTimer() {
        guard mouseTimer == nil else { return }
        let t = Timer(timeInterval: 0.1, repeats: true) { [weak self] _ in self?.pollMouse() }
        t.tolerance = 0.05
        RunLoop.main.add(t, forMode: .common)
        mouseTimer = t
    }

    /// Grogu'nun gövdesi (kulak uçları hariç) pencere koordinatlarında.
    func hitRect() -> CGRect {
        let p = walker.presentation()?.position ?? walker.position
        return CGRect(x: p.x - spriteWidth * 0.34, y: p.y + feetOffset, width: spriteWidth * 0.68, height: sizePt * 0.56)
    }

    func pollMouse() {
        guard !paused, !hidden, window != nil else { return }
        if dragging { return }
        let m = NSEvent.mouseLocation
        updateDock(m, Date())
        let local = CGPoint(x: m.x - window.frame.minX, y: m.y - window.frame.minY)
        let inside = hitRect().contains(local)
        if window.ignoresMouseEvents == inside { window.ignoresMouseEvents = !inside }
        if inside && !hovering { onHover() }
        hovering = inside
        updateGaze(local)
    }

    /// İmleç yakındaysa gözleriyle izler; imleç uzun süre kıpırdamazsa yanına yürür.
    func updateGaze(_ m: CGPoint) {
        let now = Date()
        if hypot(m.x - lastMouse.x, m.y - lastMouse.y) > 3 { mouseStillSince = now; lastMouse = m }
        var look: String?
        let p = walker.presentation()?.position ?? walker.position
        let head = CGPoint(x: p.x, y: p.y + sizePt * 0.5)
        let dx = m.x - head.x, dy = m.y - head.y, d = hypot(dx, dy)
        if claudeState == "idle", !hovering, d > sizePt * 0.3, d < 520 {
            let flipped = sprite.affineTransform().a < 0
            let sx = flipped ? -dx : dx
            let names = ["r", "ur", "u", "ul", "l", "dl", "d", "dr"]
            let k = (Int((atan2(dy, sx) / (.pi / 4)).rounded()) + 8) % 8
            let name = "look-" + names[k]
            if core[name] != nil { look = name }
        }
        if look != lookName {
            lookName = look
            if current?.kind == .idle { play(look ?? "idle", kind: .idle) }
        }
        // İmleç 6 sn aynı yerde ve Grogu'nun hizasındaysa yanına yürü.
        if look != nil, current?.kind == .idle, !reduceMotion, now.timeIntervalSince(mouseStillSince) > 6,
           abs(dx) > sizePt * 1.2, m.y < surface.y + sizePt * 2.5, m.y > surface.y - 20 {
            mouseStillSince = now.addingTimeInterval(30)
            startWalk(now, target: m.x - (dx > 0 ? 1 : -1) * sizePt * 0.6)
        }
    }

    func onHover() {
        let now = Date()
        guard now >= hoverCooldown, claudeState == "idle", current?.kind == .idle || current?.kind == .asleep else { return }
        hoverCooldown = now.addingTimeInterval(5)
        withAnimation("react-ears") { [weak self] anim in
            guard let self, !self.dragging, self.current?.kind == .idle || self.current?.kind == .asleep else { return }
            self.play("react-ears", kind: .extra, anim: anim, once: true)
        }
    }

    func mouseDown(_ e: NSEvent) {
        guard !paused, !hidden else { return }
        freezeMotion()
        dragStart = (NSEvent.mouseLocation, walker.position)
        dragging = false
        dragSamples.removeAll()
    }

    func mouseDragged(_ e: NSEvent) {
        guard let start = dragStart else { return }
        let m = NSEvent.mouseLocation
        let dx = m.x - start.mouse.x, dy = m.y - start.mouse.y
        if !dragging {
            guard hypot(dx, dy) > 4 else { return }
            dragging = true
            stopSurfaceTimer()
            surface = floorSurface()
            if let held = core["react-held"] { applyFrames(held, once: false) }
            current = Playing(name: "react-held", kind: .held, startedAt: Date(), endsAt: nil, since: claudeSince)
            say(replik("tutma") ?? ["Uçuyorum!", "Vay!", "Bırak beni!"].randomElement()!, for: 1.6)
        }
        let t = ProcessInfo.processInfo.systemUptime
        dragSamples.append((t, m))
        dragSamples.removeAll { t - $0.t > 0.1 }
        let h = window.frame.height
        CATransaction.begin(); CATransaction.setDisableActions(true)
        walker.position = CGPoint(x: clampX(start.pos.x + dx), y: min(max(start.pos.y + dy, -feetOffset), h - sizePt))
        CATransaction.commit()
    }

    func mouseUp(_ e: NSEvent?) {
        defer { dragStart = nil }
        if dragging {
            dragging = false
            current = nil
            // Hızlı bırakıldıysa fırlat, yavaşsa süzülsün.
            let t = ProcessInfo.processInfo.systemUptime
            let recent = dragSamples.filter { t - $0.t < 0.1 }
            dragSamples.removeAll()
            if let a = recent.first, let b = recent.last, b.t - a.t > 0.01 {
                let v = CGVector(dx: (b.p.x - a.p.x) / (b.t - a.t), dy: (b.p.y - a.p.y) / (b.t - a.t))
                if hypot(v.dx, v.dy) > 700 { fling(v); nextWalkAt = Date().addingTimeInterval(.random(in: 6...15)); return }
            }
            fall(float: true)
            nextWalkAt = Date().addingTimeInterval(.random(in: 6...15))
            return
        }
        guard dragStart != nil else { return }
        // Çift tıklama penceresi 0,25 sn; tek tıklama tepkisi 0,15 sn sonra başlar.
        let clickNow = ProcessInfo.processInfo.systemUptime
        let isDouble = (e?.clickCount ?? 1) >= 2 && clickNow - lastClickAt <= doubleWindow
        // Uc tik: Spider-Man ekranin ust kismindan ag ata ata karsiya sallanir.
        if (e?.clickCount ?? 1) >= 3, clickNow - lastClickAt <= doubleWindow, karakter?.hareket == "sallanma" {
            lastClickAt = clickNow
            clickToken += 1
            if sehirSallanmasi(Date()) { return }
        }
        lastClickAt = clickNow
        if isDouble {
            clickToken += 1   // bekleyen tek tıklama tepkisini iptal et
            playClick(doubleClickAnim)
            return
        }
        // Zıplarken yakalandıysa havada kalmasın.
        if abs(walker.position.y - standingY(surface)) > 2 { current = nil; fall(); return }
        // Tek tıklama tepkisi çift tıklama süresi kadar bekler; ikinci tıklama gelirse yalnız kurabiye oynar.
        clickToken += 1
        let token = clickToken
        DispatchQueue.main.asyncAfter(deadline: .now() + clickDelay) { [weak self] in
            guard let self, self.clickToken == token, !self.dragging else { return }
            self.playClick(self.singleClickAnim)
        }
    }

    /// Seçili tıklama animasyonu bu karakterde yoksa karakterin varsayılanı.
    func tikAnim(_ name: String, cift: Bool) -> String {
        if manifest.states[name] != nil { return name }
        return !cift ? Self.singleClickDefault : karakter != nil ? "gag-guc" : Self.doubleClickDefault
    }

    /// Tıklamaya seçilen animasyonu bir kez oynatır. Varsayılan tepkilerin kendi balonları var,
    /// diğerleri Gösteri menüsündeki balonu kullanır.
    func playClick(_ name: String) {
        let pick = tikAnim(name, cift: name == doubleClickAnim)
        manualShow = pick
        withAnimation(pick) { [weak self] anim in
            guard let self else { return }
            self.play(pick, kind: .extra, anim: anim, once: true)
            if let r = self.replik("tiklama") {
                self.say(r, for: 2)
            } else if pick == "react-happy" {
                self.say(["Hehe!", "Gıdıklanıyor!", "Patu!", "Kurabiye var mı?", "Merhaba!"].randomElement()!, for: 1.8)
            } else if pick == "gag-cookie" {
                self.say(["Kurabiye!", "Teşekkürler!", "Nom nom"].randomElement()!, for: 2)
            } else {
                self.sayForShow(pick)
            }
        }
    }

    func rightMouseDown(_ e: NSEvent) {
        statusItem.button?.performClick(nil)
    }

    // MARK: Konuşma balonu

    func buildBubble() {
        bubble.fillColor = CGColor(red: 1, green: 0.992, blue: 0.96, alpha: 1)
        bubble.strokeColor = CGColor(red: 0.24, green: 0.29, blue: 0.2, alpha: 1)
        bubble.lineWidth = 1.5
        bubble.opacity = 0
        bubble.anchorPoint = CGPoint(x: 0.5, y: 0)
        bubble.shadowOpacity = 0.18
        bubble.shadowRadius = 3
        bubble.shadowOffset = CGSize(width: 0, height: -1)
        bubbleText.alignmentMode = .center
        bubbleText.contentsScale = NSScreen.screens.first?.backingScaleFactor ?? 2
        bubbleText.actions = ["contents": NSNull(), "bounds": NSNull(), "position": NSNull()]
        bubble.addSublayer(bubbleText)
        walker.addSublayer(bubble)
    }

    /// Kısa Türkçe balon; duration nil ise durum değişene kadar kalır.
    func say(_ text: String, for duration: Double?) {
        guard bubblesOn, !hidden else { return }
        let size = max(11, (sizePt * 0.11).rounded())
        var font = NSFont.systemFont(ofSize: size, weight: .semibold)
        if let d = font.fontDescriptor.withDesign(.rounded) { font = NSFont(descriptor: d, size: size) ?? font }
        let attr = NSAttributedString(string: text, attributes: [.font: font,
            .foregroundColor: NSColor(calibratedRed: 0.17, green: 0.2, blue: 0.14, alpha: 1)])
        let ts = attr.size()
        let padX: CGFloat = 9, padY: CGFloat = 5, tail: CGFloat = 7, r: CGFloat = 9
        let w = ceil(ts.width) + padX * 2, h = ceil(ts.height) + padY * 2
        let path = CGMutablePath()
        path.move(to: CGPoint(x: r, y: tail))
        path.addLine(to: CGPoint(x: w / 2 - 6, y: tail))
        path.addLine(to: CGPoint(x: w / 2 - 1, y: 0))
        path.addLine(to: CGPoint(x: w / 2 + 6, y: tail))
        path.addArc(tangent1End: CGPoint(x: w, y: tail), tangent2End: CGPoint(x: w, y: tail + r), radius: r)
        path.addArc(tangent1End: CGPoint(x: w, y: tail + h), tangent2End: CGPoint(x: w - r, y: tail + h), radius: r)
        path.addArc(tangent1End: CGPoint(x: 0, y: tail + h), tangent2End: CGPoint(x: 0, y: tail + h - r), radius: r)
        path.addArc(tangent1End: CGPoint(x: 0, y: tail), tangent2End: CGPoint(x: r, y: tail), radius: r)
        path.closeSubpath()
        CATransaction.begin(); CATransaction.setDisableActions(true)
        bubble.path = path
        bubble.bounds = CGRect(x: 0, y: 0, width: w, height: h + tail)
        // Başın hemen üstü; ekran kenarına taşmasın.
        let wx = walker.presentation()?.position.x ?? walker.position.x
        let half = w / 2 + 4, W = window.frame.width
        let shift = min(max(wx, half), max(half, W - half)) - wx
        bubble.position = CGPoint(x: spriteWidth / 2 + shift, y: sizePt * CGFloat(karakter?.basUstu ?? 0.63))
        bubbleText.string = attr
        bubbleText.frame = CGRect(x: padX, y: tail + padY - 1, width: ceil(ts.width), height: ceil(ts.height))
        CATransaction.commit()
        bubble.opacity = 1
        bubbleToken += 1
        bubbleSticky = duration == nil
        if let duration {
            let token = bubbleToken
            DispatchQueue.main.asyncAfter(deadline: .now() + duration) { [weak self] in
                guard let self, self.bubbleToken == token else { return }
                self.hideBubble()
            }
        }
    }

    func hideBubble() {
        bubbleToken += 1
        bubbleSticky = false
        bubble.opacity = 0
    }

    func sayForState(_ state: String, wasAsleep: Bool) {
        if bubbleSticky { hideBubble() }
        if karakter != nil {
            // "thinking" sık geldiği için ara sıra söylenir.
            if state == "thinking", !wasAsleep, Double.random(in: 0...1) > 0.25 { return }
            if let r = replik(state) { say(r, for: state == "question" || state == "permission" ? nil : 3) }
            return
        }
        switch state {
        case "done": say(["Bitti!", "Tamamdır!", "İş bitti!"].randomElement()!, for: 3)
        case "question": say("Sana bir soru var!", for: nil)
        case "permission": say("İzin lazım!", for: nil)
        case "tool_failure": say("Hay aksi…", for: 2.2)
        case "auth_success": say("Hoş geldin!", for: 2.5)
        case "subagent_running": say("Yardımcılar iş başında", for: 2.5)
        case "thinking" where wasAsleep: say("Uyandım!", for: 2)
        default: break
        }
    }

    func sayForShow(_ name: String) {
        if karakter != nil {
            guard let r = replik(name) else { return }
            let gen = generation
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { [weak self] in
                guard let self, self.generation == gen else { return }
                self.say(r, for: 2.4)
            }
            return
        }
        let lines: [String: (String, Double)] = [
            "gag-force-stone": ("Gel buraya, taş…", 2.4), "gag-force-cookie": ("Kurabiye zamanı!", 2.2),
            "gag-force": ("Hmm…", 1.6), "gag-cookie": ("Nom nom", 1.8), "gag-soup": ("Çorba!", 1.6), "gag-coffee": ("Çorba!", 1.6),
        ]
        if let (text, delay) = lines[name] {
            let gen = generation
            DispatchQueue.main.asyncAfter(deadline: .now() + delay) { [weak self] in
                guard let self, self.generation == gen else { return }
                self.say(text, for: 2.2)
            }
        }
    }

}

// MARK: - Başlat

let manifest = loadManifest(options.framesDir)
let app = NSApplication.shared
app.setActivationPolicy(.accessory)
let controller = Controller(manifest: manifest, framesDir: options.framesDir,
                            karakterDir: options.karakterDir ?? options.framesDir.deletingLastPathComponent().appendingPathComponent("karakterler"))
app.delegate = controller
log("kareler: \(options.framesDir.path) (\(manifest.states.count) durum)")
app.run()
