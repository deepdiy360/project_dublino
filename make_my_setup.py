#!/usr/bin/env python3
import os
import subprocess
import sys

# ------------------------------
# Config
# ------------------------------
PROJECT_NAME = "hindi_dubbing_project"
IMAGE_NAME = "hindi-dubber"
CONTAINER_NAME = "hindi_dubber_container"
USE_PODMAN = False  # set True if you want Podman instead of Docker
INTERACTIVE = True   # set False if you just want to build image

CMD_TOOL = "podman" if USE_PODMAN else "docker"
CURRENT_DIR = os.getcwd()
PROJECT_DIR = os.path.join(CURRENT_DIR, PROJECT_NAME)
DOCKERFILE_PATH = os.path.join(PROJECT_DIR, "Dockerfile")

# ------------------------------
# Helper function
# ------------------------------
def run(cmd, check=True):
    print(f"\n$ {' '.join(cmd)}\n")
    result = subprocess.run(cmd, text=True)
    if check and result.returncode != 0:
        print(f"❌ Command failed: {' '.join(cmd)}")
        sys.exit(1)
    return result

# ------------------------------
# Step 0: Create project folder
# ------------------------------
if not os.path.exists(PROJECT_DIR):
    print(f"Creating project folder: {PROJECT_DIR}")
    os.makedirs(PROJECT_DIR)
else:
    print(f"Project folder exists: {PROJECT_DIR}")

# ------------------------------
# Step 1: Create Dockerfile
# ------------------------------
dockerfile_content = """
FROM python:3.10-slim

WORKDIR /app

# Install dependencies
RUN apt-get update && apt-get install -y \\
    ffmpeg git build-essential python3-dev \\
 && rm -rf /var/lib/apt/lists/*

# Upgrade pip and install Python packages
RUN pip install --upgrade pip
RUN pip install \\
    "numpy<2.0" \\
    torch \\
    transformers==4.37.2 \\
    soundfile \\
    openai-whisper \\
    TTS==0.22.0

# Copy project files
COPY . /app

# Default command
CMD ["python3", "hindi_dub_demo.py"]
"""

print(f"Writing Dockerfile to {DOCKERFILE_PATH}")
with open(DOCKERFILE_PATH, "w") as f:
    f.write(dockerfile_content.strip() + "\n")

# ------------------------------
# Step 2: Stop & remove old containers
# ------------------------------
print("Stopping and removing old containers (if any)...")
run([CMD_TOOL, "stop", "-a"], check=False)
run([CMD_TOOL, "rm", "-a"], check=False)

# ------------------------------
# Step 3: Remove dangling images
# ------------------------------
print("Removing dangling images...")
run([CMD_TOOL, "image", "prune", "-f"], check=False)

# ------------------------------
# Step 4: Build Docker image
# ------------------------------
print(f"Building Docker image '{IMAGE_NAME}' from {PROJECT_DIR}...")
run([CMD_TOOL, "build", "-t", IMAGE_NAME, PROJECT_DIR])

# ------------------------------
# Step 5: List available images
# ------------------------------
print("Available images:")
run([CMD_TOOL, "images"])

# ------------------------------
# Step 6: Run container interactively
# ------------------------------
if INTERACTIVE:
    print(f"Running container '{CONTAINER_NAME}' interactively...")
    run([
        CMD_TOOL, "run", "-it",
        "--name", CONTAINER_NAME,
        IMAGE_NAME,
        "/bin/bash"
    ], check=False)

print("\n✅ Setup complete! Container is ready.")
