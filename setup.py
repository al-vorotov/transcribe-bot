#!/usr/bin/env python3
"""
Setup script for Transcribe Bot
Installs dependencies and downloads Whisper model
"""
import sys
import subprocess
import os
from pathlib import Path

def install_dependencies():
    """Install required Python packages."""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}", file=sys.stderr)
        return False

def download_model(model_name="tiny"):
    """Download Whisper model."""
    print(f"🎤 Downloading Whisper model ({model_name})...")
    print("   This may take a few minutes on first run...")
    
    try:
        from faster_whisper import WhisperModel
        import time
        
        start_time = time.time()
        model = WhisperModel(model_name, device="cpu", compute_type="int8")
        elapsed = time.time() - start_time
        
        print(f"✅ Model downloaded and loaded in {elapsed:.1f} seconds")
        return True
    except Exception as e:
        print(f"❌ Error downloading model: {e}", file=sys.stderr)
        return False

def main():
    """Main setup function."""
    print("=" * 60)
    print("Transcribe Bot Setup")
    print("=" * 60)
    print()
    
    # Get model name from command line or use default
    model_name = sys.argv[1] if len(sys.argv) > 1 else "tiny"
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    print()
    
    # Download model
    if not download_model(model_name):
        print("\n⚠️  Model download failed, but you can try again later")
        print("   The bot will download it automatically on first use")
    
    print()
    print("=" * 60)
    print("✅ Setup completed!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Copy .env.example to .env")
    print("2. Edit .env and add your TELEGRAM_BOT_TOKEN and ALLOWED_USER_IDS")
    print("3. Run: python transcribe_bot.py start")
    print()

if __name__ == "__main__":
    main()

