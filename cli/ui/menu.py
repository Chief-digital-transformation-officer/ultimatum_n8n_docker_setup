"""UI Menu components for Ultimatum N8N CLI"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

console = Console()


def display_banner():
    """Отображение баннера приложения"""
    banner = Text()
    banner.append("🚀 ", style="bold cyan")
    banner.append("Ultimatum N8N", style="bold cyan")
    banner.append(" - ", style="dim")
    banner.append("Ultimate N8N Docker Configuration Manager", style="cyan")
    
    console.print()
    console.print(Panel.fit(banner, border_style="cyan"))
    console.print()


def display_main_menu():
    """Отображение главного меню"""
    console.print("[bold yellow]Функции утилиты:[/bold yellow]\n")
    
    menu_items = [
        ("1", "🌐", "Установка/изменение публичных доменов для n8n и сервисов через traefik"),
        ("2", "⚡", "Горизонтальное масштабирование: изменение количества воркеров n8n"),
        ("3", "🎯", "Установка отдельного воркера n8n и домена для webhook"),
        ("4", "🔄", "Добавление multimain режима работы для N8N"),
        ("5", "📚", "Установка дополнительных библиотек для Javascript"),
        ("6", "🗄️ ", "Установка сервисов для обслуживания Postgres: PGadmin и Pgbouncer"),
        ("7", "💾", "Настройка бекапа N8N сервера по расписанию"),
        ("8", "📊", "Установка утилит для мониторинга состояния докера и производительности N8N"),
        ("9", "🔧", "Предустановка Workflow для отслеживания ошибок, бекапа версий флоу N8N"),
        ("10", "🆙", "Обновление N8N"),
        ("11", "🐍", "Подключение Python модуля"),
        ("12", "🌐", "Настройка прокси для списка определенных запросов по домену"),
        ("13", "📦", "Управление Addons (расширенное меню)"),
        ("14", "💼", "Профили установки (быстрая настройка)"),
        ("15", "💾", "Экспорт/Импорт конфигурации в JSON"),
    ]
    
    for num, emoji, description in menu_items:
        console.print(f"[cyan]{num:>2}[/cyan] {emoji} → {description}")
    
    console.print("\n" + "─" * 80)
    console.print("[green] 0[/green]  🚀 → [bold]Применить изменения и перезапустить Docker[/bold]")
    console.print("[red] q[/red]  👋 → Выход")


def display_addon_list(addons, installed_addons):
    """Отображение списка addons в виде таблицы"""
    table = Table(title="📦 Доступные Addons", show_header=True)
    table.add_column("Название", style="cyan", width=25)
    table.add_column("Категория", style="yellow", width=15)
    table.add_column("Описание", width=40)
    table.add_column("Установлен", style="green", width=10, justify="center")
    
    for addon in addons:
        is_installed = "✓" if addon['name'] in installed_addons else "✗"
        description = addon.get('description', '')
        if len(description) > 40:
            description = description[:37] + "..."
        
        table.add_row(
            addon['display_name'],
            addon['category'],
            description,
            is_installed
        )
    
    console.print()
    console.print(table)
    console.print()


def display_addon_menu():
    """Отображение меню управления addons"""
    console.print("\n[bold cyan]📦 Управление Addons[/bold cyan]\n")
    console.print("[cyan] 1[/cyan] → Список доступных addons")
    console.print("[cyan] 2[/cyan] → Визард выбора addons по категориям")
    console.print("[cyan] 3[/cyan] → Установить addon")
    console.print("[cyan] 4[/cyan] → Удалить addon")
    console.print("[cyan] 5[/cyan] → Информация об addon")
    console.print("\n[cyan] 0[/cyan] → Назад в главное меню\n")


def clear_screen():
    """Очистка экрана"""
    console.clear()


def pause():
    """Пауза для ожидания нажатия Enter"""
    console.input("\n[dim]Нажмите Enter для продолжения...[/dim]")

