import Cocoa
import ScreenCaptureKit
import CoreMedia
import CoreImage
import CoreGraphics
import AVFoundation

func clocktime() -> Double {return CMClockGetTime(CMClockGetHostTimeClock()).seconds}
func fail(_ s:String)->Never {print(s);exit(1)}

final class Recorder: NSObject, SCStreamOutput, SCStreamDelegate {
    let dir:URL
    let step:Double
    var last=0.0
    var ref=0.0
    var times=[String]()
    var sounds=[String]()
    var saved=0
    var byteCount=0
    var af:FileHandle?
    var ci=CIContext(options:[CIContextOption.cacheIntermediates:false])
    let srgb=CGColorSpace(name:CGColorSpace.sRGB)!
    init(_ url:URL, _ fps:Double, _ audio:Bool){
        dir=url
        step=1.0/fps
        if audio {
            let p=url.appendingPathComponent("game.f32")
            FileManager.default.createFile(atPath:p.path,contents:nil)
            af=try? FileHandle(forWritingTo:p)
        }
    }
    func stream(_ stream: SCStream,didStopWithError error: Error){print("capture stopped",error)}
    func stream(_ stream: SCStream,didOutputSampleBuffer buffer: CMSampleBuffer,of type: SCStreamOutputType){
        guard buffer.isValid else {return}
        let t=buffer.presentationTimeStamp.seconds
        if type == .audio,let af=af,let block=buffer.dataBuffer {
            let n=CMBlockBufferGetDataLength(block)
            var d=Data(count:n)
            let status=d.withUnsafeMutableBytes { p in
                CMBlockBufferCopyDataBytes(block,atOffset:0,dataLength:n,destination:p.baseAddress!)
            }
            if status == 0 {
                if sounds.isEmpty,let f=buffer.formatDescription,let fmt=CMAudioFormatDescriptionGetStreamBasicDescription(f) { print("Audio",fmt.pointee) }
                sounds.append(String(format:"%.7f %d %d %d",t,byteCount,n,buffer.numSamples))
                af.write(d)
                byteCount+=n
            }
            return
        }
        guard type == .screen, let img=buffer.imageBuffer else{return}
        if let attachments = CMSampleBufferGetSampleAttachmentsArray(buffer, createIfNecessary: false) as? [[SCStreamFrameInfo: Any]],let item=attachments.first,
          let raw = item[.status] as? Int, raw != SCFrameStatus.complete.rawValue {return}
        var file="-"
        if t>=last+step-0.002 {
            file=String(format:"%05d.jpg",saved)
            let info:[CIImageRepresentationOption:Any] = [CIImageRepresentationOption(rawValue:kCGImageDestinationLossyCompressionQuality as String):0.93]
            do {try ci.writeJPEGRepresentation(of:CIImage(cvPixelBuffer:img),to:dir.appendingPathComponent(file),colorSpace:srgb,options:info)}
            catch {print("write error",error)}
            saved+=1
            last=t
        }
        times.append(String(format:"%.7f %.7f %@",t,clocktime(),file))
    }
    func done()throws{
        try af?.close()
        try times.joined(separator:"\n").write(to:dir.appendingPathComponent("frames.log"),atomically:true,encoding:.utf8)
        try sounds.joined(separator:"\n").write(to:dir.appendingPathComponent("sound.log"),atomically:true,encoding:.utf8)
    }
}

