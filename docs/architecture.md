# 🏗️ Архитектура Ultimatum N8N

## Обзор

Ultimatum N8N построен на модульной архитектуре, которая позволяет легко расширять функциональность через систему addons и управлять сложными конфигурациями N8N через интерактивный CLI интерфейс.

## Основные компоненты

### 1. CLI Interface (cli/)

Интерактивный командный интерфейс для управления N8N установкой.

```
cli/
├── main.py              # Entry point, главное меню
├── core/                # Ядро системы
├── modules/             # Модули функций
├── commands/            # CLI команды
├── ui/                  # UI компоненты
└── utils/               # Утилиты
```

#### core/

**ConfigManager** - Управление конфигурацией
- Чтение/запись config.json
- Управление состоянием (state.json)
- EnvManager для генерации .env файлов

**AddonManager** - Управление addons
- Сканирование директории addons/
- Валидация манифестов addon.yaml
- Установка/удаление addons
- Управление зависимостями

**DockerComposer** - Композиция Docker Compose
- Загрузка базового docker-compose.yml
- Merge сервисов из addons
- Создание external/standalone compose файлов
- Обновление доменов и labels

#### modules/

Модули для каждой функции из README:
- `domains.py` - Настройка доменов
- `workers.py` - Управление воркерами
- `multimain.py` - MultiMain режим
- `packages.py` - NPM пакеты
- `updater.py` - Обновление N8N
- `profiles.py` - Профили установки

#### ui/

UI компоненты на базе Rich:
- `menu.py` - Отображение меню
- `prompts.py` - Интерактивные промпты (questionary)

## Поток данных

```
┌─────────────────────────────────────────────────────┐
│                   User Input                        │
└────────────────────┬────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────┐
│                 CLI Menu (main.py)                  │
│              ┌──────────────────┐                   │
│              │ Module Handlers  │                   │
│              └────────┬─────────┘                   │
└───────────────────────┼─────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
┌───────▼────────┐ ┌───▼─────┐  ┌─────▼──────┐
│ ConfigManager  │ │  Addon  │  │   Docker   │
│                │ │ Manager │  │  Composer  │
└───────┬────────┘ └───┬─────┘  └─────┬──────┘
        │              │              │
        └──────────────┼──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │    .ultimatum/config.json   │
        │    .ultimatum/state.json    │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │  .ultimatum/generated/      │
        │  ├── docker-compose.yml     │
        │  ├── .env                   │
        │  └── Dockerfile             │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │      Docker Compose         │
        │  ┌────────────────────────┐ │
        │  │  N8N + Services        │ │
        │  └────────────────────────┘ │
        └─────────────────────────────┘
```

## Система Addons

### Архитектура Addon

```
addons/
└── {category}/
    └── {addon_name}/
        ├── addon.yaml           # Манифест
        ├── docker-compose.yml   # Сервисы
        ├── Dockerfile           # (опционально)
        └── config/              # (опционально)
```

### Жизненный цикл Addon

1. **Сканирование** - AddonManager сканирует addons/ при старте
2. **Валидация** - Проверка addon.yaml на корректность
3. **Установка**:
   - Pre-install hooks
   - Merge/External/Standalone интеграция
   - Добавление env переменных
   - Копирование конфиг файлов
   - Post-install hooks
4. **Использование** - Addon работает как часть N8N инфраструктуры
5. **Удаление**:
   - Pre-uninstall hooks
   - Удаление сервисов
   - Очистка конфигурации

### Режимы интеграции

**Merge Mode**
```
Base docker-compose.yml + Addon services → Unified docker-compose.yml
```

**External Mode**
```
Base docker-compose.yml (running)
     ↕ network
Addon docker-compose.{name}.yml (separate file)
```

**Standalone Mode**
```
Base docker-compose.yml (independent)
Addon docker-compose.yml (independent)
```

## Генерация конфигурации

### Процесс

1. Пользователь вносит изменения через CLI
2. Изменения сохраняются в `config.json`
3. При "Применить изменения" (пункт 0):
   - DockerComposer генерирует docker-compose.yml
   - EnvManager генерирует .env
   - Jinja2 генерирует Dockerfile
4. Docker Compose применяет изменения

### Шаблонизация

```python
# Dockerfile генерируется из Jinja2 шаблона
FROM docker.n8n.io/n8nio/n8n:{{ n8n_version }}

{% if custom_packages %}
RUN npm install -g {% for pkg in custom_packages %}{{ pkg }} {% endfor %}
{% endif %}
```

## Структура конфигурации

### config.json

```json
{
  "version": "1.0.0",
  "n8n_version": "latest",
  "domain": "n8n.example.com",
  "workers_count": 2,
  "multimain_enabled": false,
  "execution_mode": "queue",
  "installed_addons": ["pgadmin", "beszel"],
  "custom_packages": ["axios", "lodash"],
  "used_ports": [80, 443, 5678, 5432]
}
```

### state.json

```json
{
  "initialized": true,
  "last_update": "2024-01-01T12:00:00",
  "deployment_status": "deployed"
}
```

## Docker архитектура

### Базовые сервисы

