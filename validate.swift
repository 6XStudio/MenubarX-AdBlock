import Foundation
import WebKit

let file = CommandLine.arguments[1]
let json = try String(contentsOfFile: file, encoding: .utf8)
let directory = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
let store = WKContentRuleListStore(url: directory)!
store.compileContentRuleList(forIdentifier: "test", encodedContentRuleList: json) { list, error in
    try? FileManager.default.removeItem(at: directory)
    if let error = error { print(error) }
    exit(list == nil || error != nil ? 1 : 0)
}
DispatchQueue.main.asyncAfter(deadline: .now() + 180) { exit(2) }
RunLoop.main.run()
