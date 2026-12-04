# Free AI Video Editor — সম্পূর্ণ প্যাকেজ (v2)

১০০% ফ্রি, অফলাইনে চলে, কোনো API key লাগে না। যা যা আছে:

| কাজ | টুল |
|---|---|
| নীরব অংশ কাটা, Shorts/square/portrait রিসাইজ, blur-pad | `ai_video_editor.py silence / shorts / square / blurpad` |
| নয়েজ রিমুভ, ভয়েস এনহ্যান্স, লাউডনেস -14 LUFS | `... denoise / voice / loud` |
| ব্যাকগ্রাউন্ড মিউজিক (অটো ফেড + হালকা ভলিউম) | `... music in.mp4 out.mp4 bg.mp3` |
| কালার প্রিসেট (vivid/warm/cool/bw/cinematic) | `... color in.mp4 out.mp4 vivid` |
| ক্যামেরা শেক দূর করা | `... stabilize` |
| সিন ডিটেকশন, split/merge/trim, GIF, reverse, speed | `... scenes / split / merge / gif ...` |
| টাইটেল, ওয়াটারমার্ক, সাবটাইটেল, থাম্বনেইল, ফটো→ভিডিও | `... title / watermark / subs / thumb / image2video` |
| **অটো ক্যাপশন** (Whisper, ফ্রি ওপেন-সোর্স AI, অফলাইন) | `auto_captions.py video.mp4` বা `... captions` |
| **সহজ বাংলা মেনু** (কমান্ড মুখস্থ নয়) | `python3 editor_menu.py` |

## সেটআপ
```bash
sh install.sh            # ffmpeg + python বসাবে
pip install openai-whisper   # শুধু অটো ক্যাপশনের জন্য (ঐচ্ছিক)
python3 editor_menu.py   # শুরু করুন
```

## সীমাবদ্ধতা (সত্যি কথা)
- ব্যাকগ্রাউন্ড রিমুভ / মুখ চিনে অটো-ক্রপের মতো ভারী AI GPU ছাড়া ধীর; চাইলে পরের ধাপে যোগ করা যাবে।
- Whisper CPU-তে চলে; বড় ভিডিওতে সময় লাগতে পারে (small মডেল ভালো ব্যালান্স)।

## v3 — প্রম্পট দিলেই ভিডিও + আরও AI
| কাজ | টুল |
|---|---|
| **প্রম্পট → ন্যারেশনসহ ভিডিও** (অফলাইন, সাথে সাথে) | `python3 prompt_to_video.py "আপনার গল্প..."` |
| **আসল AI text-to-video** (ফ্রি GPU) | `TextToVideo_Colab.ipynb` Colab-এ খুলুন, প্রম্পট লিখুন |
| নিজের endpoint দিয়ে text-to-video | `text_to_video.py` (T2V_API_URL সেট করে) |
| **ভয়েসওভার** (টেক্সট → ভয়েস, ফ্রি) | `python3 voiceover.py "Hello" out.mp3` |
| **ব্যাকগ্রাউন্ড রিমুভ** (ছবি/ভিডিও) | `python3 bg_remove.py in.mp4 out.mp4` (pip install rembg) |
| **মুখ চিনে অটো Shorts ক্রপ** | `python3 face_shorts.py in.mp4 out.mp4` (pip install opencv-python) |
