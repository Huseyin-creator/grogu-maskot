import AppKit
let a = CommandLine.arguments
if a[1] == "gonder" {
    DistributedNotificationCenter.default().postNotificationName(Notification.Name("com.huseyin.grogu.play"), object: a[2], userInfo: nil, deliverImmediately: true)
    RunLoop.main.run(until: Date().addingTimeInterval(0.1))
} else {
    let l = CGWindowListCopyWindowInfo([.optionAll], kCGNullWindowID) as! [[String: Any]]
    for w in l where (w[kCGWindowOwnerName as String] as? String) == "GroguOverlay" {
        let b = w[kCGWindowBounds as String] as! [String: Any]
        if (b["Width"] as! Double) > 600 { print(w[kCGWindowNumber as String]!) ; break }
    }
}
