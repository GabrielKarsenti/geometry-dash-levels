import Cocoa
import CoreGraphics
if let game=NSRunningApplication.runningApplications(withBundleIdentifier:"com.robtop.geometrydashmac").first(where:{$0.bundleURL?.path.contains("steamapps/common/")==true}){
print("GD active",game.isActive,"hidden",game.isHidden,"finished",game.isFinishedLaunching)
let windows=CGWindowListCopyWindowInfo([.optionOnScreenOnly,.excludeDesktopElements],kCGNullWindowID) as! [[String:Any]]
for (i,w) in windows.enumerated() where w["kCGWindowOwnerPID"] as? Int == Int(game.processIdentifier){
 guard let bounds = CGRect(dictionaryRepresentation:w["kCGWindowBounds"] as! CFDictionary) else {continue}
 print("GD window",i,w["kCGWindowNumber"]!,w["kCGWindowIsOnscreen"] ?? false,bounds)
}
}
