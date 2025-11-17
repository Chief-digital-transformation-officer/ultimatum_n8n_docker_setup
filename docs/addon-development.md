# 📦 Руководство по разработке Addons

## Введение

Addons в Ultimatum N8N - это модульные расширения, которые добавляют дополнительные сервисы и функциональность к базовой установке N8N. Система addons построена на стандартизированном манифесте `addon.yaml`, который описывает зависимости, конфигурацию и интеграцию с основной системой.

## Структура Addon

Каждый addon должен находиться в директории `addons/{category}/{addon_name}/` и содержать как минимум:

```
addons/
└── category/
    └── your_addon/
        ├── addon.yaml              # Обязательный манифест
        ├── docker-compose.yml      # Docker Compose конфигурация
        ├── Dockerfile              # (опционально) Кастомный образ
        ├── .env.template           # (опционально) Шаблон переменных
        ├── README.md               # (опционально) Документация
        └── config/                 # (опционально) Конфиг файлы
```

## Манифест addon.yaml

### Базовая структура

```yaml
# Обязательные поля
name: addon_name                    # Уникальное имя (lowercase, без пробелов)
display_name: "Addon Display Name"  # Красивое имя для отображения
description: "Описание addon"       # Краткое описание функциональности
version: "1.0.0"                    # Версия addon
author: "Your Name"                 # Автор
category: "category_name"           # Категория addon

# Зависимости от базовых сервисов
dependencies:
  - postgres                        # Список требуемых сервисов
  - redis

# Что предоставляет addon
provides:
  services:                         # Список Docker сервисов
    - service-name
  ports:                            # Используемые порты
    - "8080:8080"
  volumes:                          # Volumes для данных
    - addon_data
  networks:                         # Сети
    - n8n-network

# Интеграция с основным docker-compose
integration:
  mode: merge                       # merge | external | standalone

# Конфигурация
configuration:
  env_vars:                         # Переменные окружения
    - name: ENV_VAR_NAME
      description: "Описание"
      default: "значение"
      required: true

# Traefik интеграция (если нужен публичный доступ)
traefik:
  enabled: true
  subdomain: addon
  port: 8080

# Hooks для автоматизации
hooks:
  pre_install: []
  post_install: []
  pre_uninstall: []

# Совместимость
compatibility:
  n8n_version: ">=1.0.0"
  docker_compose_version: ">=3.8"
```

### Подробное описание полей

#### Режимы интеграции

**1. merge** - Добавляет сервисы в основной docker-compose.yml

```yaml
integration:
  mode: merge
  merge:
    services:
      - service1
      - service2
    volumes:
      - volume1
    networks:
      - network1
```

**2. external** - Создает отдельный docker-compose с подключением к основной сети

```yaml
integration:
  mode: external
  external:
    network: n8n_default
```

**3. standalone** - Полностью независимый запуск

```yaml
integration:
  mode: standalone
```

#### Переменные окружения

```yaml
configuration:
  env_vars:
    - name: SERVICE_PORT
      description: "Порт сервиса"
      default: "8080"
      required: true
    
    - name: API_KEY
      description: "API ключ для доступа"
      default: ""
      required: false
```

#### Конфигурационные файлы

```yaml
configuration:
  files:
    - source: config.conf           # Файл в директории addon
      target: service/config.conf   # Путь назначения в .ultimatum/generated/
      description: "Конфигурация сервиса"
```

#### Traefik labels

Для сервисов, требующих публичный доступ:

```yaml
traefik:
  enabled: true
  subdomain: myservice              # myservice.example.com
  port: 8080                        # Внутренний порт сервиса
  middlewares:
    - auth                          # Дополнительные middlewares
```

#### Hooks

Выполняются команды shell при установке/удалении:

```yaml
hooks:
  pre_install:
    - echo "Подготовка к установке..."
    - mkdir -p /data/addon
  
  post_install:
    - echo "Addon установлен!"
    - docker exec n8n npm install some-package
  
  pre_uninstall:
    - echo "Создание бекапа..."
    - docker exec addon backup.sh
```

## Примеры Addons

### Пример 1: Простой веб-сервис

```yaml
# addons/tools/webhook_relay/addon.yaml
name: webhook_relay
display_name: "Webhook Relay"
description: "Сервис для приема и ретрансляции webhook"
version: "1.0.0"
category: "tools"

dependencies: []

provides:
  services:
    - webhook-relay
  ports:
    - "9000:9000"

integration:
  mode: merge
  merge:
    services:
      - webhook-relay

configuration:
  env_vars:
    - name: RELAY_PORT
      description: "Порт для webhook"
      default: "9000"
      required: true

traefik:
  enabled: true
  subdomain: webhooks
  port: 9000
```

