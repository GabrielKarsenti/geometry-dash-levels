import Cocoa
import CoreMedia
import ScreenCaptureKit
import CoreGraphics
// No stream. Only inspect the top progress stripe and report a numerical length.
@main struct HUD {
static func main() async {do {try await watch()} catch {fputs("GD screenshot unavailable\n",stderr); exit(2)}}
@MainActor static func watch() async throws {
    _ = NSApplication.shared
    guard let app=NSRunningApplication.runningApplications(withBundleIdentifier:"com.robtop.geometrydashmac").first(where:{$0.bundleURL?.path.contains("steamapps/common/")==true}),app.isActive else {exit(1)}
    let env=try await SCShareableContent.excludingDesktopWindows(true,onScreenWindowsOnly:true)
    guard let w=env.windows.first(where:{$0.owningApplication?.processID==app.processIdentifier && $0.frame.height>450}) else{exit(2)}
    let filter=SCContentFilter(desktopIndependentWindow:w)
    let cfg=SCStreamConfiguration()
    cfg.width=813
    cfg.height=542
    cfg.showsCursor=false
    cfg.ignoreShadowsSingleWindow=true
    cfg.pixelFormat=kCVPixelFormatType_32BGRA
    let cs=CGColorSpace(name:CGColorSpace.sRGB)!
    let ctx=CGContext(data:nil,width:813,height:542,bitsPerComponent:8,bytesPerRow:813*4,space:cs,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
    let clock=CMClockGetHostTimeClock()
    func seconds()->Double{CMClockGetTime(clock).seconds}
    func writeStill(_ im:CGImage,_ path:String){
        try? NSBitmapImageRep(cgImage:im).representation(using:.png,properties:[:])?.write(to:URL(fileURLWithPath:path),options:.atomic)
    }
    let args=CommandLine.arguments
    let diagnostic = ProcessInfo.processInfo.environment["DENSE_HUD"] == "1"
    var best=0, rising=0
    var first:CGImage?,latest:CGImage?
    var pivot=0.0,pt=0.0,lt=0.0
    var playStart=0.0
    var running=true
    var reference=0.0
    var inspect=args.dropFirst(2).compactMap {Double($0)}.sorted()
    let start=seconds()
    while seconds()-start < 96 && app.isActive && running {
        guard let front = NSWorkspace.shared.frontmostApplication, front.processIdentifier==app.processIdentifier else{break}
        let t=seconds()
        let im=try await SCScreenshotManager.captureImage(contentFilter:filter,configuration:cfg)
        ctx.draw(im,in:CGRect(x:0,y:0,width:813,height:542))
        let p=ctx.data!.assumingMemoryBound(to:UInt8.self)
        // Only the red run anchored at the left edge belongs to the
        // progress meter. Colored portal particles can overlay this area.
        var bar=0
        var gap=0
        for x in 239...573{
            var bright=0
            for y in 26...32{
                let k=(y*813+x)*4
                if p[k]>169 && p[k+1]<60 && p[k+2]<62 {bright+=1}
            }
            if bright>=4 {
                bar=x-238
                gap=0
            } else {
                gap+=1
                if gap>=7 {break}
            }
        }
        if bar>best+2 && best>0 && seconds()-pivot<0.32 {bar=best}
        let j=(29*813+240)*4
        let title=(64*813+400)*4
        let k=(29*813+404)*4
        let ui=Int(p[title])+Int(p[title+1])+Int(p[title+2])
        if args.count>1 && reference==0,let line=try? String(contentsOfFile:args[1]+"/events.txt",encoding:.utf8).split(separator:"\n").first,let t=Double(line.split(separator:" ").last!) { reference=t }
        let tm=(t+seconds())/2
        if args.count>1 && (reference==0 || tm-reference<0.68){bar=0}
        // Numeric altitude and count of the red/yellow player pixels only.
        var n=0, sy=0, sx=0
        if bar>=1 && bar<=330 {
            for y in 46...535 {
                for x in 268...300 {
                    let a=(813*y+x)*4
                    if p[a]>213 && p[a+2]<35 && (p[a+1]<36 || p[a+1]>138) {n+=1;sy+=y;sx+=x}
                }
            }
        }
        print(String(format:"%.6f %d %d %d %d %d %d %d %.2f %d %.1f",tm,bar,p[j],p[j+1],p[j+2],ui,p[k],Int((seconds()-t)*1000),Double(sy)/Double(max(1,n)),n,Double(sx)/Double(max(1,n))))
        fflush(stdout)
        if args.count<2 {writeStill(im,"checks/hudtest.png");break}
        if let beat=inspect.first,reference>0 && tm-reference >= beat*0.46875 {
            writeStill(im,args[1]+"/b"+String(beat)+".png")
            inspect.removeFirst()
        }
        if (bar<2 || (bar<7 && best>15)) && best>=3 && rising>=2 && tm-pivot>0.36 {
            if let a=first,let b=latest {
                writeStill(a,args[1]+"/approach.png")
                if lt>pt {writeStill(b,args[1]+"/contact.png")}
                print("RESET",best,pt,lt,tm)
                fflush(stdout)
                break
            }
        }
        if bar>=1 && playStart==0.0{playStart=tm}
        if bar>best{
            rising+=1
            best=bar
            pivot=tm
            first=im
            pt=tm
            latest=im
            lt=tm
        } else if bar==best && tm-pivot<0.59 {
            latest=im
            lt=tm
        }
        if tm-start>2.5 && (playStart==0 || tm-pivot>1.78){
            if let a=first, let b=latest {writeStill(a,args[1]+"/approach.png");writeStill(b,args[1]+"/contact.png")}
            print("STATIC",best,pt,lt,tm)
            fflush(stdout)
            running=false
        }
        try await Task.sleep(nanoseconds:diagnostic ? 205000000 : 415000000)
    }
}
}
