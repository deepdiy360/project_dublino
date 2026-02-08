# hindi_tts.py
import torch
import soundfile as sf
from transformers import VitsModel, AutoTokenizer

MODEL_ID = "facebook/mms-tts-hin"

tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
model = VitsModel.from_pretrained(MODEL_ID)

text = "मैं बाथरूम के लिए जा सकता हूँ?"

inputs = tokenizer(text, return_tensors="pt")

with torch.no_grad():
    output = model(**inputs).waveform

sf.write("hindi.wav", output.squeeze().numpy(), 16000)
print("✅ Hindi TTS generated: hindi.wav")
