Step 1: Prepare Your Project Folder

Create a folder for your project:

mkdir hindi_dubbing_project
cd hindi_dubbing_project


Copy your Python script(s) here:

hindi_dub_demo.py — full pipeline (video → English audio → Hindi TTS).

Optional: hindi_tts.py — generate Hindi TTS standalone.

Place your input video input.mp4 in this folder.

Step 2: Initialize Git (optional, for version control)
# Initialize Git
git init

# Add your files
git add .

# Commit your initial version
git commit -m "Initial commit with Hindi dubbing scripts"

# Create a branch for development
git checkout -b ver_1_dub_from_english_to_hindi


⚠️ If you want to push to GitHub, create a repo online first, then:

git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push --set-upstream origin ver_1_dub_from_english_to_hindi

Step 3: Create a Dockerfile

Inside the project folder, create a file named Dockerfile:

# Use Python 3.10 slim version
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies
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

# Copy project files into container
COPY . /app

# Default command to run when container starts
CMD ["python3", "hindi_dub_demo.py"]


Now your project folder should contain:

hindi_dub_demo.py

hindi_tts.py (optional)

input.mp4

Dockerfile

Step 4: Build Docker Image

Open a terminal inside your project folder and run:

# For Docker
docker build -t hindi-dubber .

# For Podman
podman build -t hindi-dubber .


This creates an image called hindi-dubber with all dependencies.

Step 5: Run Container Interactively
# Start an interactive shell inside the container
docker run -it --name hindi_dubber_container hindi-dubber /bin/bash

# If using Podman
podman run -it --name hindi_dubber_container hindi-dubber /bin/bash


Inside the container, you can now run:

python3 hindi_dub_demo.py


This will:

Extract audio from input.mp4

Transcribe English speech

Translate text to Hindi

Generate hindi.wav with Hindi TTS

Step 6: Verify Your Setup

Inside container:

python3 -c "import numpy, torch, transformers, TTS; print(numpy.__version__, torch.__version__, transformers.__version__, TTS.__version__)"


Expected output:

1.22.0 2.x 4.37.2 0.22.0

Step 7: Clean Up Old Containers/Images (Optional)

If you want to reset everything:

# Stop all containers
docker stop $(docker ps -aq)

# Remove all containers
docker rm $(docker ps -aq)

# Remove all dangling images
docker image prune -f

Step 8: Add New Python Files

If you have additional scripts:

Place them in your project folder.

Rebuild the Docker image:

docker build -t hindi-dubber .


Run container again:

docker run -it --name hindi_dubber_container hindi-dubber /bin/bash

Notes & Troubleshooting

TTS model selection: If the Hindi model fails, inside container:

from TTS.api import TTS
print(TTS.list_models())


Pick a model containing "hi" or "multilingual".

GPU support: If your system has NVIDIA GPU:

docker run --gpus all -it --name hindi_dubber_container hindi-dubber /bin/bash


Input video: Make sure input.mp4 is present in the project folder.

Branching in Git: Always commit changes before pushing a new branch.