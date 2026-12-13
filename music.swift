import Cocoa
import CoreGraphics
guard let game = NSRunningApplication.runningApplications(withBundleIdentifier:"com.robtop.geometrydashmac").first(where: { $0.bundleURL?.path.contains("steamapps/common/") == true }) else {print("game closed");exit(1)}
func delay(_ v:Double){ RunLoop.main.run(until:Date().addingTimeInterval(v)) }
guard game.isActive else {exit(9)}
func window()->(CGRect,Int){
    let windows=CGWindowListCopyWindowInfo([.optionOnScreenOnly,.excludeDesktopElements],kCGNullWindowID) as! [[String:Any]]
    guard let win=windows.first(where: { ($0["kCGWindowOwnerPID"] as? Int)==Int(game.processIdentifier) && (($0["kCGWindowBounds"] as? [String:Any])?["Height"] as? Double ?? 0)>450 }), (win["kCGWindowOwnerPID"] as? Int)==Int(game.processIdentifier), let bounds=CGRect(dictionaryRepresentation:win["kCGWindowBounds"] as! CFDictionary), game.isActive else {print("no active game window");exit(1)}
    return (bounds,win["kCGWindowNumber"] as! Int)
}

let (bounds,id)=window()
let from=Double(CommandLine.arguments[1])!
let to=Double(CommandLine.arguments[2])!
guard (120...364).contains(from),(116...212).contains(to),abs(bounds.height/bounds.width-0.666)<0.012 else {exit(9)}
func pt(_ x: Double)->CGPoint {return CGPoint(x:bounds.minX+x*bounds.width/813,y:bounds.minY+426*bounds.width/813)}
let all=CGWindowListCopyWindowInfo([.optionOnScreenOnly,.excludeDesktopElements],0) as! [[String:Any]]
for x in [from,to] {
    let w=all.first { d in (d["kCGWindowLayer"] as? Int)==0 && CGRect(dictionaryRepresentation:d["kCGWindowBounds"] as! CFDictionary)?.contains(pt(x))==true }
    guard w?["kCGWindowOwnerPID"] as? Int==Int(game.processIdentifier),w?["kCGWindowNumber"] as? Int==id else {exit(3)}
}
func send(_ x:Double,_ type:CGEventType){
    guard game.isActive && NSWorkspace.shared.frontmostApplication?.processIdentifier==game.processIdentifier else {
        CGEvent(mouseEventSource:nil,mouseType:.leftMouseUp,mouseCursorPosition:pt(x),mouseButton:.left)?.postToPid(game.processIdentifier)
        exit(4)
    }
    CGEvent(mouseEventSource:nil,mouseType:type,mouseCursorPosition:pt(x),mouseButton:.left)?.post(tap:.cghidEventTap)
    delay(0.024)
}
send(from,.mouseMoved)
send(from,.leftMouseDown)
for i in 1...12 {send(from+(to-from)*Double(i)/12,.leftMouseDragged)}
send(to,.leftMouseUp)
