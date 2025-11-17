"""Команды для управления addons"""

from pathlib import Path
from rich.console import Console
from cli.core.addon_manager import AddonManager
from cli.ui.menu import display_addon_list, display_addon_menu, pause
from cli.ui.prompts import ask_text, ask_select, ask_checkbox, ask_confirm
from cli.utils.helpers import get_addons_dir

console = Console()


def addon_menu(config):
    """Подменю управления addons"""
    addon_manager = AddonManager(get_addons_dir(), config)
    
    while True:
        console.clear()
        display_addon_menu()
        
        choice = console.input("[bold cyan]Выберите [1-5, 0]:[/bold cyan] ").strip()
        
        if choice == '0':
            break
        elif choice == '1':
            list_addons_cmd(addon_manager, config)
        elif choice == '2':
            wizard_cmd(addon_manager, config)
        elif choice == '3':
            install_addon_cmd(addon_manager, config)
        elif choice == '4':
            uninstall_addon_cmd(addon_manager, config)
        elif choice == '5':
            addon_info_cmd(addon_manager)
        else:
            console.print("\n[red]❌ Неверный выбор[/red]")
            pause()


def list_addons_cmd(addon_manager: AddonManager, config):
    """Список всех доступных addons"""
    console.clear()
    
    addons = addon_manager.list_addons()
    installed = addon_manager.get_installed_addons()
    
    display_addon_list(addons, installed)
    
    pause()


def wizard_cmd(addon_manager: AddonManager, config):
    """Визард выбора addons по категориям"""
    console.clear()
    console.print("\n[bold cyan]🧙 Визард выбора Addons[/bold cyan]\n")
    
    categories = addon_manager.get_categories()
    
    if not categories:
        console.print("[yellow]Нет доступных категорий addons[/yellow]")
        pause()
        return
    
    selected_addons = []
    
    for category in sorted(categories):
        console.print(f"\n[bold yellow]📂 Категория: {category.upper()}[/bold yellow]\n")
        
        addons_in_category = addon_manager.list_addons(category=category)
        installed = addon_manager.get_installed_addons()
        
        # Формируем список для выбора
        choices = []
        for addon in addons_in_category:
            status = " [установлен]" if addon['name'] in installed else ""
            choice_text = f"{addon['display_name']}{status} - {addon.get('description', '')[:50]}"
            choices.append(choice_text)
        
        if not choices:
            continue
        
        selected = ask_checkbox(
            f"Выберите addons из категории '{category}':",
            choices=choices
        )
        
        # Извлекаем имена выбранных addons
        for choice in selected:
            display_name = choice.split(' [')[0].split(' - ')[0]
            addon = next((a for a in addons_in_category if a['display_name'] == display_name), None)
            if addon and addon['name'] not in installed:
                selected_addons.append(addon['name'])
    
    # Устанавливаем выбранные
    if selected_addons:
        console.print(f"\n[yellow]Будет установлено {len(selected_addons)} addon(s)[/yellow]\n")
        
        for addon_name in selected_addons:
            try:
                addon_manager.install_addon(addon_name)
            except Exception as e:
                console.print(f"[red]❌ Ошибка установки {addon_name}: {e}[/red]")
        
        console.print(f"\n[green]✅ Установка завершена[/green]")
    else:
        console.print("\n[yellow]Addons не выбраны[/yellow]")
    
    pause()


def install_addon_cmd(addon_manager: AddonManager, config):
    """Установка конкретного addon"""
    console.clear()
    console.print("\n[bold cyan]📦 Установка Addon[/bold cyan]\n")
    
    # Показываем доступные addons
    addons = addon_manager.list_addons()
    installed = addon_manager.get_installed_addons()
    
    available = [a for a in addons if a['name'] not in installed]
    
    if not available:
        console.print("[yellow]Все доступные addons уже установлены[/yellow]")
        pause()
        return
    
    choices = [f"{a['display_name']} - {a.get('description', '')[:50]}" for a in available]
    
    selected = ask_select(
        "Выберите addon для установки:",
        choices=choices
    )
    
    display_name = selected.split(' - ')[0]
    addon = next((a for a in available if a['display_name'] == display_name), None)
    
    if addon:
        try:
            addon_manager.install_addon(addon['name'])
            console.print(f"\n[green]✅ Addon {addon['display_name']} установлен[/green]")
        except Exception as e:
            console.print(f"\n[red]❌ Ошибка установки: {e}[/red]")
    
    pause()


def uninstall_addon_cmd(addon_manager: AddonManager, config):
    """Удаление addon"""
    console.clear()
    console.print("\n[bold cyan]🗑️  Удаление Addon[/bold cyan]\n")
    
    installed = addon_manager.get_installed_addons()
    
    if not installed:
        console.print("[yellow]Нет установленных addons[/yellow]")
        pause()
        return
    
    installed_addons = [addon_manager.get_addon(name) for name in installed if addon_manager.get_addon(name)]
    
    choices = [f"{a['display_name']} - {a.get('description', '')[:50]}" for a in installed_addons]
    
    selected = ask_select(
        "Выберите addon для удаления:",
        choices=choices
    )
    
    display_name = selected.split(' - ')[0]
    addon = next((a for a in installed_addons if a['display_name'] == display_name), None)
    
    if addon:
        confirm = ask_confirm(f"Удалить addon '{addon['display_name']}'?")
        
        if confirm:
            try:
                addon_manager.uninstall_addon(addon['name'])
                console.print(f"\n[green]✅ Addon {addon['display_name']} удален[/green]")
            except Exception as e:
                console.print(f"\n[red]❌ Ошибка удаления: {e}[/red]")
        else:
            console.print("\n[yellow]Удаление отменено[/yellow]")
    
    pause()


def addon_info_cmd(addon_manager: AddonManager):
    """Показать информацию об addon"""
    console.clear()
    console.print("\n[bold cyan]ℹ️  Информация об Addon[/bold cyan]\n")
    
    addons = addon_manager.list_addons()
    
    choices = [f"{a['display_name']} - {a.get('description', '')[:50]}" for a in addons]
    
    selected = ask_select(
        "Выберите addon:",
        choices=choices
    )
    
    display_name = selected.split(' - ')[0]
    addon = next((a for a in addons if a['display_name'] == display_name), None)
    
    if addon:
        console.print(f"\n[bold cyan]{addon['display_name']}[/bold cyan]")
        console.print(f"[dim]Имя: {addon['name']}[/dim]")
        console.print(f"[dim]Категория: {addon['category']}[/dim]")
        console.print(f"[dim]Версия: {addon.get('version', 'N/A')}[/dim]\n")
        console.print(f"Описание: {addon.get('description', 'Нет описания')}\n")
        
        # Зависимости
        deps = addon.get('dependencies', [])
        if deps:
            console.print("Зависимости:")
            for dep in deps:
                console.print(f"  • {dep}")
            console.print()
        
        # Сервисы
        services = addon.get('provides', {}).get('services', [])
        if services:
            console.print("Предоставляемые сервисы:")
            for service in services:
                console.print(f"  • {service}")
            console.print()
        
        # Порты
        ports = addon.get('provides', {}).get('ports', [])
        if ports:
            console.print("Используемые порты:")
            for port in ports:
                console.print(f"  • {port}")
    
    pause()

