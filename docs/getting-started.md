# 🚀 Начало работы с Ultimatum N8N

## Установка

### Требования

- **Docker** 20.10+
- **Docker Compose** 2.0+
- **Python** 3.8+
- **Git**
- Минимум 2GB RAM
- 10GB свободного места на диске

### Клонирование репозитория

```bash
git clone https://github.com/yourusername/ultimatum-n8n.git
cd ultimatum-n8n
```

### Установка зависимостей Python

```bash
pip install -r cli/requirements.txt
```

Или с виртуальным окружением:

```bash
python -m venv venv
source venv/bin/activate  # или venv\Scripts\activate на Windows
pip install -r cli/requirements.txt
```

## Первый запуск

### Запуск CLI

```bash
python cli/main.py
```

При первом запуске CLI предложит инициализировать проект:

```
Первый запуск Ultimatum N8N!

Инициализировать новый проект? (y/n): y
✓ Проект инициализирован
```

### Главное меню

После инициализации вы увидите главное меню:

```
╔════════════════════════════════════════════════════════════════╗
║      🚀 Ultimatum N8N Configuration Manager v1.0              ║
╚════════════════════════════════════════════════════════════════╝

Функции утилиты:

 1 🌐 → Установка/изменение публичных доменов
 2 ⚡ → Горизонтальное масштабирование воркеров
...
```

## Быстрая настройка с профилем

Самый простой способ начать - использовать готовый профиль.

### Выбор профиля

1. В главном меню выберите **14** (Профили установки)
2. Выберите профиль:
   - **minimal** - Базовая установка
   - **standard** - С воркерами и мониторингом
   - **production** - Production-ready с HA
   - **ultimate** - Все включено

3. Подтвердите применение профиля

### Настройка домена

1. Выберите **1** (Установка доменов)
2. Введите домен, например: `n8n.example.com`
3. Введите email для Let's Encrypt
4. Укажите, нужен ли отдельный домен для webhook

### Применение конфигурации

1. Выберите **0** (Применить изменения)
2. Подтвердите перезапуск Docker
3. Дождитесь завершения

## Пошаговая настройка (без профиля)

### Шаг 1: Настройка доменов

```bash
# В меню выберите: 1
```

Введите:
- Домен для N8N
- Email для SSL сертификатов
- Домен для webhook (опционально)

### Шаг 2: Масштабирование воркеров

```bash
# В меню выберите: 2
```

Укажите количество воркеров (рекомендуется 2-4 для production).

### Шаг 3: Добавление дополнительных сервисов

#### PgAdmin (администрирование БД)

```bash
# В меню выберите: 6
```

Или через меню Addons:
```bash
# Выберите: 13 → 3 → Выберите pgadmin
```

#### Мониторинг

```bash
# В меню выберите: 8
```

#### Python микросервис

```bash
# В меню выберите: 11
```

### Шаг 4: Применение изменений

```bash
# В меню выберите: 0
```

CLI сгенерирует все конфигурационные файлы и перезапустит Docker контейнеры.

## Проверка установки

### Проверка статуса контейнеров

```bash
cd .ultimatum/generated
docker-compose ps
```

Все сервисы должны быть в статусе `Up`.

### Доступ к N8N

Откройте в браузере:
- **С доменом**: `https://ваш-домен.com`
- **Локально**: `http://localhost:5678`

### Первая настройка N8N

1. Создайте аккаунт владельца
2. Настройте preferences
3. Создайте первый workflow

## Структура проекта после установки

```
ultimatum-n8n/
├── .ultimatum/              # Рабочая директория
│   ├── config.json         # Ваша конфигурация
│   ├── state.json          # Состояние установки
│   └── generated/          # Сгенерированные файлы
│       ├── docker-compose.yml
│       ├── .env
│       └── Dockerfile
│
└── ... (остальные файлы проекта)
```

## Управление N8N

### Запуск

```bash
cd .ultimatum/generated
docker-compose up -d
```

### Остановка

```bash
cd .ultimatum/generated
docker-compose down
```

### Просмотр логов

```bash
cd .ultimatum/generated

# Логи N8N
docker-compose logs -f n8n

# Логи всех сервисов
docker-compose logs -f
```

### Перезапуск

```bash
cd .ultimatum/generated
docker-compose restart
```

## Backup и восстановление

### Ручной backup базы данных

```bash
docker exec -t n8n_postgres pg_dump -U root n8n | gzip > backup_$(date +%Y%m%d).sql.gz
```

### Автоматический backup

Установите addon `automated_backup`:

```bash
# В CLI: 13 → 3 → automated_backup
```

### Восстановление из backup

```bash
gunzip < backup_20240101.sql.gz | docker exec -i n8n_postgres psql -U root -d n8n
```

## Обновление N8N

1. В CLI выберите **10** (Обновление N8N)
2. Введите версию (например `1.120.0` или `latest`)
3. Создайте backup (рекомендуется!)
4. Примените изменения через пункт **0**

## Экспорт/Импорт конфигурации

### Экспорт

```bash
# В CLI: 15 → 1 → Укажите путь
```

Создастся JSON файл с вашей конфигурацией.

### Импорт на другом сервере

1. Установите Ultimatum N8N
2. В CLI выберите **15** → **2**
3. Укажите путь к JSON файлу
4. Примените изменения

## Устранение проблем

### Контейнеры не запускаются

```bash
# Проверьте логи
cd .ultimatum/generated
docker-compose logs

# Проверьте порты
netstat -tulpn | grep LISTEN

# Пересоздайте контейнеры
docker-compose down
docker-compose up -d --force-recreate
```

### Проблемы с SSL сертификатами

1. Убедитесь, что DNS настроен правильно
2. Проверьте доступность портов 80 и 443
3. Проверьте логи Traefik:
   ```bash
   docker logs traefik
   ```

### N8N недоступен

1. Проверьте статус контейнера:
   ```bash
   docker ps | grep n8n
   ```

2. Проверьте healthcheck:
   ```bash
   docker inspect n8n | grep -A 10 Health
   ```

3. Проверьте логи:
   ```bash
   docker logs n8n
   ```

## Следующие шаги

- 📖 Изучите [документацию N8N](https://docs.n8n.io)
- 🔧 Создайте свои [N8N workflows](https://docs.n8n.io/workflows/)
- 📦 Разработайте [собственные addons](addon-development.md)
- 💬 Присоединяйтесь к сообществу

## Полезные команды

```bash
# Просмотр всех контейнеров
docker ps -a

# Использование ресурсов
docker stats

# Очистка неиспользуемых образов
docker system prune -a

# Backup volumes
docker run --rm -v n8n_storage:/data -v $(pwd):/backup alpine tar czf /backup/n8n_data.tar.gz /data

# Restore volumes
docker run --rm -v n8n_storage:/data -v $(pwd):/backup alpine tar xzf /backup/n8n_data.tar.gz -C /
```

## Получение помощи

- 📖 [Документация](../README.md)
- 🐛 [GitHub Issues](https://github.com/yourusername/ultimatum-n8n/issues)
- 💬 [Discussions](https://github.com/yourusername/ultimatum-n8n/discussions)

