"""Модуль управления дополнительными JavaScript библиотеками"""

from rich.console import Console
from cli.ui.prompts import ask_text, ask_confirm

console = Console()


def manage_packages(config):
    """Управление дополнительными npm пакетами"""
    console.print("\n[bold cyan]📚 Управление JavaScript библиотеками[/bold cyan]\n")
    
    current_packages = config.get("custom_packages", [])
    
    if current_packages:
        console.print("Установленные пакеты:")
        for pkg in current_packages:
            console.print(f"  • [cyan]{pkg}[/cyan]")
        console.print()
    else:
        console.print("[dim]Дополнительные пакеты не установлены[/dim]\n")
    
    # Популярные пакеты
    console.print("Популярные пакеты:")
    popular = [
        "axios - HTTP клиент",
        "lodash - Утилиты для работы с данными",
        "moment - Работа с датами",
        "uuid - Генерация UUID",
        "cheerio - Парсинг HTML",
        "puppeteer - Автоматизация браузера (уже включен в базовую сборку)",
    ]
    for pkg in popular:
        console.print(f"  • {pkg}")
    console.print()
    
    # Добавление пакетов
    add_more = ask_confirm("Добавить новые пакеты?")
    
    while add_more:
        package_name = ask_text(
            "Введите имя пакета (или имя@версия):",
            default=""
        )
        
        if package_name:
            if package_name not in current_packages:
                current_packages.append(package_name)
                console.print(f"[green]✓[/green] Добавлен пакет: [cyan]{package_name}[/cyan]")
            else:
                console.print(f"[yellow]⚠ Пакет {package_name} уже добавлен[/yellow]")
        
        add_more = ask_confirm("Добавить еще пакет?")
    
    # Удаление пакетов
    if current_packages:
        remove = ask_confirm("Удалить какие-либо пакеты?")
        
        if remove:
            console.print("\nУстановленные пакеты:")
            for i, pkg in enumerate(current_packages, 1):
                console.print(f"  {i}. {pkg}")
            
            remove_input = ask_text(
                "\nВведите номера пакетов для удаления через запятую (например: 1,3):",
                default=""
            )
            
            if remove_input:
                try:
                    indices = [int(x.strip()) - 1 for x in remove_input.split(',')]
                    packages_to_remove = [current_packages[i] for i in indices if 0 <= i < len(current_packages)]
                    
                    for pkg in packages_to_remove:
                        current_packages.remove(pkg)
                        console.print(f"[yellow]✓[/yellow] Удален пакет: [cyan]{pkg}[/cyan]")
                except (ValueError, IndexError):
                    console.print("[red]❌ Неверный формат ввода[/red]")
    
    config.update({"custom_packages": current_packages})
    config.save()
    
    console.print(f"\n[green]✅ Конфигурация пакетов сохранена[/green]")
    console.print(f"Всего пакетов: [cyan]{len(current_packages)}[/cyan]")

