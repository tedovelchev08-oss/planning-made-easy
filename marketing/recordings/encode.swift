// Turns a folder of screencast frames (JPEGs + times.json) into an H.264 MP4 at a
// constant frame rate, holding each frame until the next one arrives.
//   swift encode.swift <framesDir> <out.mp4> [fps] [width height]
// Every frame is scaled to width x height (default 1080x1920): a screencast's
// first frames can arrive smaller than the rest.
// macOS only (AVFoundation); used by record.mjs.
import AVFoundation
import CoreGraphics
import Foundation
import ImageIO

struct Frame: Decodable { let f: String; let t: Double }
struct Index: Decodable { let frames: [Frame]; let tail: Double }

let args = CommandLine.arguments
guard args.count >= 3 else { fputs("usage: encode.swift <framesDir> <out.mp4> [fps] [width height]\n", stderr); exit(1) }
let dir = URL(fileURLWithPath: args[1])
let out = URL(fileURLWithPath: args[2])
let fps = Int32(args.count > 3 ? Int(args[3]) ?? 30 : 30)

let index = try JSONDecoder().decode(Index.self, from: Data(contentsOf: dir.appendingPathComponent("times.json")))
guard !index.frames.isEmpty else { fputs("no frames\n", stderr); exit(1) }

func load(_ name: String) -> CGImage {
  let src = CGImageSourceCreateWithURL(dir.appendingPathComponent(name) as CFURL, nil)!
  return CGImageSourceCreateImageAtIndex(src, 0, nil)!
}

let width = args.count > 5 ? Int(args[4]) ?? 1080 : 1080
let height = args.count > 5 ? Int(args[5]) ?? 1920 : 1920

try? FileManager.default.removeItem(at: out)
let writer = try AVAssetWriter(outputURL: out, fileType: .mp4)
let input = AVAssetWriterInput(mediaType: .video, outputSettings: [
  AVVideoCodecKey: AVVideoCodecType.h264,
  AVVideoWidthKey: width,
  AVVideoHeightKey: height,
  AVVideoCompressionPropertiesKey: [
    AVVideoAverageBitRateKey: 10_000_000,
    AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel,
    AVVideoExpectedSourceFrameRateKey: fps,
  ],
])
input.expectsMediaDataInRealTime = false
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: [
  kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32ARGB,
  kCVPixelBufferWidthKey as String: width,
  kCVPixelBufferHeightKey as String: height,
])
writer.add(input)
writer.startWriting()
writer.startSession(atSourceTime: .zero)

func buffer(for image: CGImage) -> CVPixelBuffer {
  var pb: CVPixelBuffer?
  CVPixelBufferPoolCreatePixelBuffer(nil, adaptor.pixelBufferPool!, &pb)
  let buf = pb!
  CVPixelBufferLockBaseAddress(buf, [])
  let ctx = CGContext(data: CVPixelBufferGetBaseAddress(buf), width: width, height: height, bitsPerComponent: 8,
                      bytesPerRow: CVPixelBufferGetBytesPerRow(buf), space: CGColorSpaceCreateDeviceRGB(),
                      bitmapInfo: CGImageAlphaInfo.noneSkipFirst.rawValue)!
  ctx.interpolationQuality = .high
  ctx.draw(image, in: CGRect(x: 0, y: 0, width: width, height: height))
  CVPixelBufferUnlockBaseAddress(buf, [])
  return buf
}

let duration = (index.frames.last!.t) + index.tail
let total = Int((duration * Double(fps)).rounded(.up))
var cursor = 0
var current: (name: String, buf: CVPixelBuffer)? = nil
for k in 0..<total {
  let time = Double(k) / Double(fps)
  while cursor + 1 < index.frames.count && index.frames[cursor + 1].t <= time { cursor += 1 }
  let name = index.frames[cursor].f
  if current?.name != name { current = (name, buffer(for: load(name))) }
  while !input.isReadyForMoreMediaData { usleep(2000) }
  adaptor.append(current!.buf, withPresentationTime: CMTime(value: CMTimeValue(k), timescale: fps))
}
input.markAsFinished()
let done = DispatchSemaphore(value: 0)
writer.finishWriting { done.signal() }
done.wait()
if writer.status != .completed { fputs("encoding failed: \(String(describing: writer.error))\n", stderr); exit(1) }
