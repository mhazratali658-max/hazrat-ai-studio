#!/usr/bin/env python3
"""Free background removal (rembg, open-source AI). Install: pip install rembg onnxruntime
Image:  python3 bg_remove.py photo.jpg out.png
Video:  python3 bg_remove.py video.mp4 out.mp4 [bg hex color, default green 00FF00 for chroma]
Video mode extracts frames, removes each background, composites on the color, reassembles."""
import sys, os, subprocess
def img(inp,out):
    from rembg import remove
    open(out,"wb").write(remove(open(inp,"rb").read())); print("Saved:", out)
def video(inp,out,bg="00FF00"):
    from rembg import remove
    os.makedirs("bg_frames",exist_ok=True)
    subprocess.run(["ffmpeg","-y","-v","error","-i",inp,"bg_frames/f%05d.png"],check=True)
    frames=sorted(os.listdir("bg_frames"))
    for f in frames:
        p=f"bg_frames/{f}"; open(p,"wb").write(remove(open(p,"rb").read()))
    subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i",f"color=c=0x{bg}:s=1280x720","-i","bg_frames/f%05d.png","-filter_complex","[0][1]scale2ref[bg][fg];[bg][fg]overlay=0:0","-shortest","-c:a","copy",out],check=True)
    print("Saved:", out, "| note: output is 1280x720; edit scale2ref line for other sizes")
if __name__=="__main__":
    (video if sys.argv[1].lower().endswith((".mp4",".mov",".mkv")) else img)(sys.argv[1], sys.argv[2], *(sys.argv[3:] or []))
