# Transcribe Bot

Telegram бот для транскрибации аудиофайлов с использованием Whisper.

## Установка

### 1. Установка зависимостей и загрузка модели

```bash
# Установка зависимостей и загрузка модели (по умолчанию tiny)
python setup.py tiny

# Или с другой моделью
python setup.py small
python setup.py medium
```

### 2. Настройка конфигурации

```bash
# Скопируйте пример конфигурации
cp .env.example .env

# Отредактируйте .env файл
nano .env
```

**Важно:** Заполните следующие параметры:
- `TELEGRAM_BOT_TOKEN` - токен бота от @BotFather
- `ALLOWED_USER_IDS` - ID пользователей через запятую (получить можно у @userinfobot)

### 3. Установка ffmpeg (если еще не установлен)

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

## Запуск

```bash
# Запуск бота
python transcribe_bot.py start

# Или напрямую
python bot.py
```

## Использование

1. Найдите бота в Telegram
2. Отправьте команду `/start`
3. Отправьте аудиофайл в формате `.m4a` (до 100MB)
4. Бот транскрибирует файл и отправит текст обратно

## Конфигурация (.env)

- `TELEGRAM_BOT_TOKEN` - токен Telegram бота
- `ALLOWED_USER_IDS` - список разрешенных пользователей (через запятую)
- `WHISPER_MODEL` - модель Whisper (tiny, base, small, medium, large-v3)
- `CHUNK_DURATION` - длительность чанков в секундах (по умолчанию 600)
- `MAX_FILE_SIZE_MB` - максимальный размер файла в MB (по умолчанию 100)
- `AUDIO_FORMAT` - поддерживаемый формат (по умолчанию m4a)
- `WORK_DIR` - рабочая директория для временных файлов

## Развертывание на виртуальной машине

1. Установите зависимости системы:
```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv ffmpeg
```

2. Создайте виртуальное окружение:
```bash
python3 -m venv venv
source venv/bin/activate
```

3. Установите зависимости проекта:
```bash
pip install -r requirements.txt
```

4. Запустите setup:
```bash
python setup.py tiny
```

5. Настройте .env файл

6. Запустите бота:
```bash
python transcribe_bot.py start
```

Для постоянной работы используйте systemd или screen/tmux.

## Требования

- Python 3.8+
- ffmpeg
- Интернет для первой загрузки модели
- ~500MB-1.5GB свободного места для моделей

