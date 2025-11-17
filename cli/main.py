#!/usr/bin/env python3
"""
Ultimatum N8N - Ultimate N8N Docker Configuration Manager
Main CLI Entry Point
"""

import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel

# Добавляем путь к модулям
sys.path.insert(0, str(Path(__file__).parent.parent))

from cli.core.config_manager import ConfigManager, EnvManager
from cli.core.docker_composer import DockerComposer
from cli.ui.menu import display_banner, display_main_menu, clear_screen, pause
from cli.ui.prompts import ask_confirm
from cli.modules import domains, workers, multimain, packages, updater, profiles
from cli.commands import addon
from cli.utils.helpers import get_project_root, ensure_directory

console = Console()


def apply_changes(config: ConfigManager):
    """Применение изменений и перезапуск Docker"""
    console.print("\n[bold yellow]🔄 Применение изменений...[/bold yellow]\n")
    
    generated_dir = Path(config.get("base_path")) / ".ultimatum" / "generated"
    ensure_directory(generated_dir)
    
    try:
        # Генерируем конфигурационные файлы
        with console.status("[bold green]Генерация docker-compose.yml..."):
            composer = DockerComposer(config)
            composer.generate()
        
        with console.status("[bold green]Генерация .env файла..."):
            env_manager = EnvManager(config)
            env_manager.generate()
        
        with console.status("[bold green]Генерация Dockerfile..."):
            generate_dockerfile(config)
        
        console.print("[green]✓[/green] Все конфигурационные файлы созданы\n")
        
        # Показываем что было сгенерировано
        console.print("Сгенерированные файлы:")
        console.print(f"  • {generated_dir / 'docker-compose.yml'}")
        console.print(f"  • {generated_dir / '.env'}")
        console.print(f"  • {generated_dir / 'Dockerfile'}")
        console.print()
        
        # Спрашиваем подтверждение
        if ask_confirm("Перезапустить Docker контейнеры?"):
            import subprocess
            
            deploy_dir = generated_dir
            
            with console.status("[bold green]Остановка контейнеров..."):
                result = subprocess.run(
                    ["docker-compose", "down"],
                    cwd=deploy_dir,
                    capture_output=True,
                    text=True
                )
                if result.returncode != 0 and "No such file" not in result.stderr:
                    console.print(f"[yellow]⚠ {result.stderr}[/yellow]")
            
            with console.status("[bold green]Пересборка образов..."):
                result = subprocess.run(
                    ["docker-compose", "build", "--no-cache"],
                    cwd=deploy_dir,
                    capture_output=True,
                    text=True
                )
                if result.returncode != 0:
                    console.print(f"[red]❌ Ошибка сборки: {result.stderr}[/red]")
                    return
            
            with console.status("[bold green]Запуск контейнеров..."):
                result = subprocess.run(
                    ["docker-compose", "up", "-d"],
                    cwd=deploy_dir,
                    capture_output=True,
                    text=True
                )
                if result.returncode != 0:
                    console.print(f"[red]❌ Ошибка запуска: {result.stderr}[/red]")
                    return
            
            console.print("\n[bold green]✅ Docker контейнеры успешно перезапущены![/bold green]")
            
            # Обновляем статус
            config.state['deployment_status'] = 'deployed'
            config.save_state()
        else:
            console.print("\n[yellow]Перезапуск отменен. Файлы сгенерированы, но не применены.[/yellow]")
    
    except Exception as e:
        console.print(f"\n[red]❌ Ошибка: {e}[/red]")
        import traceback
        console.print(f"[dim]{traceback.format_exc()}[/dim]")


def generate_dockerfile(config: ConfigManager):
    """Генерация Dockerfile с кастомными пакетами"""
    from jinja2 import Template
    
    dockerfile_template = """FROM docker.n8n.io/n8nio/n8n:{{ n8n_version }}

USER root

# Установка системных пакетов и Chromium для Puppeteer
RUN apk update && \\
    apk add --no-cache \\
      chromium \\
      nss \\
      freetype \\
      harfbuzz \\
      ca-certificates \\
      ttf-freefont{% if custom_packages %} && \\
    npm install -g {% for pkg in custom_packages %}{{ pkg }} {% endfor %}&& \\
    rm -rf /var/cache/apk/*{% else %} && \\
    rm -rf /var/cache/apk/*{% endif %}

ENV PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium-browser \\
    PUPPETEER_SKIP_DOWNLOAD=true

USER node
"""
    
    template = Template(dockerfile_template)
    dockerfile_content = template.render(
        n8n_version=config.get("n8n_version", "latest"),
        custom_packages=config.get("custom_packages", [])
    )
    
    output_path = Path(config.get("base_path")) / ".ultimatum" / "generated" / "Dockerfile"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(dockerfile_content)


