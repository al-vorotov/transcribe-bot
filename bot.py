#!/usr/bin/env python3
"""
Telegram Bot for Audio Transcription
"""
import os
import sys
import logging
import tempfile
import subprocess
from pathlib import Path
from typing import Set
from dotenv import load_dotenv

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

try:
    from faster_whisper import WhisperModel
    from tqdm import tqdm
except ImportError:
    print("ERROR: faster-whisper not installed. Run: python setup.py", file=sys.stderr)
    sys.exit(1)

# Load environment variables
load_dotenv()

# Configuration
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ALLOWED_USER_IDS = set(
    int(uid.strip()) 
    for uid in os.getenv("ALLOWED_USER_IDS", "").split(",") 
    if uid.strip().isdigit()
)
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "tiny")
CHUNK_DURATION = int(os.getenv("CHUNK_DURATION", "600"))
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "100"))
AUDIO_FORMAT = os.getenv("AUDIO_FORMAT", "m4a")
WORK_DIR = Path(os.getenv("WORK_DIR", "./work"))

# Create work directory
WORK_DIR.mkdir(exist_ok=True, parents=True)

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Global model instance
whisper_model = None


def is_user_allowed(user_id: int) -> bool:
    """Check if user is allowed to use the bot."""
    return user_id in ALLOWED_USER_IDS


def load_whisper_model():
    """Load Whisper model."""
    global whisper_model
    if whisper_model is None:
        logger.info(f"Loading Whisper model: {WHISPER_MODEL}")
        whisper_model = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")
        logger.info("Model loaded successfully")
    return whisper_model


