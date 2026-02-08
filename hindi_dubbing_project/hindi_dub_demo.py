import subprocess
import whisper
import torch
import soundfile as sf
from transformers import pipeline, AutoProcessor, VitsModel
import numpy as np

INPUT_VIDEO = "input.mp4"
EN_WAV = "audio.wav"
HINDI_WAV = "hindi.wav"
OUTPUT_VIDEO = "output_dubbed.mp4"

# 1️⃣ Extract audio
print("🎬 Extracting audio...")
subprocess.run([
    "ffmpeg", "-y",
    "-i", INPUT_VIDEO,
    "-ac", "1",
    "-ar", "16000",
    EN_WAV
], check=True)

# 2️⃣ Transcribe English with timestamps
print("📝 Transcribing English...")
whisper_model = whisper.load_model("base")
result = whisper_model.transcribe(EN_WAV, word_timestamps=True)

segments = result['segments']
print(f"📝 Found {len(segments)} segments")

# 3️⃣ Translator
translator = pipeline(
    task="translation_en_to_hi",
    model="Helsinki-NLP/opus-mt-en-hi"
)

# 4️⃣ MMS TTS setup
tts_model_id = "facebook/mms-tts-hin"
processor = AutoProcessor.from_pretrained(tts_model_id)
tts_model = VitsModel.from_pretrained(tts_model_id).to("cpu")

all_audio = []

# 5️⃣ Process each segment
for i, seg in enumerate(segments):
    text = seg['text'].strip()
    if not text:
        continue

    # Translate
    hindi_text = translator(text)[0]["translation_text"].strip()
    print(f"Segment {i+1}: {text} -> {hindi_text}")

    # TTS
    inputs = processor(text=hindi_text, return_tensors="pt")
    with torch.no_grad():
        tts_output = tts_model(**inputs).waveform
    audio = tts_output.squeeze().cpu().numpy()

    # Calculate original segment duration
    duration = seg['end'] - seg['start']
    # Adjust speed to match original timing
    current_duration = len(audio)/16000
    if current_duration > 0:
        audio = np.interp(
            np.linspace(0, len(audio), int(duration*16000)),
            np.arange(len(audio)),
            audio
        )
    all_audio.append(audio)

# 6️⃣ Concatenate all segments
final_audio = np.concatenate(all_audio)
sf.write(HINDI_WAV, final_audio, 16000)
print(f"✅ Hindi audio saved as {HINDI_WAV}")

# 7️⃣ Merge Hindi audio with video
print("🎞️ Merging Hindi audio with video...")
subprocess.run([
    "ffmpeg", "-y",
    "-i", INPUT_VIDEO,
    "-i", HINDI_WAV,
    "-c:v", "copy",
    "-c:a", "aac",
    "-map", "0:v:0",
    "-map", "1:a:0",
    "-shortest",
    OUTPUT_VIDEO
], check=True)

print(f"✅ Dubbed video saved as {OUTPUT_VIDEO}")