def export_import_menu(config: ConfigManager):
    """Меню экспорта/импорта конфигурации"""
    console.print("\n[bold cyan]💾 Экспорт/Импорт конфигурации[/bold cyan]\n")
    console.print("1 → Экспортировать текущую конфигурацию")
    console.print("2 → Импортировать конфигурацию")
    console.print("0 → Назад\n")
    
    choice = console.input("[bold cyan]Выберите [1-2, 0]:[/bold cyan] ").strip()
    
    if choice == '1':
        from cli.ui.prompts import ask_text
        output = ask_text("Путь для экспорта:", default="config_export.json")
        config.export_config(Path(output))
    elif choice == '2':
        from cli.ui.prompts import ask_text
        input_file = ask_text("Путь к файлу конфигурации:", default="config_export.json")
        if Path(input_file).exists():
            config.import_config(Path(input_file))
        else:
            console.print(f"[red]❌ Файл не найден: {input_file}[/red]")


def main_menu():
    """Главное меню CLI утилиты"""
    
    # Инициализация конфига
    config = ConfigManager()
    
    # Проверяем инициализацию
    if not config.state.get('initialized'):
        console.print("\n[yellow]Первый запуск Ultimatum N8N![/yellow]\n")
        if ask_confirm("Инициализировать новый проект?"):
            config.state['initialized'] = True
            config.save_state()
            console.print("[green]✓[/green] Проект инициализирован\n")
        else:
            console.print("[yellow]Инициализация отменена[/yellow]")
            return
    
    # Меню опций с обработчиками
    menu_handlers = {
        '1': lambda: domains.configure(config),
        '2': lambda: workers.scale_workers(config),
        '3': lambda: workers.configure_webhook_worker(config),
        '4': lambda: multimain.configure(config),
        '5': lambda: packages.manage_packages(config),
        '6': lambda: quick_install_addons(config, ['pgadmin', 'pgbouncer']),
        '7': lambda: quick_install_addons(config, ['automated_backup']),
        '8': lambda: quick_install_addons(config, ['beszel']),
        '9': lambda: quick_install_addons(config, ['error_monitoring', 'github_sync']),
        '10': lambda: updater.update_n8n(config),
        '11': lambda: quick_install_addons(config, ['strong_python']),
        '12': lambda: quick_install_addons(config, ['squid']),
        '13': lambda: addon.addon_menu(config),
        '14': lambda: profiles.select_profile(config),
        '15': lambda: export_import_menu(config),
    }
    
    while True:
        clear_screen()
        display_banner()
        display_main_menu()
        
        # Показываем текущую конфигурацию
        config.display_current_state()
        
        choice = console.input("\n[bold cyan]Выберите действие [1-15, 0, q]:[/bold cyan] ").strip()
        
        if choice.lower() == 'q':
            console.print("\n[yellow]👋 До свидания![/yellow]\n")
            break
        elif choice == '0':
            apply_changes(config)
            pause()
        elif choice in menu_handlers:
            try:
                menu_handlers[choice]()
                pause()
            except KeyboardInterrupt:
                console.print("\n\n[yellow]Операция прервана[/yellow]")
                pause()
            except Exception as e:
                console.print(f"\n[red]❌ Ошибка: {e}[/red]")
                import traceback
                console.print(f"[dim]{traceback.format_exc()}[/dim]")
                pause()
        else:
            console.print("\n[red]❌ Неверный выбор. Попробуйте снова.[/red]")
            pause()


def quick_install_addons(config: ConfigManager, addon_names: list):
    """Быстрая установка набора addons"""
    from cli.core.addon_manager import AddonManager
    from cli.utils.helpers import get_addons_dir
    
    addon_manager = AddonManager(get_addons_dir(), config)
    installed = addon_manager.get_installed_addons()
    
    console.print()
    
    for addon_name in addon_names:
        addon = addon_manager.get_addon(addon_name)
        
        if not addon:
            console.print(f"[yellow]⚠ Addon {addon_name} не найден[/yellow]")
            continue
        
        if addon_name in installed:
            console.print(f"[yellow]⚠ {addon['display_name']} уже установлен[/yellow]")
            continue
        
        try:
            addon_manager.install_addon(addon_name)
        except Exception as e:
            console.print(f"[red]❌ Ошибка установки {addon_name}: {e}[/red]")


def main():
    """Entry point"""
    try:
        main_menu()
    except KeyboardInterrupt:
        console.print("\n\n[yellow]👋 Работа прервана пользователем[/yellow]\n")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red]❌ Критическая ошибка: {e}[/red]\n")
        import traceback
        console.print(f"[dim]{traceback.format_exc()}[/dim]")
        sys.exit(1)


if __name__ == "__main__":
    main()

