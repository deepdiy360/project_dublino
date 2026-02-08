FROM python:3.10-slim

WORKDIR /app

# Install dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg git build-essential python3-dev \
 && rm -rf /var/lib/apt/lists/*

# Upgrade pip and install Python packages
RUN pip install --upgrade pip
RUN pip install \
    "numpy<2.0" \
    torch \
    transformers==4.37.2 \
    soundfile \
    openai-whisper \
    TTS==0.22.0

# Copy project files
COPY . /app

# Default command
CMD ["python3", "hindi_dub_demo.py"]
