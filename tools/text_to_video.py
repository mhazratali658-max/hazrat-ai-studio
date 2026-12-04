#!/usr/bin/env python3
"""Real AI text-to-video via YOUR free hosted endpoint (Wan 2.1 / LTX / CogVideoX
on free Colab/Kaggle/HF Space). Set:
  export T2V_API_URL=https://your-endpoint/generate
  export T2V_API_KEY=...   (if your endpoint needs one)
Usage: python3 text_to_video.py "a drone flies over Dhaka at sunset" out.mp4
Sends {prompt, aspect_ratio, duration}; accepts replies shaped as
{video_url}, {output:[url]}, {url}, or a job {status_url} polled until done.
No endpoint? Run TextToVideo_Colab.ipynb on a free GPU instead, or use
prompt_to_video.py for an instant offline narrated video."""
import os, sys, json, time, urllib.request
def req(url, data=None, key=None):
    h={"Content-Type":"application/json"};  h.update({"Authorization":f"Bearer {key}"} if key else {})
    r=urllib.request.Request(url, data=json.dumps(data).encode() if data else None, headers=h)
    return json.loads(urllib.request.urlopen(r, timeout=120).read())
def find_url(o):
    if isinstance(o,str) and o.startswith("http"): return o
    if isinstance(o,dict):
        for k in ("video_url","url","output","result"):
            if k in o:
                u=find_url(o[k]);
                if u: return u
    if isinstance(o,list):
        for v in o:
            u=find_url(v)
            if u: return u
def main():
    if len(sys.argv)<3: print(__doc__); return
    prompt, out = sys.argv[1], sys.argv[2]; url=os.environ.get("T2V_API_URL"); key=os.environ.get("T2V_API_KEY")
    if not url: print("T2V_API_URL not set. See the header of this file for free options."); sys.exit(2)
    res=req(url, {"prompt":prompt,"aspect_ratio":"16:9","duration":5}, key); print("Response:", str(res)[:300])
    video=find_url(res); status=res.get("status_url") if isinstance(res,dict) else None; tries=0
    while not video and status and tries<60:
        time.sleep(10); res=req(status, key=key); video=find_url(res); status=res.get("status_url", status) if isinstance(res,dict) else status; tries+=1
    if not video: print("No video URL in response. Your endpoint shape differs - adapt find_url()."); sys.exit(1)
    urllib.request.urlretrieve(video, out); print("Saved:", out)
if __name__=="__main__": main()
