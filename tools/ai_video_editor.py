#!/usr/bin/env python3
"""
Free AI Video Editor v1 - 100% free, offline, no API key
Features (ffmpeg-powered, rule/AI-assisted editing):
  shorts   : auto reframe to 9:16 vertical for YouTube Shorts / Reels / TikTok
  silence  : detect silent parts and cut them out (jump-cut style vlog edit)
  loud     : normalize audio loudness to -14 LUFS (social media standard)
  title    : burn a title text on the video
  thumb    : extract a thumbnail at a given second
  subs     : burn an .srt subtitle file into the video
Usage:
  python3 ai_video_editor.py shorts input.mp4 output.mp4
  python3 ai_video_editor.py silence input.mp4 output.mp4
  python3 ai_video_editor.py loud input.mp4 output.mp4
  python3 ai_video_editor.py title input.mp4 output.mp4 "My Title"
  python3 ai_video_editor.py thumb input.mp4 thumb.jpg 3
  python3 ai_video_editor.py subs input.mp4 output.mp4 subs.srt
Optional auto-captions (free, offline Whisper):
  pip install openai-whisper   # then:
  python3 ai_video_editor.py captions input.mp4 output.mp4
"""
import subprocess, sys, re, os, json, shlex

def run(cmd):
    print("+", " ".join(shlex.quote(c) for c in cmd))
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:]); sys.exit(1)
    return r

def probe(path):
    r = run(["ffprobe","-v","quiet","-print_format","json","-show_format","-show_streams",path])
    return json.loads(r.stdout)

def duration(path):
    return float(probe(path)["format"]["duration"])

def shorts(inp,out):
    # center-crop to 9:16, scale to 1080x1920
    run(["ffmpeg","-y","-i",inp,"-vf","crop=ih*9/16:ih,scale=1080:1920,setsar=1","-c:a","copy",out])

def loud(inp,out):
    run(["ffmpeg","-y","-i",inp,"-af","loudnorm=I=-14:TP=-1:LRA=11","-c:v","copy",out])

def title(inp,out,text):
    # drawtext (uses default font; escape colons)
    t = text.replace(":","\\:").replace("'","")
    run(["ffmpeg","-y","-i",inp,"-vf",f"drawtext=text='{t}':fontsize=48:fontcolor=white:borderw=2:bordercolor=black:x=(w-text_w)/2:y=40","-c:a","copy",out])

def thumb(inp,out,sec="3"):
    run(["ffmpeg","-y","-ss",str(sec),"-i",inp,"-frames:v","1",out])

def subs(inp,out,srt):
    run(["ffmpeg","-y","-i",inp,"-vf",f"subtitles={srt}:force_style='FontSize=22,PrimaryColour=&HFFFFFF,OutlineColour=&H80000000,BorderStyle=3'","-c:a","copy",out])

def detect_silence(inp, noise="-30dB", mindur=0.6):
    r = subprocess.run(["ffmpeg","-i",inp,"-af",f"silencedetect=noise={noise}:d={mindur}","-f","null","-"],capture_output=True,text=True)
    starts=[float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends=[float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(starts, ends))

def silence_cut(inp,out):
    total=duration(inp); sils=detect_silence(inp)
    if not sils:
        print("No silence found, copying file."); run(["ffmpeg","-y","-i",inp,"-c","copy",out]); return
    keeps=[]; last=0.0
    for s,e in sils:
        if s>last: keeps.append((last,s))
        last=max(last,e)
    if last<total: keeps.append((last,total))
    # build filter_complex trim/concat
    fc=""; labels=""
    for i,(a,b) in enumerate(keeps):
        fc+=f"[0:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS[a{i}];"
        labels+=f"[v{i}][a{i}]"
    fc+=f"{labels}concat=n={len(keeps)}:v=1:a=1[outv][outa]"
    run(["ffmpeg","-y","-i",inp,"-filter_complex",fc,"-map","[outv]","-map","[outa]",out])
    print(f"Removed {len(sils)} silent parts. {total:.1f}s -> {duration(out):.1f}s")

def captions(inp,out):
    try:
        import whisper  # openai-whisper, free & offline
    except ImportError:
        print("Auto-captions need Whisper (free):  pip install openai-whisper"); sys.exit(2)
    model=whisper.load_model("small")
    res=model.transcribe(inp)
    srt="captions.srt"
    def ts(t):
        h=int(t//3600); m=int(t%3600//60); s=int(t%60); ms=int((t-int(t))*1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"
    with open(srt,"w") as f:
        for i,seg in enumerate(res["segments"],1):
            f.write(f"{i}\n{ts(seg['start'])} --> {ts(seg['end'])}\n{seg['text'].strip()}\n\n")
    subs(inp,out,srt)

if __name__=="__main__":
    if len(sys.argv)<4: print(__doc__); sys.exit(1)
    cmd,inp,out=sys.argv[1],sys.argv[2],sys.argv[3]
    {"shorts":lambda:shorts(inp,out),"loud":lambda:loud(inp,out),"silence":lambda:silence_cut(inp,out),
     "thumb":lambda:thumb(inp,out,sys.argv[4] if len(sys.argv)>4 else "3"),
     "title":lambda:title(inp,out,sys.argv[4]),"subs":lambda:subs(inp,out,sys.argv[4]),
     "captions":lambda:captions(inp,out)}.get(cmd, lambda: print(__doc__))()
    print("Done:", out if os.path.exists(out) else inp)
