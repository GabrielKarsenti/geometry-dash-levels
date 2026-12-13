import Cocoa
import CoreMedia
import CoreGraphics
func clocktime() -> Double {return CMClockGetTime(CMClockGetHostTimeClock()).seconds}
func fail(_ s:String)->Never {print(s);exit(1)}
@main struct Clicks {
    static func main() throws {
        let activity=ProcessInfo.processInfo.beginActivity(options:[.userInitiated,.latencyCritical],reason:"Normal playtest for TideGlass Layout")
        defer { ProcessInfo.processInfo.endActivity(activity) }
        _ = NSApplication.shared
        let plan=try String(contentsOfFile:CommandLine.arguments[1],encoding:.utf8)
        guard let app=NSRunningApplication.runningApplications(withBundleIdentifier:"com.robtop.geometrydashmac").first(where:{$0.bundleURL?.path.contains("steamapps/common/")==true}),app.isActive else {fail("GD inactive")}
        let all=CGWindowListCopyWindowInfo([.optionOnScreenOnly,.excludeDesktopElements],0) as! [[String:Any]]
        guard let win=all.first(where: { ($0["kCGWindowOwnerPID"] as? Int)==Int(app.processIdentifier) && (($0["kCGWindowBounds"] as? [String:Any])?["Height"] as? Double ?? 0)>450 }),let rect=CGRect(dictionaryRepresentation:win["kCGWindowBounds"] as! CFDictionary) else{fail("no window")}
        let wid=win["kCGWindowNumber"] as! UInt32
        let duration=92.0
        var held:CGPoint?=nil
        defer {
            if let pt=held {
                CGEvent(mouseEventSource:nil,mouseType:.leftMouseUp,mouseCursorPosition:pt,mouseButton:.left)?.postToPid(app.processIdentifier)
            }
        }
        let start=clocktime()+0.12
        let path=CommandLine.arguments[2]+"/stop"
        func stopped()->Bool {return FileManager.default.fileExists(atPath:path)}
        print("start",start)
        fflush(stdout)
        var emitted=[String]()
        var down=false
        func key(_ code:CGKeyCode,_ state:Bool) {
            if let ev=CGEvent(keyboardEventSource:nil,virtualKey:code,keyDown:state){
                ev.flags=[]
                ev.postToPid(app.processIdentifier)
            }
        }
        func precise(_ target:Double) {
            var remaining = target-clocktime()
            while remaining>0.0015{
                if stopped(){return}
                usleep(UInt32(min(0.010,remaining-0.001)*1000000))
                remaining=target-clocktime()
            }
            while clocktime()<target {}
        }
        for line in plan.split(separator:"\n") {
            let parts=line.split(separator:" ")
            if parts.count<2 || line.first=="#" {continue}
            let at=Double(parts[0])!,kind=parts[1]
            if at>duration{break}
            precise(start+at)
            guard app.isActive && !app.isTerminated && NSWorkspace.shared.frontmostApplication?.processIdentifier==app.processIdentifier else { print("foreground changed, stopping input");break }
            if stopped(){print("reset detected");break}
            let actual=clocktime()-start
            switch kind {
            case "down":key(49,true);down=true
            case "up":key(49,false);down=false
            case "esc":
                let k:CGKeyCode=53
                key(k,true)
                precise(start+at+0.035)
                key(k,false)
            case "move","press","release":
                let pt=CGPoint(x:rect.minX+Double(parts[2])!*rect.width/813,y:rect.minY+Double(parts[3])!*rect.width/813)
                guard rect.contains(pt), abs(rect.height/rect.width-0.666)<0.012 else{fail("outside GD")}
                let wins=CGWindowListCopyWindowInfo([.optionOnScreenOnly,.excludeDesktopElements],0) as! [[String:Any]]
                let owner=wins.first { d in (d["kCGWindowLayer"] as? Int)==0 && CGRect(dictionaryRepresentation:d["kCGWindowBounds"] as! CFDictionary)?.contains(pt)==true }
                guard owner?["kCGWindowOwnerPID"] as? Int==Int(app.processIdentifier),owner?["kCGWindowNumber"] as? UInt32==wid else {fail("window changed")}
                let type:CGEventType=kind=="move" ? .mouseMoved : (kind=="press" ? .leftMouseDown:.leftMouseUp)
                if kind=="press"{held=pt}
                if kind=="release"{held=nil}
                CGEvent(mouseEventSource:nil,mouseType:type,mouseCursorPosition:pt,mouseButton:.left)?.post(tap:.cghidEventTap)
            default:fail("bad action")
            }
            emitted.append(String(format:"%.7f %@",actual,String(line)))
            print(emitted.last!)
            fflush(stdout)
        }
        if down{key(49,false)}
        print("Inputs",emitted.count,"of",plan.split(separator:"\n").count)
    }
}
