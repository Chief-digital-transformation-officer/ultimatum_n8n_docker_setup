"""Модуль управления N8N воркерами"""

from rich.console import Console
from cli.ui.prompts import ask_number, ask_text, ask_confirm

console = Console()


def scale_workers(config):
    """Горизонтальное масштабирование воркеров"""
    console.print("\n[bold cyan]⚡ Масштабирование воркеров N8N[/bold cyan]\n")
    
    current_count = config.get("workers_count", 1)
    console.print(f"Текущее количество воркеров: [yellow]{current_count}[/yellow]\n")
    
    new_count = ask_number(
        "Сколько воркеров вы хотите запустить?",
        default=current_count
    )
    
    if new_count < 1:
        console.print("[red]❌ Количество воркеров должно быть >= 1[/red]")
        return
    
    # Если больше 1 воркера, нужен queue mode
    if new_count > 1:
        execution_mode = "queue"
        console.print("\n[yellow]ℹ При использовании нескольких воркеров автоматически включается queue mode[/yellow]")
    else:
        execution_mode = config.get("execution_mode", "regular")
    
    config.update({
        "workers_count": new_count,
        "execution_mode": execution_mode
    })
    
    config.save()
    
    console.print(f"\n[green]✓[/green] Настроено воркеров: [cyan]{new_count}[/cyan]")
    console.print(f"[green]✓[/green] Режим выполнения: [cyan]{execution_mode}[/cyan]")


def configure_webhook_worker(config):
    """Настройка отдельного воркера для webhook"""
    console.print("\n[bold cyan]🎯 Настройка отдельного webhook воркера[/bold cyan]\n")
    
    enable_webhook_worker = ask_confirm(
        "Включить отдельный воркер для webhook?",
        default=config.get("webhook_worker_enabled", False)
    )
    
    if not enable_webhook_worker:
        config.update({"webhook_worker_enabled": False})
        config.save()
        console.print("\n[yellow]Webhook воркер отключен[/yellow]")
        return
    
    # Домен для webhook воркера
    webhook_domain = ask_text(
        "Введите домен для webhook воркера:",
        default=config.get("webhook_worker_domain", f"webhooks.{config.get('domain', '')}")
    )
    
    config.update({
        "webhook_worker_enabled": True,
        "webhook_worker_domain": webhook_domain,
        "execution_mode": "queue"  # Требуется queue mode
    })
    
    config.save()
    
    console.print(f"\n[green]✓[/green] Webhook воркер включен")
    console.print(f"[green]✓[/green] Домен: [cyan]{webhook_domain}[/cyan]")

