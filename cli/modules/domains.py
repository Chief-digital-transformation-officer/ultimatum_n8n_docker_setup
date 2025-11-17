"""Модуль настройки доменов для N8N"""

from rich.console import Console
from cli.ui.prompts import ask_text, ask_confirm

console = Console()


def configure(config):
    """Настройка доменов для N8N и сервисов"""
    console.print("\n[bold cyan]🌐 Настройка доменов[/bold cyan]\n")
    
    # Текущий домен
    current_domain = config.get("domain", "")
    if current_domain:
        console.print(f"Текущий домен: [yellow]{current_domain}[/yellow]\n")
    
    # Новый домен для N8N
    domain = ask_text(
        "Введите домен для N8N:",
        default=current_domain
    )
    
    # Email для Let's Encrypt
    email = ask_text(
        "Email для Let's Encrypt сертификатов:",
        default=config.get("letsencrypt_email", "")
    )
    
    # Отдельный домен для webhook (опционально)
    webhook_separate = ask_confirm(
        "Использовать отдельный домен для webhook?"
    )
    
    webhook_domain = domain
    if webhook_separate:
        webhook_domain = ask_text(
            "Введите домен для webhook:",
            default=f"webhooks.{domain}"
        )
    
    # Сохраняем в конфиг
    config.update({
        "domain": domain,
        "letsencrypt_email": email,
        "webhook_domain": webhook_domain,
        "webhook_separate": webhook_separate
    })
    
    config.save()
    
    console.print(f"\n[green]✓[/green] Домены сохранены:")
    console.print(f"  • N8N: [cyan]{domain}[/cyan]")
    console.print(f"  • Webhook: [cyan]{webhook_domain}[/cyan]")
    console.print(f"  • Let's Encrypt Email: [cyan]{email}[/cyan]")

