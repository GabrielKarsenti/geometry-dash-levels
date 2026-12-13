import Cocoa
import CoreGraphics
guard let game = NSRunningApplication.runningApplications(withBundleIdentifier:"com.robtop.geometrydashmac").first(where: { $0.bundleURL?.path.contains("steamapps/common/") == true }) else {print("game closed");exit(1)}
func delay(_ v:Double){ RunLoop.main.run(until:Date().addingTimeInterval(v)) }
if !game.isActive {game.activate(options:[]);delay(1.0)}
func window()->(CGRect,Int){
    let windows=CGWindowListCopyWindowInfo([.optionOnScreenOnly,.excludeDesktopElements],kCGNullWindowID) as! [[String:Any]]
    guard let win=windows.first(where: { ($0["kCGWindowOwnerPID"] as? Int)==Int(game.processIdentifier) && (($0["kCGWindowBounds"] as? [String:Any])?["Height"] as? Double ?? 0)>450 }), (win["kCGWindowOwnerPID"] as? Int)==Int(game.processIdentifier), let bounds=CGRect(dictionaryRepresentation:win["kCGWindowBounds"] as! CFDictionary), game.isActive else {print("no active game window");exit(1)}
    return (bounds,win["kCGWindowNumber"] as! Int)
}
for arg in CommandLine.arguments.dropFirst(){
    let (bounds,id)=window()
    if arg=="snap" {
        print(id)
    } else if arg=="esc" || arg=="quit" || arg=="space" {
        for down in [true,false] {
            let e=CGEvent(keyboardEventSource:nil,virtualKey:arg=="esc" ? 53 : (arg=="quit" ? 12 : 49),keyDown:down)!
            if arg=="quit"{e.flags = .maskCommand}
            e.post(tap:.cghidEventTap)
            delay(0.055)
        }
    } else if arg.contains(","){
        let coords=arg.split(separator:",").map{Double($0)!}
        guard abs(bounds.height/bounds.width-0.666)<0.012 else{exit(4)}
        let pos=CGPoint(x:bounds.minX+coords[0]*bounds.width/813,y:bounds.minY+coords[1]*bounds.width/813)
        guard bounds.contains(pos),game.isActive,NSWorkspace.shared.frontmostApplication?.processIdentifier==game.processIdentifier else {exit(2)}
        let all=CGWindowListCopyWindowInfo([.optionOnScreenOnly,.excludeDesktopElements],0) as! [[String:Any]]
        let w=all.first { d in (d["kCGWindowLayer"] as? Int)==0 && CGRect(dictionaryRepresentation:d["kCGWindowBounds"] as! CFDictionary)?.contains(pos)==true }
        guard w?["kCGWindowOwnerPID"] as? Int==Int(game.processIdentifier) else {exit(3)}
        for type in [CGEventType.mouseMoved,.leftMouseDown,.leftMouseUp] {
            CGEvent(mouseEventSource:nil,mouseType:type,mouseCursorPosition:pos,mouseButton:.left)?.post(tap:.cghidEventTap)
            delay(0.06)
        }
    } else {delay(Double(arg)!)}
}
