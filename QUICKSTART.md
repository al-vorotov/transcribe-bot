# Быстрый старт

## 1. Установка

```bash
cd transcribe_bot
python setup.py tiny
```

## 2. Настройка

```bash
cp .env.example .env
nano .env  # или любой другой редактор
```

**Обязательно заполните:**
- `TELEGRAM_BOT_TOKEN` - получите у @BotFather в Telegram
- `ALLOWED_USER_IDS` - ваш ID (получите у @userinfobot)

## 3. Запуск

```bash
python transcribe_bot.py start
```

## Использование

1. Найдите вашего бота в Telegram
2. Отправьте `/start`
3. Отправьте `.m4a` файл (до 100MB)
4. Получите транскрипцию в виде `.txt` файла

## Развертывание на виртуальной машине

```bash
# Установка зависимостей системы
sudo apt update
sudo apt install -y python3 python3-pip python3-venv ffmpeg

# Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate

# Установка зависимостей проекта
pip install -r requirements.txt

# Установка модели
python setup.py tiny

# Настройка .env
cp .env.example .env
nano .env

# Запуск бота
python transcribe_bot.py start
```

Для постоянной работы используйте `screen` или `tmux`:
```bash
screen -S transcribe_bot
python transcribe_bot.py start
# Нажмите Ctrl+A, затем D для отсоединения
```

