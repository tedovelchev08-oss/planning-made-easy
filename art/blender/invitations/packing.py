"""What every pack_*.py needs: pictures as webp, frames as a film a phone will play."""
import glob, os, subprocess


def save(im, out, name, q): im.save(os.path.join(out, name + ".webp"), quality=q, method=6)


def film(folder, n, path, crf=24, vf="", fps=24):
    """folder/000.jpg… as H.264, tagged bt709 so the still that follows has the same colours"""
    f = sorted(glob.glob(os.path.join(folder, "[0-9][0-9][0-9].jpg")))
    if len(f) < n: return print(os.path.basename(folder), "film not ready:", len(f), "of", n)
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(folder, "%03d.jpg"), "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-vf", "hqdn3d=1.5:1.5:5:5," + vf + "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", "-an", path], check=True)


def sizes(out):
    for f in sorted(os.listdir(out)): print(f, os.path.getsize(os.path.join(out, f)) // 1024, "KB")
