"""Модуль настройки MultiMain режима для N8N"""

from rich.console import Console
from cli.ui.prompts import ask_confirm, ask_number

console = Console()


def configure(config):
    """Настройка MultiMain режима"""
    console.print("\n[bold cyan]🔄 Настройка MultiMain режима[/bold cyan]\n")
    console.print("[dim]MultiMain режим позволяет запустить несколько инстансов N8N main процесса[/dim]")
    console.print("[dim]для высокой доступности и балансировки нагрузки.[/dim]\n")
    
    enable_multimain = ask_confirm(
        "Включить MultiMain режим?",
        default=config.get("multimain_enabled", False)
    )
    
    if not enable_multimain:
        config.update({
            "multimain_enabled": False,
            "main_count": 1
        })
        config.save()
        console.print("\n[yellow]MultiMain режим отключен[/yellow]")
        return
    
    # Количество main процессов
    main_count = ask_number(
        "Количество main процессов (рекомендуется 2-3):",
        default=config.get("main_count", 2)
    )
    
    if main_count < 2:
        console.print("[yellow]⚠ Для MultiMain режима требуется минимум 2 main процесса[/yellow]")
        main_count = 2
    
    config.update({
        "multimain_enabled": True,
        "main_count": main_count,
        "execution_mode": "queue"  # MultiMain требует queue mode
    })
    
    config.save()
    
    console.print(f"\n[green]✓[/green] MultiMain режим включен")
    console.print(f"[green]✓[/green] Main процессов: [cyan]{main_count}[/cyan]")
    console.print(f"[green]✓[/green] Режим выполнения: [cyan]queue[/cyan]")

