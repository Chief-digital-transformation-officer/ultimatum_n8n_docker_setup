"""Helper utility functions"""

from pathlib import Path
from typing import Optional


def get_project_root() -> Path:
    """Получение корневой директории проекта"""
    return Path.cwd()


def get_base_config_dir() -> Path:
    """Получение директории с базовой конфигурацией"""
    return get_project_root() / "base_configuration"


def get_addons_dir() -> Path:
    """Получение директории с addons"""
    return get_project_root() / "addons"


def get_ultimatum_dir() -> Path:
    """Получение рабочей директории .ultimatum"""
    return get_project_root() / ".ultimatum"


def get_generated_dir() -> Path:
    """Получение директории для сгенерированных файлов"""
    return get_ultimatum_dir() / "generated"


def ensure_directory(path: Path) -> Path:
    """Создание директории если не существует"""
    path.mkdir(parents=True, exist_ok=True)
    return path

