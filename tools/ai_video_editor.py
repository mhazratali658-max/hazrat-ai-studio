#!/usr/bin/env python3
"""
Free AI Video Editor v2 - 100% free, offline, no API key. Needs: ffmpeg + Python 3
EDITING
  silence   in.mp4 out.mp4          cut silent parts (jump-cut)
  scenes    in.mp4                  list scene-change timestamps
  split     in.mp4 outdir 60        split every N seconds
  merge     list.txt out.mp4        merge videos (one path per line in list.txt)
  trim      in.mp4 out.mp4 10 30    keep 10s..30s
REFRAME / RESIZE
  shorts    in.mp4 out.mp4          9:16 vertical 1080x1920 (Shorts/Reels/TikTok)
  square    in.mp4 out.mp4          1:1 1080x1080 (Instagram post)
  portrait  in.mp4 out.mp4          4:5 1080x1350
  blurpad   in.mp4 out.mp4          fit into 9:16 with blurred background (no crop loss)
  compress  in.mp4 out.mp4 [crf]    smaller file for upload (default crf 28)
AUDIO
  loud      in.mp4 out.mp4          normalize to -14 LUFS (social standard)
  denoise   in.mp4 out.mp4          remove background noise
  voice     in.mp4 out.mp4          voice enhance: denoise + EQ + loudness
  extract   in.mp4 out.mp3          extract audio only
  music     in.mp4 out.mp4 bg.mp3   add background music (loop, fade out, low volume)
LOOK
  color     in.mp4 out.mp4 preset   vivid|warm|cool|bw|cinematic|bright
  speed     in.mp4 out.mp4 2        0.5 / 2 etc (audio pitch kept)
  reverse   in.mp4 out.mp4
  flip      in.mp4 out.mp4 h|v
  stabilize in.mp4 out.mp4          camera shake removal (vidstab, 2-pass)
  gif       in.mp4 out.gif [start] [seconds]
TEXT / IMAGE
  title     in.mp4 out.mp4 "Text"
  subs      in.mp4 out.mp4 file.srt burn subtitles
  captions  in.mp4 out.mp4          auto captions via free Whisper (pip install openai-whisper)
  watermark in.mp4 out.mp4 logo.png bottom-right overlay
  thumb     in.mp4 out.jpg [sec]
  image2video photo.jpg out.mp4 [sec]  Ken Burns zoom video from a photo
"""
import subprocess, sys, re, os, json, shlex
def run(cmd, quiet=False):
    if not quiet: print("+", " ".join(shlex.quote(c) for c in cmd))
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0: print(r.stderr[-2500:]); sys.exit(1)
    return r
def probe(p):
    return json.loads(run(["ffprobe","-v","quiet","-print_format","json","-show_format","-show_streams",p],True).stdout)
def dur(p): return float(probe(p)["format"]["duration"])
def ff(inp,out,vf=None,af=None,extra=None):
    c=["ffmpeg","-y","-i",inp]
    if vf: c+=["-vf",vf]
    if af: c+=["-af",af]
    if extra: c+=extra
    c+=[out]; run(c)
