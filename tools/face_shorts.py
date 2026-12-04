#!/usr/bin/env python3
"""Auto face-tracking Shorts: crop 9:16 around the detected face.
Needs (free): pip install opencv-python  — without it, falls back to center crop.
Usage: python3 face_shorts.py in.mp4 out.mp4"""
import sys, subprocess, json
def main():
    inp,out=sys.argv[1],sys.argv[2]
    try:
        import cv2
        cap=cv2.VideoCapture(inp); ok,frame=cap.read()
        if not ok: raise RuntimeError("cannot read video")
        casc=cv2.CascadeClassifier(cv2.data.haarcascades+"haarcascade_frontalface_default.xml")
        faces=casc.detectMultiScale(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY),1.2,5)
        if len(faces)==0: raise RuntimeError("no face in first frame")
        x,y,w,h=max(faces,key=lambda f:f[2]*f[3]); cx=x+w//2
        W=int(json.loads(subprocess.run(["ffprobe","-v","quiet","-print_format","json","-show_streams",inp],capture_output=True,text=True).stdout)["streams"][0]["width"])
        cw="ih*9/16"; xoff=max(0,min(cx-202, W-405))
        vf=f"crop={cw}:ih:{xoff}:0,scale=1080:1920"
        print("Face found, crop x =", xoff)
    except Exception as e:
        print("Fallback to center crop:", e); vf="crop=ih*9/16:ih,scale=1080:1920"
    subprocess.run(["ffmpeg","-y","-i",inp,"-vf",vf,"-c:a","copy",out],check=True); print("Saved:", out)
if __name__=="__main__": main()