def split_audio_file(input_path: Path, chunk_duration_seconds: int = 600) -> list[Path]:
    """Split audio file into chunks using ffmpeg."""
    temp_dir = tempfile.mkdtemp(dir=WORK_DIR)
    chunk_pattern = str(Path(temp_dir) / "chunk_%03d.m4a")
    
    try:
        result = subprocess.run(
            [
                "ffmpeg", "-i", str(input_path),
                "-c", "copy",
                "-f", "segment",
                "-segment_time", str(chunk_duration_seconds),
                "-reset_timestamps", "1",
                "-loglevel", "error",
                chunk_pattern
            ],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            raise Exception(f"FFmpeg error: {result.stderr}")
        
        chunk_files = sorted(Path(temp_dir).glob("chunk_*.m4a"))
        return chunk_files
        
    except FileNotFoundError:
        raise Exception("ffmpeg not found. Please install ffmpeg.")


def transcribe_chunk(model: WhisperModel, chunk_path: Path, chunk_num: int, total_chunks: int) -> str:
    """Transcribe a single audio chunk."""
    try:
        segments, info = model.transcribe(
            str(chunk_path),
            language="ru",
            beam_size=5,
        )
        
        full_text = []
        segment_list = list(segments)
        
        for segment in segment_list:
            full_text.append(segment.text.strip())
        
        return " ".join(full_text)
    except Exception as e:
        logger.error(f"Error transcribing chunk {chunk_num}: {e}")
        return ""


async def transcribe_audio(file_path: Path, update: Update, context: ContextTypes.DEFAULT_TYPE) -> str:
    """Transcribe audio file and send progress updates."""
    model = load_whisper_model()
    
    # Send initial message
    status_msg = await update.message.reply_text("🎤 Начинаю транскрибацию...")
    
    try:
        # Split file into chunks
        await context.bot.edit_message_text(
            chat_id=update.effective_chat.id,
            message_id=status_msg.message_id,
            text="📦 Разбиваю файл на части..."
        )
        
        chunk_files = split_audio_file(file_path, CHUNK_DURATION)
        
        if not chunk_files:
            raise Exception("Failed to split audio file")
        
        total_chunks = len(chunk_files)
        await context.bot.edit_message_text(
            chat_id=update.effective_chat.id,
            message_id=status_msg.message_id,
            text=f"📦 Файл разбит на {total_chunks} частей\n🎤 Начинаю транскрибацию..."
        )
        
        # Transcribe each chunk
        all_text = []
        temp_dir = chunk_files[0].parent
        
        for i, chunk_path in enumerate(chunk_files, 1):
            await context.bot.edit_message_text(
                chat_id=update.effective_chat.id,
                message_id=status_msg.message_id,
                text=f"🎤 Транскрибирую часть {i}/{total_chunks}..."
            )
            
            chunk_text = transcribe_chunk(model, chunk_path, i, total_chunks)
            if chunk_text:
                all_text.append(chunk_text)
            
            # Clean up chunk
            chunk_path.unlink(missing_ok=True)
        
        # Clean up temp directory
        try:
            temp_dir.rmdir()
        except Exception:
            pass
        
        # Combine text
        if not all_text:
            raise Exception("No text transcribed")
        
        combined_text = "\n\n".join(all_text)
        
        await context.bot.edit_message_text(
            chat_id=update.effective_chat.id,
            message_id=status_msg.message_id,
            text=f"✅ Транскрибация завершена!\n📝 Длина текста: {len(combined_text)} символов"
        )
        
        return combined_text
        
    except Exception as e:
        await context.bot.edit_message_text(
            chat_id=update.effective_chat.id,
            message_id=status_msg.message_id,
            text=f"❌ Ошибка: {str(e)}"
        )
        raise


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command."""
    user_id = update.effective_user.id
    
    if not is_user_allowed(user_id):
        await update.message.reply_text(
            "❌ У вас нет доступа к этому боту.\n"
            "Обратитесь к администратору."
        )
        return
    
    await update.message.reply_text(
        "👋 Привет! Я бот для транскрибации аудио.\n\n"
        "📤 Отправьте мне аудиофайл в формате .m4a (до 100MB)\n"
        "Я транскрибирую его и отправлю текст обратно."
    )


async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle audio file uploads."""
    user_id = update.effective_user.id
    
    if not is_user_allowed(user_id):
        await update.message.reply_text(
            "❌ У вас нет доступа к этому боту.\n"
            "Обратитесь к администратору."
        )
        return
    
    # Check if file is attached
    if not update.message.document and not update.message.audio:
        await update.message.reply_text(
            "❌ Пожалуйста, отправьте аудиофайл в формате .m4a"
        )
        return
    
    # Get file
    file = update.message.document or update.message.audio
    if not file:
        await update.message.reply_text("❌ Не удалось получить файл")
        return
    
    # Check file size
    file_size_mb = file.file_size / (1024 * 1024)
    if file_size_mb > MAX_FILE_SIZE_MB:
        await update.message.reply_text(
            f"❌ Файл слишком большой ({file_size_mb:.1f}MB). "
            f"Максимальный размер: {MAX_FILE_SIZE_MB}MB"
        )
        return
    
    # Check file format
    file_name = file.file_name or ""
    # If sent as audio, file_name might be empty, allow it
    if file_name and not file_name.lower().endswith(f".{AUDIO_FORMAT}"):
        await update.message.reply_text(
            f"❌ Неподдерживаемый формат. Отправьте файл .{AUDIO_FORMAT}"
        )
        return
    
    # If no filename, use default
    if not file_name:
        file_name = f"audio.{AUDIO_FORMAT}"
    
    try:
        # Download file
        await update.message.reply_text("📥 Скачиваю файл...")
        
        file_obj = await context.bot.get_file(file.file_id)
        file_path = WORK_DIR / f"{file.file_id}.{AUDIO_FORMAT}"
        
        await file_obj.download_to_drive(custom_path=str(file_path))
        
        # Transcribe
        text = await transcribe_audio(file_path, update, context)
        
        # Send text file
        output_path = WORK_DIR / f"{file.file_id}.txt"
        output_path.write_text(text, encoding="utf-8")
        
        with open(output_path, "rb") as f:
            await update.message.reply_document(
                document=f,
                filename=f"{Path(file_name).stem}.txt",
                caption="✅ Транскрибация завершена!"
            )
        
        # Clean up files
        file_path.unlink(missing_ok=True)
        output_path.unlink(missing_ok=True)
        
    except Exception as e:
        logger.error(f"Error processing file: {e}", exc_info=True)
        await update.message.reply_text(f"❌ Ошибка при обработке: {str(e)}")
        
        # Clean up on error
        if 'file_path' in locals():
            file_path.unlink(missing_ok=True)
        if 'output_path' in locals():
            output_path.unlink(missing_ok=True)


def main():
    """Main function to start the bot."""
    if not TELEGRAM_BOT_TOKEN:
        print("ERROR: TELEGRAM_BOT_TOKEN not set in .env file", file=sys.stderr)
        sys.exit(1)
    
    if not ALLOWED_USER_IDS:
        print("WARNING: No allowed users configured. Bot will reject all users.", file=sys.stderr)
    
    # Create application
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(MessageHandler(
        filters.Document.ALL | filters.AUDIO,
        handle_audio
    ))
    
    # Start bot
    logger.info("Starting bot...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

