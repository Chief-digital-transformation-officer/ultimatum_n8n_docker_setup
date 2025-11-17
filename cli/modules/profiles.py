"""Модуль работы с профилями установки"""

import json
from pathlib import Path
from rich.console import Console
from cli.ui.prompts import ask_select, ask_confirm

console = Console()


def select_profile(config):
    """Выбор и применение профиля установки"""
    console.print("\n[bold cyan]💼 Профили установки[/bold cyan]\n")
    
    profiles_dir = Path(config.get("base_path")) / "profiles"
    
    # Встроенные профили
    built_in_profiles = {
        "minimal": {
            "name": "Минимальная установка",
            "description": "N8N + PostgreSQL + Redis",
            "config": {
                "workers_count": 1,
                "multimain_enabled": False,
                "execution_mode": "regular"
            },
            "addons": []
        },
        "standard": {
            "name": "Стандартная установка",
            "description": "N8N + 2 воркера + PgAdmin + Monitoring",
            "config": {
                "workers_count": 2,
                "multimain_enabled": False,
                "execution_mode": "queue"
            },
            "addons": ["pgadmin", "beszel"]
        },
        "production": {
            "name": "Production установка",
            "description": "MultiMain + Воркеры + Backup + Monitoring + PgBouncer",
            "config": {
                "workers_count": 3,
                "multimain_enabled": True,
                "main_count": 2,
                "execution_mode": "queue"
            },
            "addons": ["pgadmin", "pgbouncer", "automated_backup", "beszel"]
        },
        "ultimate": {
            "name": "Ultimate установка",
            "description": "Все включено: MultiMain, Воркеры, Python, Proxy, Backup, Monitoring",
            "config": {
                "workers_count": 4,
                "multimain_enabled": True,
                "main_count": 3,
                "execution_mode": "queue"
            },
            "addons": [
                "pgadmin", "pgbouncer", "automated_backup", 
                "beszel", "strong_python", "squid"
            ]
        }
    }
    
    # Показываем доступные профили
    console.print("Доступные профили:\n")
    for key, profile in built_in_profiles.items():
        console.print(f"[cyan]{key}[/cyan] - {profile['name']}")
        console.print(f"  [dim]{profile['description']}[/dim]")
        console.print()
    
    profile_choices = [
        f"{key} - {profile['name']}" 
        for key, profile in built_in_profiles.items()
    ]
    
    selected = ask_select(
        "Выберите профиль:",
        choices=profile_choices
    )
    
    profile_key = selected.split(' - ')[0]
    profile = built_in_profiles[profile_key]
    
    # Показываем детали профиля
    console.print(f"\n[bold]Профиль: {profile['name']}[/bold]")
    console.print(f"[dim]{profile['description']}[/dim]\n")
    
    console.print("Конфигурация:")
    for key, value in profile['config'].items():
        console.print(f"  • {key}: [cyan]{value}[/cyan]")
    
    if profile['addons']:
        console.print(f"\nБудут установлены addons:")
        for addon in profile['addons']:
            console.print(f"  • [cyan]{addon}[/cyan]")
    
    console.print()
    
    # Подтверждение
    confirm = ask_confirm("Применить этот профиль?")
    
    if not confirm:
        console.print("\n[yellow]Применение профиля отменено[/yellow]")
        return
    
    # Применяем конфигурацию
    config.update(profile['config'])
    config.save()
    
    console.print("\n[green]✓[/green] Базовая конфигурация применена")
    
    # Устанавливаем addons
    if profile['addons']:
        console.print("\n[cyan]Установка addons...[/cyan]\n")
        
        from cli.core.addon_manager import AddonManager
        from cli.utils.helpers import get_addons_dir
        
        addon_manager = AddonManager(get_addons_dir(), config)
        
        for addon_name in profile['addons']:
            try:
                addon_manager.install_addon(addon_name)
            except Exception as e:
                console.print(f"[yellow]⚠ Не удалось установить {addon_name}: {e}[/yellow]")
    
    console.print(f"\n[green]✅ Профиль '{profile['name']}' успешно применен![/green]")


def export_profile(config):
    """Экспорт текущей конфигурации как профиль"""
    console.print("\n[bold cyan]💾 Экспорт профиля[/bold cyan]\n")
    
    from cli.ui.prompts import ask_text
    
    profile_name = ask_text("Название профиля:", default="my_profile")
    profile_description = ask_text("Описание профиля:", default="")
    
    profile_data = {
        "name": profile_name,
        "description": profile_description,
        "config": {
            "n8n_version": config.get("n8n_version"),
            "workers_count": config.get("workers_count"),
            "multimain_enabled": config.get("multimain_enabled"),
            "main_count": config.get("main_count"),
            "execution_mode": config.get("execution_mode"),
        },
        "addons": config.get("installed_addons", [])
    }
    
    output_path = Path(config.get("base_path")) / "profiles" / f"{profile_name}.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(profile_data, f, indent=2, ensure_ascii=False)
    
    console.print(f"\n[green]✅ Профиль экспортирован в {output_path}[/green]")