```
┌─────────────────────────────────────────────┐
│              Traefik (Reverse Proxy)        │
│         SSL Termination, Routing            │
└────────┬─────────────────┬──────────────────┘
         │                 │
┌────────▼──────┐   ┌──────▼────────┐
│  N8N Main 1   │   │  N8N Main 2   │  (MultiMain)
│  (5678)       │   │  (5678)       │
└───────┬───────┘   └───────┬───────┘
        │                   │
        └───────────┬───────┘
                    │
    ┌───────────────┼───────────────┐
    │               │               │
┌───▼────┐   ┌─────▼─────┐   ┌─────▼────┐
│Worker 1│   │  Worker 2 │   │ Worker 3 │
└───┬────┘   └─────┬─────┘   └─────┬────┘
    │              │               │
    └──────────────┼───────────────┘
                   │
    ┌──────────────┼──────────────┐
    │              │              │
┌───▼────┐   ┌────▼─────┐   ┌────▼────┐
│Postgres│   │  Redis   │   │ Addons  │
│ (5432) │   │  (6379)  │   │         │
└────────┘   └──────────┘   └─────────┘
```

### Networks

- `n8n-network` - Основная сеть для всех сервисов
- External networks для standalone addons

### Volumes

- `n8n_storage` - Данные N8N (workflows, credentials)
- `db_storage` - PostgreSQL данные
- `redis_storage` - Redis данные
- `traefik_data` - SSL сертификаты
- Addon-specific volumes

## Безопасность

### Secrets Management

- Пароли генерируются автоматически через `generators.py`
- Хранятся в `.env` файле (не коммитится)
- Encryption key для N8N генерируется UUID

### Network Isolation

- Все сервисы в приватной Docker сети
- Только Traefik exposed на 80/443
- Внутренние сервисы недоступны извне

### SSL/TLS

- Автоматические Let's Encrypt сертификаты через Traefik
- HTTPS редирект
- HSTS headers

## Масштабируемость

### Horizontal Scaling

- **Workers**: 1-N воркеров для обработки задач
- **MultiMain**: 2-N main процессов для HA
- **Queue Mode**: Redis для распределения задач

### Vertical Scaling

- Resource limits через Docker Compose
- PgBouncer для connection pooling
- Redis для кэширования

## Мониторинг

### Healthchecks

Все сервисы имеют healthcheck:
```yaml
healthcheck:
  test: ["CMD", "node", "/healthcheck.js"]
  interval: 5s
  timeout: 5s
  retries: 10
```

### Metrics

- Beszel для Docker мониторинга
- PostgreSQL performance через PgAdmin
- N8N встроенные метрики

## Backup стратегия

### Automated Backup addon

- Scheduled PostgreSQL dumps
- Rotation политика (7 дней по умолчанию)
- Опциональная загрузка в S3

### Manual Backup

```bash
# Database
docker exec -t n8n_postgres pg_dump -U root n8n > backup.sql

# N8N data
docker run --rm -v n8n_storage:/data -v $(pwd):/backup \
  alpine tar czf /backup/n8n_data.tar.gz /data
```

## Extensibility

### Добавление новых модулей

1. Создайте модуль в `cli/modules/`
2. Добавьте обработчик в `main.py`
3. Обновите меню в `ui/menu.py`

### Добавление новых addons

1. Создайте структуру в `addons/{category}/{name}/`
2. Напишите `addon.yaml`
3. Добавьте `docker-compose.yml`
4. AddonManager автоматически обнаружит

## Performance

### CLI Performance

- Lazy loading модулей
- Кэширование addon сканирования
- Минимальные зависимости

### Docker Performance

- Multi-stage builds для минимальных образов
- Health checks для быстрого failover
- Connection pooling через PgBouncer

## Future Enhancements

### Planned Features

- [ ] Kubernetes поддержка
- [ ] GitHub Actions интеграция
- [ ] Remote management через API
- [ ] Web UI для CLI
- [ ] Telegram bot для управления
- [ ] Автоматическое масштабирование
- [ ] Marketplace для addons

### Community Addons

- Directus интеграция
- Supabase интеграция
- Prometheus + Grafana
- Cloudflare Tunnel
- Custom OAuth providers

## Best Practices

### Development

1. Следуйте структуре проекта
2. Документируйте новый код
3. Добавляйте type hints
4. Пишите docstrings
5. Тестируйте перед коммитом

### Deployment

1. Используйте production профиль
2. Настройте backup
3. Мониторьте ресурсы
4. Регулярно обновляйте
5. Храните конфигурацию в git

### Security

1. Регулярно обновляйте образы
2. Используйте сильные пароли
3. Ограничивайте доступ к портам
4. Настройте firewall
5. Включите backup

## Troubleshooting

### Debug Mode

Добавьте в CLI:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Common Issues

- **Port conflicts**: Проверьте `used_ports` в config.json
- **Addon не устанавливается**: Проверьте dependencies
- **Docker не запускается**: Проверьте логи через `docker logs`

## Contributing

См. [CONTRIBUTING.md](../CONTRIBUTING.md) для деталей о процессе разработки.

