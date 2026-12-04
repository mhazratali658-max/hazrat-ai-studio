#!/usr/bin/env python3
"""Free voiceover from text. Offline: ffmpeg flite voice. Online (nicer voice,
still free): pip install edge-tts  -> auto-used when available.
Usage: python3 voiceover.py "Hello world" out.mp3  |  python3 voiceover.py --file script.txt out.mp3"""
import subprocess, sys, os, asyncio
def flite(text,out):
    safe=text.replace("'","")
    r=subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i",f"flite=text='{safe}':voice=slt",out])
    if r.returncode: print("flite failed"); sys.exit(1)
def main():
    args=sys.argv[1:]
    if "--file" in args: i=args.index("--file"); text=open(args[i+1]).read(); out=args[i+2]
    else: text, out = args[0], args[1]
    try:
        import edge_tts
        async def go(): await edge_tts.Communicate(text,"en-US-AriaNeural").save(out)
        asyncio.run(go()); print("Voiceover (edge-tts):", out)
    except ImportError:
        flite(text,out); print("Voiceover (offline flite):", out, "| Tip: pip install edge-tts for a natural voice")
if __name__=="__main__": main()