@main struct Run {
    static func main() async throws {
        let activity=ProcessInfo.processInfo.beginActivity(options:[.userInitiated,.latencyCritical],reason:"Timing Geometry Dash editor playtests")
        defer { ProcessInfo.processInfo.endActivity(activity) }
        _ = NSApplication.shared
        _ = CGMainDisplayID()
        let args=CommandLine.arguments
        guard args.count>=5 else {fail("tape RUN DURATION FPS WIDTH [sound] [plan]")}
        let path=URL(fileURLWithPath:"runs/"+args[1],isDirectory:true)
        if FileManager.default.fileExists(atPath:path.path){fail("run name already in use")}
        let duration=Double(args[2])!,fps=Double(args[3])!,width=Int(args[4])!
        let sound=args.contains("sound")
        let plan=args.last!.hasSuffix(".plan") ? try String(contentsOfFile:args.last!,encoding:.utf8):""
        guard let app=NSRunningApplication.runningApplications(withBundleIdentifier:"com.robtop.geometrydashmac").first(where:{$0.bundleURL?.path.contains("steamapps/common/")==true}) else {fail("GD closed")}
        if !app.isActive {app.activate(options:[]);try await Task.sleep(nanoseconds:700000000)}
        let available=try await SCShareableContent.excludingDesktopWindows(true,onScreenWindowsOnly:true)
        guard let w=available.windows.first(where:{$0.owningApplication?.processID == app.processIdentifier && $0.frame.height>450}),app.isActive else {fail("GD window inactive")}
        let rect=w.frame
        let filter=SCContentFilter(desktopIndependentWindow:w)
        let conf=SCStreamConfiguration()
        conf.width=width
        conf.height=Int((Double(width)*rect.height/rect.width*0.5).rounded())*2
        conf.queueDepth=5
        conf.pixelFormat=kCVPixelFormatType_32BGRA
        conf.minimumFrameInterval=CMTime(value:1,timescale:120)
        conf.showsCursor=false
        conf.ignoreShadowsSingleWindow=true
        conf.capturesAudio=sound
        conf.captureMicrophone=false
        conf.sampleRate=48000
        conf.channelCount=1
        try FileManager.default.createDirectory(at:path,withIntermediateDirectories:false)
        let rec=Recorder(path,fps,sound)
        let stream=SCStream(filter:filter,configuration:conf,delegate:rec)
        let video=DispatchQueue(label:"tide.video",qos:.userInitiated),audio=DispatchQueue(label:"tide.audio",qos:.userInitiated)
        try stream.addStreamOutput(rec,type:.screen,sampleHandlerQueue:video)
        if sound {try stream.addStreamOutput(rec,type:.audio,sampleHandlerQueue:audio)}
        try await stream.startCapture()
        try await Task.sleep(nanoseconds:400000000)
        let start=clocktime()+0.12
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
            let actual=clocktime()-start
            switch kind {
            case "down":key(49,true);down=true
            case "up":key(49,false);down=false
            case "esc","restart","pause":
                let k:CGKeyCode=kind=="esc" ? 53:(kind=="restart" ? 15:35)
                key(k,true)
                precise(start+at+0.035)
                key(k,false)
            case "move","press","release":
                let pt=CGPoint(x:rect.minX+Double(parts[2])!*rect.width/813,y:rect.minY+Double(parts[3])!*rect.width/813)
                guard rect.contains(pt), abs(rect.height/rect.width-0.666)<0.012 else{fail("outside GD")}
                let wins=CGWindowListCopyWindowInfo([.optionOnScreenOnly,.excludeDesktopElements],0) as! [[String:Any]]
                let owner=wins.first { d in (d["kCGWindowLayer"] as? Int)==0 && CGRect(dictionaryRepresentation:d["kCGWindowBounds"] as! CFDictionary)?.contains(pt)==true }
                guard owner?["kCGWindowOwnerPID"] as? Int==Int(app.processIdentifier),owner?["kCGWindowNumber"] as? UInt32==w.windowID else {fail("GD window has moved")}
                let type:CGEventType=kind=="move" ? .mouseMoved : (kind=="press" ? .leftMouseDown:.leftMouseUp)
                CGEvent(mouseEventSource:nil,mouseType:type,mouseCursorPosition:pt,mouseButton:.left)?.post(tap:.cghidEventTap)
            default:fail("bad action")
            }
            emitted.append(String(format:"%.7f %@",actual,String(line)))
        }
        if down{key(49,false)}
        let remaining=start+duration-clocktime()
        if remaining>0 {try await Task.sleep(nanoseconds:UInt64(remaining*1e9))}
        try await stream.stopCapture()
        video.sync{}
        audio.sync{}
        try rec.done()
        try ([String(format:"%.7f",start)]+emitted).joined(separator:"\n").write(to:path.appendingPathComponent("input.log"),atomically:true,encoding:.utf8)
        print("Recorded GD",args[1],rect,rec.times.count,"frames",rec.saved,"jpgs",rec.sounds.count,"audio blocks",emitted.count,"events")
    }
}