COLORS={"vivid":"eq=saturation=1.4:contrast=1.1","warm":"colorbalance=rs=.15:gs=.05:bs=-.15,eq=saturation=1.15",
"cool":"colorbalance=rs=-.1:bs=.15","bw":"hue=s=0,eq=contrast=1.1","cinematic":"eq=contrast=1.15:saturation=.85,curves=all='0/0.05 0.5/0.5 1/0.95'","bright":"eq=brightness=0.08:saturation=1.1"}
def main():
    a=sys.argv
    if len(a)<3: print(__doc__); return
    cmd,inp=a[1],a[2]; out=a[3] if len(a)>3 else None; x=a[4] if len(a)>4 else None; y=a[5] if len(a)>5 else None
    if cmd=="shorts": ff(inp,out,"crop=ih*9/16:ih,scale=1080:1920,setsar=1",extra=["-c:a","copy"])
    elif cmd=="square": ff(inp,out,"crop=min(iw\\,ih):min(iw\\,ih),scale=1080:1080,setsar=1",extra=["-c:a","copy"])
    elif cmd=="portrait": ff(inp,out,"crop=ih*4/5:ih,scale=1080:1350,setsar=1",extra=["-c:a","copy"])
    elif cmd=="blurpad": ff(inp,out,"split[a][b];[a]scale=1080:1920,gblur=sigma=40[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1",extra=["-c:a","copy"]) if False else run(["ffmpeg","-y","-i",inp,"-filter_complex","split[a][b];[a]scale=1080:1920,gblur=sigma=40[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1","-c:a","copy",out])
    elif cmd=="compress": ff(inp,out,extra=["-vcodec","libx264","-crf",x or "28","-preset","medium","-acodec","aac","-b:a","128k"])
    elif cmd=="loud": ff(inp,out,af="loudnorm=I=-14:TP=-1:LRA=11",extra=["-c:v","copy"])
    elif cmd=="denoise": ff(inp,out,af="afftdn=nf=-25",extra=["-c:v","copy"])
    elif cmd=="voice": ff(inp,out,af="afftdn=nf=-25,highpass=f=80,equalizer=f=3000:width_type=o:width=2:g=4,loudnorm=I=-14:TP=-1:LRA=11",extra=["-c:v","copy"])
    elif cmd=="extract": run(["ffmpeg","-y","-i",inp,"-vn","-codec:a","libmp3lame","-q:a","2",out])
    elif cmd=="music":
        d=dur(inp); run(["ffmpeg","-y","-i",inp,"-stream_loop","-1","-i",x,"-filter_complex",f"[1:a]volume=0.18,afade=t=out:st={max(d-3,0)}:d=3[bg];[0:a][bg]amix=inputs=2:duration=first[a]","-map","0:v","-map","[a]","-c:v","copy","-shortest",out])
    elif cmd=="color": ff(inp,out,COLORS.get(x,"vivid"),extra=["-c:a","copy"])
    elif cmd=="speed":
        f=float(x or "2"); at=",".join(f"atempo={min(max(f,0.5),2.0)}" for _ in range(int(abs(__import__('math').log(f,2)))//1+1)) if f not in (0.5,1,2) else f"atempo={f}"
        ff(inp,out,f"setpts={1/f}*PTS",af=f"atempo={f}" if 0.5<=f<=2 else "atempo=2.0,atempo="+str(f/2))
    elif cmd=="reverse": ff(inp,out,"reverse",af="areverse")
    elif cmd=="flip": ff(inp,out,"hflip" if (x or "h")=="h" else "vflip",extra=["-c:a","copy"])
    elif cmd=="gif": run(["ffmpeg","-y","-ss",x or "0","-i",inp,"-t",y or "5","-vf","fps=15,scale=480:-1:flags=lanczos","-loop","0",out])
    elif cmd=="trim": run(["ffmpeg","-y","-ss",x,"-to",y,"-i",inp,"-c","copy",out])
    elif cmd=="title":
        t=(x or "").replace(":","\\:").replace("'","")
        ff(inp,out,f"drawtext=text='{t}':fontsize=48:fontcolor=white:borderw=2:bordercolor=black:x=(w-text_w)/2:y=40",extra=["-c:a","copy"])
    elif cmd=="subs": ff(inp,out,f"subtitles={x}:force_style='FontSize=22,PrimaryColour=&HFFFFFF,OutlineColour=&H80000000,BorderStyle=3'",extra=["-c:a","copy"])
    elif cmd=="thumb": run(["ffmpeg","-y","-ss",x or "3","-i",inp,"-frames:v","1",out])
    elif cmd=="watermark": run(["ffmpeg","-y","-i",inp,"-i",x,"-filter_complex","[1:v]scale=iw*0.18:-1[wm];[0:v][wm]overlay=W-w-20:H-h-20","-c:a","copy",out])
    elif cmd=="image2video": run(["ffmpeg","-y","-loop","1","-i",inp,"-vf","zoompan=z='min(zoom+0.0015,1.5)':d="+str(int(float(x or "5")*25))+":s=1080x1920","-t",x or "5","-pix_fmt","yuv420p",out])
    elif cmd=="stabilize":
        run(["ffmpeg","-y","-i",inp,"-vf","vidstabdetect=shakiness=5:accuracy=15","-f","null","-"])
        ff(inp,out,"vidstabtransform=smoothing=30,unsharp=5:5:0.8:3:3:0.4",extra=["-c:a","copy"]); os.path.exists("transforms.trf") and os.remove("transforms.trf")
    elif cmd=="split":
        os.makedirs(out,exist_ok=True); run(["ffmpeg","-y","-i",inp,"-c","copy","-f","segment","-segment_time",x or "60","-reset_timestamps","1",os.path.join(out,"part%03d.mp4")])
    elif cmd=="merge":
        lines=[l.strip() for l in open(inp) if l.strip()]; lst="merge_list.txt"
        open(lst,"w").write("\n".join(f"file '{os.path.abspath(l)}'" for l in lines))
        run(["ffmpeg","-y","-f","concat","-safe","0","-i",lst,"-c","copy",out]); os.remove(lst)
    elif cmd=="scenes":
        r=subprocess.run(["ffmpeg","-i",inp,"-vf","select='gt(scene,0.4)',showinfo","-f","null","-"],capture_output=True,text=True)
        times=re.findall(r"pts_time:([\d.]+)",r.stderr); print("Scene changes at (seconds):",", ".join(times) or "none"); return
    elif cmd=="silence":
        r=subprocess.run(["ffmpeg","-i",inp,"-af","silencedetect=noise=-30dB:d=0.6","-f","null","-"],capture_output=True,text=True)
        st=[float(v) for v in re.findall(r"silence_start: ([\d.]+)",r.stderr)]; en=[float(v) for v in re.findall(r"silence_end: ([\d.]+)",r.stderr)]
        total=dur(inp)
        if not st: print("No silence found"); ff(inp,out,extra=["-c","copy"]); return
        keeps=[]; last=0.0
        for s,e in zip(st,en):
            if s>last: keeps.append((last,s))
            last=max(last,e)
        if last<total: keeps.append((last,total))
        fc=""; lab=""
        for i,(s,e) in enumerate(keeps): fc+=f"[0:v]trim=start={s}:end={e},setpts=PTS-STARTPTS[v{i}];[0:a]atrim=start={s}:end={e},asetpts=PTS-STARTPTS[a{i}];"; lab+=f"[v{i}][a{i}]"
        run(["ffmpeg","-y","-i",inp,"-filter_complex",fc+f"{lab}concat=n={len(keeps)}:v=1:a=1[ov][oa]","-map","[ov]","-map","[oa]",out]); print(f"{total:.1f}s -> {dur(out):.1f}s")
    elif cmd=="captions":
        sys.argv=[sys.argv[0],inp,"captions.srt"]; import auto_captions; auto_captions.main()
        ff(inp,out,"subtitles=captions.srt:force_style='FontSize=22,PrimaryColour=&HFFFFFF,OutlineColour=&H80000000,BorderStyle=3'",extra=["-c:a","copy"])
    else: print(__doc__); return
    print("Done:", out)
if __name__=="__main__": main()
