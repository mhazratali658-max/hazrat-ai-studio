#!/bin/sh
# Free setup: Ubuntu/Debian -> sudo sh install.sh | Android Termux: pkg install ffmpeg python
set -e
if command -v apt >/dev/null; then sudo apt update && sudo apt install -y ffmpeg python3 python3-pip; fi
if command -v pkg >/dev/null; then pkg install -y ffmpeg python; fi
echo "Optional auto-captions: pip install openai-whisper"
echo "Ready. Run: python3 editor_menu.py"
