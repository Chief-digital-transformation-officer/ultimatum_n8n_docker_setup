# 🚀 Ultimatum N8N - Ultimate N8N Docker Setup Tool

> Самый комплексный CLI инструмент для развертывания и настройки N8N в Docker

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/docker-ready-brightgreen.svg)](https://docker.com)
[![N8N](https://img.shields.io/badge/n8n-compatible-orange.svg)](https://n8n.io)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://python.org)

## ✨ Возможности

Проект представляет из себя CLI утилиту, которая позволяет настроить сборку N8N в Docker со следующими функциями:

### 🎯 Основные функции:

1. **🌐 Управление доменами** - Установка/изменение публичных доменов для N8N и сервисов через Traefik
2. **⚡ Горизонтальное масштабирование** - Изменение количества воркеров N8N
3. **🎯 Webhook воркер** - Установка отдельного воркера N8N и домена для webhook
4. **🔄 MultiMain режим** - Высокая доступность с несколькими main процессами
5. **📚 JavaScript библиотеки** - Установка дополнительных npm пакетов
6. **🗄️  PostgreSQL утилиты** - PGadmin и PGbouncer для обслуживания БД
7. **💾 Автоматический бекап** - Настройка бекапа N8N сервера по расписанию
8. **📊 Мониторинг** - Утилиты для мониторинга Docker и производительности N8N
9. **🔧 Сервисные Workflow** - Предустановка workflow для отслеживания ошибок, бекапа через GitHub
10. **🆙 Обновление N8N** - Простое обновление версии N8N
11. **🐍 Python модуль** - Подключение Python микросервиса для сложных вычислений
12. **🌐 Прокси сервер** - Настройка Squid прокси для списка определенных запросов
13. **💾 Экспорт/Импорт** - Хранение всех настроек в JSON файле для применения на другом сервере

### 🎨 Особенности:

- 🎯 **Интерактивное CLI меню** - Красивый интерфейс с навигацией
- 📦 **Система Addons** - Модульная архитектура для легкого расширения
- 🔧 **Production Ready** - Готовые профили для разных сценариев
- 🌐 **Traefik интеграция** - Автоматические SSL сертификаты
- ⚡ **Масштабирование** - Легкое управление воркерами и main процессами
- 🐍 **Python Support** - Встроенный Python микросервис
- 📊 **Мониторинг** - Beszel для отслеживания ресурсов
- 💾 **Автобекапы** - Scheduled PostgreSQL backups
- 🔐 **Прокси** - Squid для маршрутизации специфичных запросов
- 📝 **Профили конфигурации** - Быстрые шаблоны развертывания

## 🚀 Быстрый старт

### Требования

- Docker & Docker Compose
- Python 3.8+
- Git

### Установка

```bash
# Клонируем репозиторий
git clone https://github.com/yourusername/ultimatum-n8n.git
cd ultimatum-n8n

# Устанавливаем зависимости
pip install -r cli/requirements.txt

# Запускаем CLI
python cli/main.py
```

### Использование

После запуска вы увидите интерактивное меню:

```
╔════════════════════════════════════════════════════════════════════════╗
║           🚀 Ultimatum N8N Configuration Manager v1.0                  ║
╚════════════════════════════════════════════════════════════════════════╝

Функции утилиты:

 1  🌐 → Установка/изменение публичных доменов
 2  ⚡ → Горизонтальное масштабирование воркеров
 3  🎯 → Установка отдельного воркера для webhook
 ...
```

Выберите нужную функцию, следуйте подсказкам CLI, а затем примените изменения через пункт **0**.

## 📦 Доступные Addons

### 💻 Compute
- **strong_python** - Python микросервис для сложных вычислений

### 🗄️  Database
- **pgadmin** - Веб-интерфейс для PostgreSQL
- **pgbouncer** - Connection pooling для PostgreSQL

### 📊 Monitoring
- **beszel** - Легковесный мониторинг Docker контейнеров

### 🌐 Proxy
- **squid** - HTTP/HTTPS прокси для специфичных доменов

### 💾 Backup
- **automated_backup** - Автоматическое резервное копирование по расписанию

## 🎯 Профили установки

### Minimal
Базовая установка N8N + PostgreSQL + Redis

```bash
python cli/main.py
# Выберите пункт 14 → Профили → minimal
```

### Standard
N8N + 2 воркера + PgAdmin + Monitoring

### Production
MultiMain + 3 воркера + PgBouncer + Backup + Monitoring

### Ultimate
Все включено: MultiMain, 4 воркера, Python, Proxy, Backup, Monitoring

## 📖 Структура проекта

```
ultimatum-n8n/
├── cli/                      # CLI утилита
│   ├── main.py              # Главное меню
│   ├── core/                # Ядро (AddonManager, DockerComposer)
│   ├── modules/             # Модули функций (domains, workers, etc.)
│   ├── commands/            # Команды CLI
│   ├── ui/                  # UI компоненты
│   └── utils/               # Утилиты
│
├── base_configuration/       # Базовая конфигурация N8N
│   ├── docker-compose.yml
│   ├── Dockerfile
│   └── .env example
│
├── addons/                  # Библиотека аддонов
│   ├── compute/
│   │   └── strong_python/
│   ├── database/
│   │   ├── pgadmin/
│   │   └── pgbouncer/
│   ├── monitoring/
│   │   └── beszel/
│   ├── proxy/
│   │   └── squid/
│   └── backup/
│       └── automated_backup/
│
├── profiles/                # Готовые профили
│   ├── minimal.json
│   ├── standard.json
│   ├── production.json
│   └── ultimate.json
│
└── .ultimatum/             # Рабочая директория (создается автоматически)
    ├── config.json         # Конфигурация
    └── generated/          # Сгенерированные файлы
        ├── docker-compose.yml
        ├── .env
        └── Dockerfile
```

## 🤝 Разработка собственных Addons

### Создание нового addon

1. Создайте директорию в `addons/category/your_addon/`
2. Добавьте `addon.yaml` манифест:

```yaml
name: your_addon
display_name: "Your Addon"
description: "Описание вашего addon"
version: "1.0.0"
category: "category"

dependencies:
  - postgres

provides:
  services:
    - your-service
  ports:
    - "8080:8080"

integration:
  mode: merge
  
  merge:
    services:
      - your-service

configuration:
  env_vars:
    - name: YOUR_VAR
      description: "Описание переменной"
      default: "value"
      required: true
```

3. Добавьте `docker-compose.yml` для ваших сервисов
4. Готово! CLI автоматически обнаружит ваш addon

## 🛠️ Технологии

- **Python 3.8+** - Основной язык
- **Rich** - Красивый CLI интерфейс
- **Questionary** - Интерактивные промпты
- **ruamel.yaml** - Работа с YAML (сохраняет комментарии)
- **Jinja2** - Шаблонизация конфигов
- **Docker & Docker Compose** - Контейнеризация

## 📝 Примеры использования

### Настройка production окружения

```bash
# Запускаем CLI
python cli/main.py

# Выбираем профиль Production (пункт 14)
# Настраиваем домен (пункт 1)
# Применяем изменения (пункт 0)
```

### Добавление Python микросервиса

```bash
# В меню выбираем пункт 11 (Подключение Python модуля)
# Или пункт 13 → Управление Addons → Установить → strong_python
```

### Экспорт конфигурации

```bash
# Пункт 15 → Экспорт конфигурации
# Указываем путь: my_config.json
# Применяем на другом сервере: Импорт конфигурации
```

## 🎓 Документация

- [Getting Started](docs/getting-started.md) - Начало работы
- [Addon Development](docs/addon-development.md) - Разработка addons
- [Architecture](docs/architecture.md) - Архитектура проекта
- [API Reference](docs/api/) - API документация

## 🤝 Участие в разработке

Мы приветствуем contributions! 

1. Fork проекта
2. Создайте feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit изменения (`git commit -m 'Add some AmazingFeature'`)
4. Push в branch (`git push origin feature/AmazingFeature`)
5. Откройте Pull Request

### Разработка addons

Создавайте свои addons и делитесь ими с сообществом! См. [Addon Development Guide](docs/addon-development.md)

## 🐛 Баги и запросы функций

Используйте [GitHub Issues](https://github.com/yourusername/ultimatum-n8n/issues) для:
- 🐛 Сообщений о багах
- 💡 Запросов новых функций
- 📝 Улучшений документации

## 📜 Лицензия

MIT License - see [LICENSE](LICENSE)

## 🙏 Благодарности

- [N8N](https://n8n.io) - Amazing workflow automation tool
- [Traefik](https://traefik.io) - Modern reverse proxy
- [Rich](https://github.com/Textualize/rich) - Beautiful terminal output

## 📧 Контакты

- GitHub: [@yourusername](https://github.com/yourusername)
- Email: your.email@example.com

---

⭐ Если этот проект помог вам, поставьте звездочку!
