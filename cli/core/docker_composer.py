"""Docker Compose file composer and manager"""

from pathlib import Path
from typing import Any, Dict, List, Optional
from ruamel.yaml import YAML
from rich.console import Console

console = Console()


class DockerComposer:
    """Композиция и управление docker-compose.yml файлами"""
    
    def __init__(self, config):
        self.config = config
        self.yaml = YAML()
        self.yaml.preserve_quotes = True
        self.yaml.default_flow_style = False
        self.compose_data: Dict[str, Any] = {}
        self.base_compose_path = Path(config.get("base_path")) / "base_configuration" / "docker-compose.yml"
        self.output_path = Path(config.get("base_path")) / ".ultimatum" / "generated" / "docker-compose.yml"
    
    def load_base_compose(self):
        """Загрузка базового docker-compose.yml"""
        if self.base_compose_path.exists():
            with open(self.base_compose_path, 'r', encoding='utf-8') as f:
                self.compose_data = self.yaml.load(f)
        else:
            console.print(f"[red]❌ Базовый docker-compose.yml не найден: {self.base_compose_path}[/red]")
            self.compose_data = {
                "version": "3.8",
                "services": {},
                "volumes": {},
                "networks": {}
            }
    
    def merge_services(self, addon_compose_path: Path, merge_config: Dict[str, Any]):
        """Добавление сервисов из addon в основной compose"""
        if not addon_compose_path.exists():
            console.print(f"[yellow]⚠ Файл не найден: {addon_compose_path}[/yellow]")
            return
        
        with open(addon_compose_path, 'r', encoding='utf-8') as f:
            addon_data = self.yaml.load(f)
        
        # Добавляем сервисы
        services_to_merge = merge_config.get('services', [])
        for service_name in services_to_merge:
            if service_name in addon_data.get('services', {}):
                self.compose_data['services'][service_name] = addon_data['services'][service_name]
                console.print(f"[green]✓[/green] Добавлен сервис: {service_name}")
        
        # Добавляем volumes
        volumes_to_merge = merge_config.get('volumes', [])
        if 'volumes' not in self.compose_data:
            self.compose_data['volumes'] = {}
        
        for volume_name in volumes_to_merge:
            if volume_name in addon_data.get('volumes', {}):
                self.compose_data['volumes'][volume_name] = addon_data['volumes'][volume_name]
        
        # Добавляем networks
        networks_to_merge = merge_config.get('networks', [])
        if 'networks' not in self.compose_data:
            self.compose_data['networks'] = {}
        
        for network_name in networks_to_merge:
            if network_name in addon_data.get('networks', {}):
                self.compose_data['networks'][network_name] = addon_data['networks'][network_name]
    
    def create_external_compose(self, addon_compose_path: Path, addon_name: str, network: str):
        """Создание отдельного docker-compose файла с подключением к внешней сети"""
        output_path = self.output_path.parent / f"docker-compose.{addon_name}.yml"
        
        with open(addon_compose_path, 'r', encoding='utf-8') as f:
            addon_data = self.yaml.load(f)
        
        # Добавляем external network ко всем сервисам
        for service_name, service_config in addon_data.get('services', {}).items():
            if 'networks' not in service_config:
                service_config['networks'] = []
            
            if network not in service_config['networks']:
                service_config['networks'].append(network)
        
        # Определяем network как external
        if 'networks' not in addon_data:
            addon_data['networks'] = {}
        
        addon_data['networks'][network] = {'external': True}
        
        # Сохраняем
        with open(output_path, 'w', encoding='utf-8') as f:
            self.yaml.dump(addon_data, f)
        
        console.print(f"[green]✓[/green] Создан внешний compose: {output_path}")
    
    def remove_service(self, service_name: str):
        """Удаление сервиса из compose"""
        if service_name in self.compose_data.get('services', {}):
            del self.compose_data['services'][service_name]
            console.print(f"[yellow]✓[/yellow] Удален сервис: {service_name}")
    
    def add_worker(self, worker_number: int):
        """Добавление воркера N8N"""
        worker_name = f"n8n-worker-{worker_number}"
        
        # Копируем конфигурацию базового воркера
        if 'n8n-worker' in self.compose_data.get('services', {}):
            base_worker = self.compose_data['services']['n8n-worker']
            self.compose_data['services'][worker_name] = base_worker.copy()
            console.print(f"[green]✓[/green] Добавлен воркер: {worker_name}")
    
    def remove_workers(self):
        """Удаление всех дополнительных воркеров (кроме n8n-worker)"""
        services_to_remove = [
            name for name in self.compose_data.get('services', {}).keys()
            if name.startswith('n8n-worker-')
        ]
        
        for service_name in services_to_remove:
            del self.compose_data['services'][service_name]
    
    def update_domain(self, service_name: str, domain: str):
        """Обновление домена в Traefik labels"""
        service = self.compose_data.get('services', {}).get(service_name)
        if not service:
            return
        
        labels = service.get('labels', [])
        
        # Обновляем или добавляем правило Host
        host_rule_found = False
        for i, label in enumerate(labels):
            if 'traefik.http.routers' in label and '.rule=' in label:
                labels[i] = label.split('=')[0] + f"=Host(`{domain}`)"
                host_rule_found = True
            elif 'traefik.http.middlewares' in label and '.headers.SSLHost=' in label:
                labels[i] = label.split('=')[0] + f"={domain}"
        
        if not host_rule_found:
            labels.append(f"traefik.http.routers.{service_name}.rule=Host(`{domain}`)")
        
        service['labels'] = labels
    
    def generate(self):
        """Генерация финального docker-compose.yml"""
        self.load_base_compose()
        
        # Настройка воркеров
        workers_count = self.config.get('workers_count', 1)
        self.remove_workers()
        
        for i in range(2, workers_count + 1):
            self.add_worker(i)
        
        # Настройка доменов
        domain = self.config.get('domain')
        if domain:
            self.update_domain('n8n', domain)
        
        # Сохранение
        self.save()
    
    def save(self):
        """Сохранение docker-compose.yml"""
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.output_path, 'w', encoding='utf-8') as f:
            self.yaml.dump(self.compose_data, f)
        
        console.print(f"[green]✓[/green] docker-compose.yml сохранен в {self.output_path}")

