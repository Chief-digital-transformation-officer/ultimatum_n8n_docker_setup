# ⚡ Быстрый старт Ultimatum N8N

## За 5 минут до работающего N8N

### Шаг 1: Клонирование

```bash
git clone https://github.com/yourusername/ultimatum-n8n.git
cd ultimatum-n8n
```

### Шаг 2: Запуск CLI

```bash
./run.sh
```

Или вручную:
```bash
pip install -r cli/requirements.txt
python cli/main.py
```

### Шаг 3: Выбор профиля

В меню выберите **14** → Профили → **standard**

### Шаг 4: Настройка домена (опционально)

Выберите **1** → Введите домен или оставьте пустым для localhost

### Шаг 5: Применить

Выберите **0** → Подтвердите → Готово!

## Доступ к N8N

- **С доменом**: https://ваш-домен.com
- **Локально**: http://localhost:5678

## Что дальше?

- 📖 Читайте [Getting Started](docs/getting-started.md)
- 🔧 Настраивайте через меню
- 📦 Добавляйте addons
- 🚀 Создавайте workflows!

## Проблемы?

```bash
# Проверьте статус
cd .ultimatum/generated
docker-compose ps

# Посмотрите логи
docker-compose logs -f n8n
```

## Помощь

- 📖 [Документация](README.md)
- 🐛 [Issues](https://github.com/yourusername/ultimatum-n8n/issues)

