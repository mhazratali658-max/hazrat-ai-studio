#!/usr/bin/env python3
"""Prompt -> Video (free, offline). শুধু প্রম্পট লিখলেই ন্যারেশনসহ ভিডিও তৈরি।
How it works: prompt is split into scenes (sentences). Each scene gets an
animated gradient background, on-screen text, and a free offline voiceover
(ffmpeg flite TTS). Scenes are joined into one MP4. No GPU, no API key, no cost.
Usage:
  python3 prompt_to_video.py "A cat explores a rainy city. It finds a warm cafe. Everyone smiles."
  python3 prompt_to_video.py --file story.txt --out my_video.mp4 --vertical
For real AI-generated footage (animals, people, places moving), use the free
GPU notebook TextToVideo_Colab.ipynb or text_to_video.py with your own endpoint."""
import subprocess, sys, os, re, json, textwrap, argparse
def run(cmd):
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode!=0: print(r.stderr[-2000:]); sys.exit(1)
    return r
def dur(p):
    r=run(["ffprobe","-v","quiet","-print_format","json","-show_format",p]); return float(json.loads(r.stdout)["format"]["duration"])
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("prompt",nargs="?"); ap.add_argument("--file"); ap.add_argument("--out",default="prompt_video.mp4"); ap.add_argument("--vertical",action="store_true"); ap.add_argument("--voice",default="slt")
    a=ap.parse_args(); text=open(a.file).read() if a.file else (a.prompt or input("Prompt: "))
    scenes=[s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    W,H=(1080,1920) if a.vertical else (1280,720); tmp="p2v_tmp"; os.makedirs(tmp,exist_ok=True); parts=[]
    for i,scene in enumerate(scenes):
        safe=scene.replace("'","").replace(":"," ")
        wav=f"{tmp}/s{i}.wav"; run(["ffmpeg","-y","-v","error","-f","lavfi","-i",f"flite=text='{safe}':voice={a.voice}",wav])
        d=max(dur(wav)+0.4,2.0); txt=f"{tmp}/s{i}.txt"; open(txt,"w").write("\n".join(textwrap.wrap(scene,38)))
        out=f"{tmp}/s{i}.mp4"
        run(["ffmpeg","-y","-v","error","-f","lavfi","-i",f"gradients=s={W}x{H}:r=25:d={d}:seed={i*13+3}","-i",wav,
             "-vf",f"drawtext=textfile={txt}:fontsize={44 if a.vertical else 40}:fontcolor=white:borderw=2:bordercolor=black:line_spacing=12:x=(w-text_w)/2:y=(h-text_h)/2",
             "-c:v","libx264","-c:a","aac","-shortest",out]); parts.append(out); print(f"Scene {i+1}/{len(scenes)} done ({d:.1f}s)")
    lst=f"{tmp}/list.txt"; open(lst,"w").write("\n".join(f"file '{os.path.abspath(p)}'" for p in parts))
    run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",lst,"-c:v","libx264","-c:a","aac",a.out])
    print("Video ready:", a.out, f"({dur(a.out):.1f}s, {len(scenes)} scenes)")
if __name__=="__main__": main()
