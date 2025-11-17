"""Addon Manager for managing N8N addons"""

import yaml
from pathlib import Path
from typing import Dict, List, Optional
from rich.console import Console
import subprocess
import shutil

console = Console()


class AddonManager:
    """Менеджер для работы с addons"""
    
    def __init__(self, addons_dir: Path, config):
        self.addons_dir = addons_dir
        self.config = config
        self.available_addons = self._scan_addons()
    
    def _scan_addons(self) -> Dict[str, Dict]:
        """Сканирует папку addons и читает все addon.yaml"""
        addons = {}
        
        if not self.addons_dir.exists():
            console.print(f"[yellow]⚠ Директория addons не найдена: {self.addons_dir}[/yellow]")
            return addons
        
        for category_dir in self.addons_dir.iterdir():
            if not category_dir.is_dir() or category_dir.name.startswith('.'):
                continue
            
            for addon_dir in category_dir.iterdir():
                if not addon_dir.is_dir() or addon_dir.name.startswith('.'):
                    continue
                
                manifest_path = addon_dir / "addon.yaml"
                if manifest_path.exists():
                    try:
                        with open(manifest_path, 'r', encoding='utf-8') as f:
                            manifest = yaml.safe_load(f)
                            manifest['path'] = addon_dir
                            manifest['category'] = category_dir.name
                            addons[manifest['name']] = manifest
                    except Exception as e:
                        console.print(f"[red]❌ Ошибка чтения {manifest_path}: {e}[/red]")
        
        return addons
    
    def list_addons(self, category: Optional[str] = None, installed_only: bool = False) -> List[Dict]:
        """Список доступных addons"""
        addons = list(self.available_addons.values())
        
        if category:
            addons = [a for a in addons if a['category'] == category]
        
        if installed_only:
            installed = self.get_installed_addons()
            addons = [a for a in addons if a['name'] in installed]
        
        return addons
    
    def get_categories(self) -> List[str]:
        """Список всех категорий"""
        return list(set(addon['category'] for addon in self.available_addons.values()))
    
    def get_installed_addons(self) -> List[str]:
        """Список установленных addons"""
        return self.config.get('installed_addons', [])
    
    def get_addon(self, addon_name: str) -> Optional[Dict]:
        """Получение информации об addon"""
        return self.available_addons.get(addon_name)
    
    def validate_addon(self, addon_name: str) -> tuple[bool, str]:
        """Валидация addon перед установкой"""
        addon = self.available_addons.get(addon_name)
        if not addon:
            return False, f"Addon {addon_name} не найден"
        
        # Проверяем зависимости
        enabled_services = self.config.get('enabled_services', [])
        for dep in addon.get('dependencies', []):
            if dep not in enabled_services:
                return False, f"Требуется сервис: {dep}"
        
        # Проверяем конфликты портов
        addon_ports = addon.get('provides', {}).get('ports', [])
        used_ports = self.config.get('used_ports', [])
        
        for port_mapping in addon_ports:
            if isinstance(port_mapping, str) and ':' in port_mapping:
                external_port = int(port_mapping.split(':')[0])
            elif isinstance(port_mapping, int):
                external_port = port_mapping
            else:
                continue
            
            if external_port in used_ports:
                return False, f"Порт {external_port} уже занят"
        
        return True, "OK"
    
    def install_addon(self, addon_name: str, mode: Optional[str] = None):
        """
        Установка addon
        
        mode:
        - merge: Добавить сервисы в основной docker-compose
        - external: Создать отдельный docker-compose с подключением к сети
        - standalone: Полностью независимый запуск
        """
        addon = self.available_addons.get(addon_name)
        if not addon:
            raise ValueError(f"Addon {addon_name} не найден")
        
        # Проверка, уже установлен?
        if addon_name in self.get_installed_addons():
            console.print(f"[yellow]⚠ Addon {addon['display_name']} уже установлен[/yellow]")
            return
        
        # Валидация
        valid, error_msg = self.validate_addon(addon_name)
        if not valid:
            raise ValueError(f"Валидация провалена: {error_msg}")
        
        console.print(f"\n[cyan]📦 Установка addon: {addon['display_name']}[/cyan]")
        console.print(f"[dim]{addon.get('description', '')}[/dim]\n")
        
        # Pre-install hooks
        self._run_hooks(addon, 'pre_install')
        
        # Определяем режим интеграции
        integration_mode = mode or addon.get('integration', {}).get('mode', 'merge')
        
        if integration_mode == 'merge':
            self._merge_addon(addon)
        elif integration_mode == 'external':
            self._external_addon(addon)
        else:
            self._standalone_addon(addon)
        
        # Добавляем env переменные
        self._add_env_vars(addon)
        
        # Копируем конфиг файлы
        self._copy_config_files(addon)
        
        # Регистрируем порты
        self._register_ports(addon)
        
        # Обновляем конфиг
        installed = self.config.get('installed_addons', [])
        installed.append(addon_name)
        self.config.update({'installed_addons': installed})
        self.config.save()
        
        # Post-install hooks
        self._run_hooks(addon, 'post_install')
        
        console.print(f"\n[green]✅ Addon {addon['display_name']} успешно установлен![/green]\n")
    
    def _merge_addon(self, addon: Dict):
        """Добавляет сервисы addon в основной docker-compose.yml"""
        from cli.core.docker_composer import DockerComposer
        
        addon_compose_path = addon['path'] / 'docker-compose.yml'
        
        if not addon_compose_path.exists():
            console.print(f"[yellow]⚠ docker-compose.yml не найден для addon {addon['name']}[/yellow]")
            return
        
        composer = DockerComposer(self.config)
        composer.load_base_compose()
        composer.merge_services(addon_compose_path, addon.get('integration', {}).get('merge', {}))
        composer.save()
    
    def _external_addon(self, addon: Dict):
        """Создает отдельный docker-compose с подключением к основной сети"""
        from cli.core.docker_composer import DockerComposer
        
        addon_compose_path = addon['path'] / 'docker-compose.yml'
        external_network = addon.get('integration', {}).get('external', {}).get('network', 'n8n_default')
        
        composer = DockerComposer(self.config)
        composer.create_external_compose(addon_compose_path, addon_name=addon['name'], 
                                        network=external_network)
    
    def _standalone_addon(self, addon: Dict):
        """Копирует docker-compose в отдельную директорию для независимого запуска"""
        addon_compose_path = addon['path'] / 'docker-compose.yml'
        output_path = Path(self.config.get('base_path')) / '.ultimatum' / 'generated' / f"standalone_{addon['name']}"
        
        output_path.mkdir(parents=True, exist_ok=True)
        
        if addon_compose_path.exists():
            shutil.copy(addon_compose_path, output_path / 'docker-compose.yml')
            console.print(f"[green]✓[/green] Standalone compose скопирован в: {output_path}")
    
    def _add_env_vars(self, addon: Dict):
        """Добавляет env переменные из addon в .env"""
        from cli.core.config_manager import EnvManager
        
        env_manager = EnvManager(self.config)
        
        for var in addon.get('configuration', {}).get('env_vars', []):
            var_name = var['name']
            default_value = var.get('default', '')
            
            # Не перезаписываем существующие значения
            if not env_manager.get(var_name):
                env_manager.set(var_name, default_value)
                console.print(f"[dim]  ENV: {var_name}={default_value}[/dim]")
    
    def _copy_config_files(self, addon: Dict):
        """Копирует конфигурационные файлы addon"""
        config_files = addon.get('configuration', {}).get('files', [])
        
        for file_config in config_files:
            source = addon['path'] / file_config['source']
            target = Path(self.config.get('base_path')) / '.ultimatum' / 'generated' / file_config['target']
            
            if source.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(source, target)
                console.print(f"[dim]  Файл: {file_config['source']} -> {target}[/dim]")
    
    def _register_ports(self, addon: Dict):
        """Регистрирует используемые порты"""
        addon_ports = addon.get('provides', {}).get('ports', [])
        used_ports = self.config.get('used_ports', [])
        
        for port_mapping in addon_ports:
            if isinstance(port_mapping, str) and ':' in port_mapping:
                external_port = int(port_mapping.split(':')[0])
            elif isinstance(port_mapping, int):
                external_port = port_mapping
            else:
                continue
            
            if external_port not in used_ports:
                used_ports.append(external_port)
        
        self.config.update({'used_ports': used_ports})
    
    def uninstall_addon(self, addon_name: str):
        """Удаление addon"""
        addon = self.available_addons.get(addon_name)
        if not addon:
            raise ValueError(f"Addon {addon_name} не найден")
        
        if addon_name not in self.get_installed_addons():
            console.print(f"[yellow]⚠ Addon {addon['display_name']} не установлен[/yellow]")
            return
        
        console.print(f"\n[yellow]🗑️  Удаление addon: {addon['display_name']}[/yellow]\n")
        
        # Pre-uninstall hooks
        self._run_hooks(addon, 'pre_uninstall')
        
        # Удаляем сервисы из docker-compose
        from cli.core.docker_composer import DockerComposer
        composer = DockerComposer(self.config)
        composer.load_base_compose()
        
        for service in addon.get('provides', {}).get('services', []):
            composer.remove_service(service)
        
        composer.save()
        
        # Удаляем из конфига
        installed = self.config.get('installed_addons', [])
        if addon_name in installed:
            installed.remove(addon_name)
            self.config.update({'installed_addons': installed})
            self.config.save()
        
        console.print(f"\n[green]✅ Addon {addon['display_name']} удален![/green]\n")
    
    def _run_hooks(self, addon: Dict, hook_type: str):
        """Выполняет hooks (pre_install, post_install, etc.)"""
        hooks = addon.get('hooks', {}).get(hook_type, [])
        
        for command in hooks:
            console.print(f"[dim]  Hook: {command}[/dim]")
            try:
                subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
            except subprocess.CalledProcessError as e:
                console.print(f"[yellow]⚠ Hook завершился с ошибкой: {e.stderr}[/yellow]")

