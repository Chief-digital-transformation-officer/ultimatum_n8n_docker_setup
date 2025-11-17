"""Configuration Manager for Ultimatum N8N"""

import json
from pathlib import Path
from typing import Any, Dict, Optional
from rich.console import Console
from rich.table import Table

console = Console()


class ConfigManager:
    """Управление конфигурацией N8N установки"""
    
    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = config_path or Path.cwd() / ".ultimatum" / "config.json"
        self.state_path = self.config_path.parent / "state.json"
        self.config = self._load_config()
        self.state = self._load_state()
    
    def _load_config(self) -> Dict[str, Any]:
        """Загрузка конфигурации из файла"""
        if self.config_path.exists():
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        # Дефолтная конфигурация
        return {
            "version": "1.0.0",
            "n8n_version": "latest",
            "domain": "",
            "letsencrypt_email": "",
            "webhook_domain": "",
            "webhook_separate": False,
            "workers_count": 1,
            "multimain_enabled": False,
            "main_count": 1,
            "execution_mode": "regular",
            "timezone": "Europe/Moscow",
            "installed_addons": [],
            "enabled_services": ["postgres", "redis", "traefik", "n8n"],
            "used_ports": [80, 443, 5678, 5432, 6379],
            "custom_packages": [],
            "base_path": str(Path.cwd()),
        }
    
    def _load_state(self) -> Dict[str, Any]:
        """Загрузка состояния установки"""
        if self.state_path.exists():
            with open(self.state_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        return {
            "initialized": False,
            "last_update": None,
            "deployment_status": "not_deployed",
        }
    
    def save(self):
        """Сохранение конфигурации"""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
        
        console.print(f"[green]✓[/green] Конфигурация сохранена в {self.config_path}")
    
    def save_state(self):
        """Сохранение состояния"""
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.state_path, 'w', encoding='utf-8') as f:
            json.dump(self.state, f, indent=2, ensure_ascii=False)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Получение значения из конфигурации"""
        return self.config.get(key, default)
    
    def update(self, updates: Dict[str, Any]):
        """Обновление конфигурации"""
        self.config.update(updates)
    
    def display_current_state(self):
        """Отображение текущего состояния конфигурации"""
        table = Table(title="📋 Текущая конфигурация", show_header=False)
        table.add_column("Параметр", style="cyan", width=25)
        table.add_column("Значение", style="yellow")
        
        table.add_row("N8N версия", self.config.get("n8n_version", "не указана"))
        table.add_row("Домен", self.config.get("domain", "не указан") or "не указан")
        table.add_row("Воркеры", str(self.config.get("workers_count", 1)))
        table.add_row("MultiMain", "✓" if self.config.get("multimain_enabled") else "✗")
        table.add_row("Установлено addons", str(len(self.config.get("installed_addons", []))))
        
        console.print()
        console.print(table)
        console.print()
    
    def export_config(self, output_path: Path):
        """Экспорт конфигурации в файл"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
        
        console.print(f"[green]✅ Конфигурация экспортирована в {output_path}[/green]")
    
    def import_config(self, input_path: Path):
        """Импорт конфигурации из файла"""
        with open(input_path, 'r', encoding='utf-8') as f:
            imported_config = json.load(f)
        
        self.config.update(imported_config)
        self.save()
        
        console.print(f"[green]✅ Конфигурация импортирована из {input_path}[/green]")


class EnvManager:
    """Управление .env файлом"""
    
    def __init__(self, config: ConfigManager, env_path: Optional[Path] = None):
        self.config = config
        self.env_path = env_path or Path.cwd() / ".ultimatum" / "generated" / ".env"
        self.env_vars: Dict[str, str] = {}
        self._load_env()
    
    def _load_env(self):
        """Загрузка существующего .env файла"""
        if self.env_path.exists():
            with open(self.env_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        self.env_vars[key.strip()] = value.strip()
    
    def set(self, key: str, value: str):
        """Установка env переменной"""
        self.env_vars[key] = value
    
    def get(self, key: str, default: str = "") -> str:
        """Получение env переменной"""
        return self.env_vars.get(key, default)
    
    def generate(self):
        """Генерация .env файла из конфигурации"""
        from cli.utils.generators import generate_password, generate_encryption_key
        
        # Базовые настройки N8N
        self.set("N8N_VERSION", self.config.get("n8n_version", "latest"))
        self.set("N8N_HOST", self.config.get("domain", "localhost"))
        self.set("N8N_PORT", "5678")
        self.set("N8N_PROTOCOL", "https" if self.config.get("domain") else "http")
        
        # Encryption key
        if not self.get("N8N_ENCRYPTION_KEY"):
            self.set("N8N_ENCRYPTION_KEY", generate_encryption_key())
        
        # Webhook URL
        webhook_domain = self.config.get("webhook_domain") or self.config.get("domain", "")
        protocol = "https" if webhook_domain else "http"
        self.set("WEBHOOK_URL", f"{protocol}://{webhook_domain}/" if webhook_domain else "")
        
        # Database
        self.set("DB_TYPE", "postgresdb")
        self.set("DB_POSTGRESDB_HOST", "postgres")
        self.set("DB_POSTGRESDB_PORT", "5432")
        self.set("DB_POSTGRESDB_DATABASE", "n8n")
        self.set("DB_POSTGRESDB_USER", "user")
        
        if not self.get("DB_POSTGRESDB_PASSWORD"):
            self.set("DB_POSTGRESDB_PASSWORD", generate_password(16))
        
        # Postgres root
        self.set("POSTGRES_USER", "root")
        if not self.get("POSTGRES_PASSWORD"):
            self.set("POSTGRES_PASSWORD", generate_password(16))
        
        self.set("POSTGRES_DB", "n8n")
        self.set("POSTGRES_NON_ROOT_USER", "user")
        self.set("POSTGRES_NON_ROOT_PASSWORD", self.get("DB_POSTGRESDB_PASSWORD"))
        
        # Execution mode
        exec_mode = "queue" if self.config.get("multimain_enabled") else "regular"
        self.set("EXECUTIONS_MODE", exec_mode)
        
        # Redis (если queue mode)
        if exec_mode == "queue":
            self.set("QUEUE_BULL_REDIS_HOST", "redis")
            self.set("QUEUE_HEALTH_CHECK_ACTIVE", "true")
        
        # Другие настройки
        self.set("N8N_PERSONALIZATION_ENABLED", "false")
        self.set("N8N_DEFAULT_BINARY_DATA_MODE", "filesystem")
        self.set("NODE_ENV", "production")
        self.set("GENERIC_TIMEZONE", self.config.get("timezone", "Europe/Moscow"))
        self.set("NODE_FUNCTION_ALLOW_EXTERNAL", "*")
        
        self.save()
    
    def save(self):
        """Сохранение .env файла"""
        self.env_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.env_path, 'w', encoding='utf-8') as f:
            f.write("# Generated by Ultimatum N8N CLI\n\n")
            
            for key, value in self.env_vars.items():
                f.write(f"{key}={value}\n")
        
        console.print(f"[green]✓[/green] .env файл сохранен в {self.env_path}")

