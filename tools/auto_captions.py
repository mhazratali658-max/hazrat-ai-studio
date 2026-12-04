#!/usr/bin/env python3
"""Free offline auto-captions with OpenAI Whisper (open-source).
Install once:  pip install openai-whisper     (also needs ffmpeg)
Usage: python3 auto_captions.py video.mp4 [out.srt] [model] [language]
  model: tiny|base|small|medium  (small = good balance, free, runs on CPU)
  add --translate as last arg to translate speech to English captions.
Outputs .srt and .vtt side by side."""
import sys, os
def ts(t):
    h=int(t//3600); m=int(t%3600//60); s=int(t%60); ms=int(round((t-int(t))*1000))
    return f"{h:02}:{m:02}:{s:02},{ms:03}", f"{h:02}:{m:02}:{s:02}.{ms:03}"
def main():
    args=[a for a in sys.argv[1:] if a!="--translate"]; translate="--translate" in sys.argv
    if not args: print(__doc__); return
    video=args[0]; out=args[1] if len(args)>1 else os.path.splitext(video)[0]+".srt"
    model_name=args[2] if len(args)>2 else "small"; lang=args[3] if len(args)>3 else None
    try: import whisper
    except ImportError: print("Whisper not installed. Run: pip install openai-whisper"); sys.exit(2)
    model=whisper.load_model(model_name)
    res=model.transcribe(video, language=lang, task="translate" if translate else "transcribe")
    vtt= os.path.splitext(out)[0]+".vtt"
    with open(out,"w",encoding="utf-8") as fs, open(vtt,"w",encoding="utf-8") as fv:
        fv.write("WEBVTT\n\n")
        for i,seg in enumerate(res["segments"],1):
            s,e=ts(seg["start"]),ts(seg["end"]); text=seg["text"].strip()
            fs.write(f"{i}\n{s[0]} --> {e[0]}\n{text}\n\n"); fv.write(f"{s[1]} --> {e[1]}\n{text}\n\n")
    print("Captions saved:", out, "and", vtt, "| language:", res.get("language"))
if __name__=="__main__": main()
