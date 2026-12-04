#!/usr/bin/env python3
"""সহজ মেনু — নম্বর চেপে ভিডিও এডিট করুন (কমান্ড মুখস্থ রাখতে হবে না)।
Usage: python3 editor_menu.py"""
import subprocess, sys, os
OPS=[("নীরব অংশ কেটে ফেলুন (jump-cut)","silence",True),("Shorts বানান 9:16","shorts",True),("Instagram square 1:1","square",True),
("Blur-pad দিয়ে 9:16 (কাটা পড়বে না)","blurpad",True),("অডিও লাউডনেস ঠিক করুন","loud",True),("নয়েজ দূর করুন","denoise",True),
("ভয়েস পরিষ্কার করুন","voice",True),("ফাইল ছোট করুন (compress)","compress",True),("থাম্বনেইল তুলুন (.jpg আউটপুট)","thumb",True),
("GIF বানান","gif",True),("শুধু অডিও বের করুন (.mp3 আউটপুট)","extract",True),("সিন লিস্ট দেখুন","scenes",False)]
def main():
    video=input("ভিডিও ফাইলের নাম/পথ: ").strip()
    if not os.path.exists(video): print("ফাইল পাওয়া যায়নি:", video); return
    for i,(label,_,_) in enumerate(OPS,1): print(f"{i}. {label}")
    n=int(input("নম্বর বেছে নিন: "))-1; label,cmd,needs_out=OPS[n]
    if cmd=="scenes": subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__),"ai_video_editor.py"), cmd, video]); return
    out=input("আউটপুট ফাইলের নাম (যেমন out.mp4): ").strip()
    subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__),"ai_video_editor.py"), cmd, video, out])
if __name__=="__main__": main()
