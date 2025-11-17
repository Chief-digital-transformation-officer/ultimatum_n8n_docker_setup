#!/bin/bash
# Ultimatum N8N Quick Start Script

set -e

echo "🚀 Ultimatum N8N - Quick Start"
echo "=============================="
echo ""

# Проверка Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 не найден. Установите Python 3.8+"
    exit 1
fi

# Проверка Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker не найден. Установите Docker"
    exit 1
fi

# Проверка Docker Compose
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose не найден. Установите Docker Compose"
    exit 1
fi

# Проверка и установка зависимостей
if [ ! -d "venv" ]; then
    echo "📦 Создание виртуального окружения..."
    python3 -m venv venv
fi

echo "📦 Активация виртуального окружения..."
source venv/bin/activate

if [ ! -f "venv/installed" ]; then
    echo "📦 Установка зависимостей..."
    pip install -r cli/requirements.txt
    touch venv/installed
    echo "✓ Зависимости установлены"
fi

echo ""
echo "✓ Все проверки пройдены"
echo ""
echo "🎯 Запуск Ultimatum N8N CLI..."
echo ""

# Запуск CLI
python cli/main.py

# Деактивация окружения
deactivate

