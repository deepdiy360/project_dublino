import subprocess
import sys

print("🔍 Running smoke test...")

def check(cmd, name):
    try:
        subprocess.check_output(cmd, stderr=subprocess.STDOUT)
        print(f"✅ {name}")
    except Exception as e:
        print(f"❌ {name}")
        print(e)
        sys.exit(1)

print("🐍 Python OK")

check(["ffmpeg", "-version"], "FFmpeg")
check(["python3", "-c", "import whisper"], "Whisper")
check(["python3", "-c", "import torch; print(torch.cuda.is_available())"], "Torch (CPU)")
check(["python3", "-c", "from TTS.api import TTS"], "Coqui TTS")
check(["python3", "-c", "from transformers import MarianMTModel"], "Transformers")

print("\n🎉 Smoke test PASSED. Environment is healthy.")
