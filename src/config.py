import os
import yaml
from pathlib import Path

# Load configuration from YAML file
CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"

def load_config():
    with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

cfg = load_config()

# Server Settings
HOST = cfg.get('server', {}).get('host', '0.0.0.0')
PORT = cfg.get('server', {}).get('port', 63616)

# File Management
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / cfg.get('storage', {}).get('output_dir', 'output')
ARTIFACT_RETENTION_MINUTES = cfg.get('storage', {}).get('retention_minutes', 10)

# Docker Settings
DOCKER_IMAGE = cfg.get('docker', {}).get('image', 'manimcommunity/manim:latest')
DOCKER_QUALITY = cfg.get('docker', {}).get('quality', '-ql') # -ql for low quality (faster)

# Ensure output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)