```yaml
# addons/tools/webhook_relay/docker-compose.yml
services:
  webhook-relay:
    image: webhookrelay/webhookrelayd:latest
    container_name: webhook_relay
    restart: unless-stopped
    environment:
      RELAY_PORT: ${RELAY_PORT:-9000}
    ports:
      - "9000:9000"
    networks:
      - n8n-network

networks:
  n8n-network:
    external: true
```

### Пример 2: Addon с базой данных

```yaml
# addons/database/mongodb/addon.yaml
name: mongodb
display_name: "MongoDB"
description: "MongoDB база данных для хранения данных N8N workflows"
version: "1.0.0"
category: "database"

dependencies: []

provides:
  services:
    - mongodb
  ports:
    - "27017:27017"
  volumes:
    - mongo_data

integration:
  mode: merge
  merge:
    services:
      - mongodb
    volumes:
      - mongo_data

configuration:
  env_vars:
    - name: MONGO_INITDB_ROOT_USERNAME
      description: "Root username"
      default: "root"
      required: true
    
    - name: MONGO_INITDB_ROOT_PASSWORD
      description: "Root password"
      default: "password"
      required: true

traefik:
  enabled: false

hooks:
  post_install:
    - echo "MongoDB установлен. Connection string: mongodb://root:password@mongodb:27017"
```

### Пример 3: Addon с кастомным образом

```yaml
# addons/compute/node_runner/addon.yaml
name: node_runner
display_name: "Node.js Runner"
description: "Сервис для выполнения Node.js скриптов"
version: "1.0.0"
category: "compute"

dependencies: []

provides:
  services:
    - node-runner
  ports:
    - "3000:3000"

integration:
  mode: merge
  merge:
    services:
      - node-runner

configuration:
  env_vars:
    - name: NODE_ENV
      description: "Node environment"
      default: "production"
      required: true
```

```dockerfile
# addons/compute/node_runner/Dockerfile
FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

EXPOSE 3000

CMD ["node", "server.js"]
```

## Категории Addons

Рекомендуемые категории для организации:

- **compute** - Вычислительные сервисы (Python, Node.js runners)
- **database** - Базы данных и утилиты (PgAdmin, MongoDB)
- **monitoring** - Мониторинг и логирование (Grafana, Beszel)
- **proxy** - Прокси серверы (Squid, Nginx)
- **backup** - Резервное копирование
- **workflow** - Готовые N8N workflows
- **external_services** - Внешние сервисы (Directus, Supabase)
- **tools** - Различные утилиты

## Тестирование Addon

### Локальное тестирование

1. Создайте addon в `addons/{category}/{name}/`
2. Запустите CLI: `python cli/main.py`
3. Выберите "Управление Addons" → "Список"
4. Проверьте, что ваш addon отображается
5. Установите addon
6. Проверьте, что сервисы запустились: `docker ps`

### Проверка манифеста

```python
# test_addon.py
import yaml

with open('addons/category/name/addon.yaml') as f:
    manifest = yaml.safe_load(f)

# Обязательные поля
assert 'name' in manifest
assert 'display_name' in manifest
assert 'description' in manifest
assert 'version' in manifest
assert 'category' in manifest

print("✓ Манифест валиден!")
```

## Best Practices

### 1. Именование

- Используйте lowercase для `name`
- Используйте понятные display_name
- Краткие, но информативные описания

### 2. Зависимости

- Явно указывайте все зависимости
- Проверяйте доступность портов
- Документируйте требования

### 3. Переменные окружения

- Предоставляйте разумные default значения
- Документируйте каждую переменную
- Используйте понятные имена

### 4. Docker Compose

- Используйте официальные образы где возможно
- Указывайте версии образов (не используйте latest в production)
- Правильно настраивайте networks
- Добавляйте healthchecks

### 5. Документация

- Создайте README.md в директории addon
- Опишите как использовать addon
- Приведите примеры конфигурации

### 6. Безопасность

- Не храните секреты в манифесте
- Используйте env переменные для паролей
- Ограничивайте доступ к сервисам

## Публикация Addon

1. Создайте Pull Request в основной репозиторий
2. Убедитесь, что addon следует стандарту
3. Добавьте документацию и примеры
4. Дождитесь review и merge

## Поддержка

Если у вас возникли вопросы:
- Откройте Issue на GitHub
- Изучите существующие addons как примеры
- Читайте основную документацию

## Примеры существующих addons

См. директорию `addons/` для готовых примеров:
- `compute/strong_python` - Python микросервис
- `database/pgadmin` - PgAdmin интерфейс
- `monitoring/beszel` - Мониторинг
- `proxy/squid` - Squid прокси
- `backup/automated_backup` - Автобекап

