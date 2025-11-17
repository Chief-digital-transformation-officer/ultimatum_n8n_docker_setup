"""Модуль обновления N8N"""

from rich.console import Console
from cli.ui.prompts import ask_text, ask_confirm

console = Console()


def update_n8n(config):
    """Обновление версии N8N"""
    console.print("\n[bold cyan]🆙 Обновление N8N[/bold cyan]\n")
    
    current_version = config.get("n8n_version", "latest")
    console.print(f"Текущая версия: [yellow]{current_version}[/yellow]\n")
    
    console.print("Доступные варианты:")
    console.print("  • [cyan]latest[/cyan] - последняя стабильная версия")
    console.print("  • [cyan]1.115.3[/cyan] - конкретная версия")
    console.print("  • [cyan]next[/cyan] - beta версия\n")
    
    new_version = ask_text(
        "Введите желаемую версию N8N:",
        default="latest"
    )
    
    if new_version == current_version:
        console.print("\n[yellow]Версия не изменилась[/yellow]")
        return
    
    # Предупреждение о бекапе
    console.print("\n[yellow]⚠ ВАЖНО: Перед обновлением рекомендуется:[/yellow]")
    console.print("  1. Создать бекап базы данных")
    console.print("  2. Создать бекап workflows")
    console.print("  3. Остановить N8N")
    console.print()
    
    confirm = ask_confirm("Вы создали бекап и готовы продолжить?")
    
    if not confirm:
        console.print("\n[yellow]Обновление отменено[/yellow]")
        return
    
    config.update({"n8n_version": new_version})
    config.save()
    
    console.print(f"\n[green]✓[/green] Версия N8N обновлена: [cyan]{new_version}[/cyan]")
    console.print("\n[yellow]Для применения изменений выполните:[/yellow]")
    console.print("  1. Примените изменения (пункт 0 в главном меню)")
    console.print("  2. Docker пересоберет образ с новой версией N8N")

